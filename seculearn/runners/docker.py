"""Docker ランナー（企画書 第8章の隔離要件を実装する）。

## ネットワーク構成（実測にもとづく設計）

演習コンテナを `--internal` ネットワークに置くと外部インターネットへ出られなくなるが、
同時にホストからのポート公開（-p）も届かなくなる。実測で両立しないことを確認した。

    ネットワーク        ホスト→コンテナ    コンテナ→インターネット
    --internal          ✗                  ✗（望ましい）
    通常ブリッジ        ✓                  ✓（望ましくない）

そこで **中継コンテナ（socat）** を挟む。

    ホスト ──publish──▶ [gateway]  ──▶  [exercise]
                        通常ブリッジ      internal のみ
                        ＋internal        （外部へ出られない）

gateway は信頼できる socat のみを動かし、学習者のコードは一切実行しない。
exercise は internal ネットワークだけに属するため、踏み台化できない。
"""

from __future__ import annotations

import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path

from .base import (
    ExerciseInstance,
    Runner,
    find_free_port,
    remove_workdir,
    wait_until_healthy,
)

# 演習コンテナ専用。外部インターネットへ出られない
INTERNAL_NETWORK = "seculearn-internal"
# 中継コンテナ用。ホストからのポート公開を受ける
GATEWAY_NETWORK = "seculearn-gateway"
GATEWAY_IMAGE = "alpine/socat"


class DockerNotAvailable(RuntimeError):
    pass


def docker_available() -> bool:
    if shutil.which("docker") is None:
        return False
    try:
        result = subprocess.run(
            ["docker", "info", "--format", "{{.ServerVersion}}"],
            capture_output=True,
            text=True,
            timeout=15,
        )
    except subprocess.TimeoutExpired:
        # Docker Desktop の起動途中などで応答が返らない場合
        return False
    return result.returncode == 0


def _run(args: list[str], **kwargs) -> subprocess.CompletedProcess:
    return subprocess.run(args, capture_output=True, text=True, **kwargs)


class DockerRunner(Runner):
    name = "docker"

    def __init__(self, *, memory: str = "256m", cpus: str = "0.5"):
        self.memory = memory
        self.cpus = cpus

    # ---------------------------------------------------------------- setup

    def _ensure_networks(self) -> None:
        for network, internal in ((INTERNAL_NETWORK, True), (GATEWAY_NETWORK, False)):
            if _run(["docker", "network", "inspect", network]).returncode == 0:
                continue
            cmd = ["docker", "network", "create"]
            if internal:
                # 踏み台化の防止（企画書 第8章）
                cmd.append("--internal")
            cmd.append(network)
            _run(cmd, check=True)

    def _ensure_gateway_image(self) -> None:
        if _run(["docker", "image", "inspect", GATEWAY_IMAGE]).returncode != 0:
            _run(["docker", "pull", GATEWAY_IMAGE], check=True)

    def build(self, lesson) -> str:
        """レッスンの演習イメージをビルドしてタグ名を返す。"""
        tag = f"seculearn/{lesson.id}:latest"
        result = _run(["docker", "build", "-t", tag, "."], cwd=lesson.root)
        if result.returncode != 0:
            raise RuntimeError(f"イメージのビルドに失敗しました:\n{result.stderr.strip()}")
        return tag

    # ------------------------------------------------------------------ run

    def _start_exercise(self, lesson, tag: str, name: str, code_path: Path) -> str:
        cmd = [
            "docker", "run", "--rm", "--detach",
            "--name", name,
            # internal のみ。ポート公開はしない（できない）
            "--network", INTERNAL_NETWORK,
            # --- リソース上限（無限ループ / fork bomb 対策）---
            "--memory", self.memory,
            "--memory-swap", self.memory,
            "--cpus", self.cpus,
            "--pids-limit", "128",
            # --- 権限の最小化 ---
            "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges",
            "--read-only",
            "--tmpfs", "/tmp:rw,noexec,nosuid,size=16m",
            "--user", "10001",
            # --- 提出コードのみを読み取り専用でマウント（ホストのディレクトリは渡さない）---
            "--mount",
            f"type=bind,source={code_path},target=/exercise/{lesson.editable},readonly",
            tag,
        ]
        result = _run(cmd)
        if result.returncode != 0:
            raise RuntimeError(f"演習コンテナを起動できません: {result.stderr.strip()}")
        return result.stdout.strip()

    def _start_gateway(self, name: str, target: str, port: int, container_port: int) -> str:
        result = _run([
            "docker", "run", "--rm", "--detach",
            "--name", name,
            "--network", GATEWAY_NETWORK,
            "--publish", f"127.0.0.1:{port}:{container_port}",
            "--memory", "64m",
            "--pids-limit", "64",
            "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges",
            GATEWAY_IMAGE,
            f"tcp-listen:{container_port},fork,reuseaddr",
            f"tcp-connect:{target}:{container_port}",
        ])
        if result.returncode != 0:
            raise RuntimeError(f"中継コンテナを起動できません: {result.stderr.strip()}")
        gateway_id = result.stdout.strip()

        # internal 側にも参加させ、演習コンテナへ到達できるようにする
        attach = _run(["docker", "network", "connect", INTERNAL_NETWORK, gateway_id])
        if attach.returncode != 0:
            raise RuntimeError(f"中継コンテナを internal に接続できません: {attach.stderr.strip()}")
        return gateway_id

    def launch(self, lesson, submitted_code: str) -> ExerciseInstance:
        if not docker_available():
            raise DockerNotAvailable(
                "docker コマンドが使えません。Docker Desktop を起動するか "
                "--runner local を指定してください。"
            )

        self._ensure_networks()
        self._ensure_gateway_image()
        tag = self.build(lesson)

        # 提出コードだけを一時ディレクトリに置き、単一ファイルとしてマウントする
        mount_dir = Path(tempfile.mkdtemp(prefix=f"seculearn-{lesson.id}-"))
        code_path = mount_dir / lesson.editable
        code_path.write_text(submitted_code, encoding="utf-8")

        suffix = uuid.uuid4().hex[:8]
        exercise_name = f"seculearn-ex-{suffix}"
        gateway_name = f"seculearn-gw-{suffix}"
        port = find_free_port()

        containers: list[str] = []

        def cleanup() -> None:
            # --rm 付きなので stop で破棄される（自動破棄）
            for container in reversed(containers):
                _run(["docker", "stop", "--time", "2", container])
            remove_workdir(mount_dir)

        try:
            containers.append(self._start_exercise(lesson, tag, exercise_name, code_path))
            containers.append(
                self._start_gateway(gateway_name, exercise_name, port, lesson.container_port)
            )

            base_url = f"http://127.0.0.1:{port}"
            try:
                wait_until_healthy(base_url, lesson.health_path)
            except TimeoutError:
                # Python の SyntaxError 等は stderr に出るため両方を拾う（stdout だけだと空になる）。
                result = _run(["docker", "logs", containers[0]])
                logs = (result.stdout + result.stderr).strip()
                raise RuntimeError(
                    "提出コードを起動できませんでした。コードが起動時にエラー"
                    "（構文エラーなど）になっている可能性があります:\n"
                    + (logs or "(コンテナのログは空でした)")
                ) from None

            return ExerciseInstance(base_url, f"docker {exercise_name}", cleanup)
        except BaseException:
            cleanup()
            raise
