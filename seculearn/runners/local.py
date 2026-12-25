"""ローカル実行ランナー（明示的に指定したときだけ使う）。

!!! 重要 !!!
これは隔離されていない。提出コードをホスト上でそのまま実行する。
自分だけが使う開発機での検証用であり、
複数ユーザーに公開する構成では絶対に使ってはならない（企画書 第8章）。
公開時は DockerRunner を使うこと。
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .base import (
    ExerciseInstance,
    Runner,
    find_free_port,
    remove_workdir,
    wait_until_healthy,
)


class LocalRunner(Runner):
    name = "local"

    def __init__(self, python_executable: str | None = None):
        self.python = python_executable or sys.executable

    def launch(self, lesson, submitted_code: str) -> ExerciseInstance:
        if lesson.requires_docker:
            raise RuntimeError(
                "このレッスンは Docker コンテナ内のファイルを使うため、"
                "ローカル実行では採点できません。Docker を起動してください。"
            )

        workdir = Path(tempfile.mkdtemp(prefix=f"seculearn-{lesson.id}-"))
        process = None

        def cleanup() -> None:
            if process and process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
            remove_workdir(workdir)

        try:
            # 固定ファイル（runtime/）をコピーし、提出コードを重ねる
            for name in lesson.meta.get("runtime", []):
                shutil.copy(lesson.root / "runtime" / name, workdir / name)
            (workdir / lesson.editable).write_text(submitted_code, encoding="utf-8")

            port = find_free_port()
            base_url = f"http://127.0.0.1:{port}"

            env = os.environ.copy()
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            process = subprocess.Popen(
                [self.python, lesson.entrypoint, "--host", "127.0.0.1", "--port", str(port)],
                cwd=workdir,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
            )

            try:
                wait_until_healthy(base_url, lesson.health_path)
            except TimeoutError:
                if process.poll() is not None:
                    output = process.stdout.read() if process.stdout else ""
                    raise RuntimeError(
                        "提出コードの読み込みに失敗しました（構文エラーの可能性）:\n"
                        + output.strip()
                    ) from None
                raise

            return ExerciseInstance(base_url, f"local pid={process.pid}", cleanup)
        except BaseException:
            cleanup()
            raise
