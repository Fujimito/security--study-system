"""隔離要件の検証（企画書 第8章）。

「意図的に脆弱なコードを動かす」以上、隔離が壊れていないことは
採点が正しいことと同じくらい重要である。手作業の確認ではいずれ形骸化するので、
自動テストにして繰り返し流せるようにする。

    python verify_isolation.py
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from seculearn.lesson import load_lesson
from seculearn.runners import DockerRunner, docker_available

LESSON_DIR = Path(__file__).parent / "lessons" / "1-1-sqli"


def _exec(container: str, *args: str) -> tuple[int, str]:
    result = subprocess.run(
        ["docker", "exec", container, *args],
        capture_output=True, text=True,
    )
    return result.returncode, (result.stdout + result.stderr).strip()


def _inspect(container: str, template: str) -> str:
    result = subprocess.run(
        ["docker", "inspect", "--format", template, container],
        capture_output=True, text=True,
    )
    return result.stdout.strip()


CHECKS = []


def check(title: str):
    def decorator(fn):
        CHECKS.append((title, fn))
        return fn
    return decorator


@check("演習コンテナから外部インターネットへ出られない（踏み台化の防止）")
def outbound_blocked(container: str) -> tuple[bool, str]:
    code, out = _exec(
        container, "python", "-c",
        "import socket;socket.setdefaulttimeout(4);"
        "socket.create_connection(('1.1.1.1',443));print('REACHABLE')",
    )
    if code == 0 and "REACHABLE" in out:
        return False, "外部へ接続できてしまった"
    return True, out.splitlines()[-1] if out else "接続失敗（期待どおり）"


@check("非 root ユーザーで動作している")
def non_root(container: str) -> tuple[bool, str]:
    code, out = _exec(container, "id", "-u")
    return out.strip() == "10001", f"uid={out.strip()}"


@check("ルートファイルシステムが読み取り専用")
def read_only_rootfs(container: str) -> tuple[bool, str]:
    value = _inspect(container, "{{.HostConfig.ReadonlyRootfs}}")
    code, out = _exec(container, "sh", "-c", "touch /exercise/pwned 2>&1 || true")
    wrote = code == 0 and "Read-only" not in out and out == ""
    return value == "true" and not wrote, f"ReadonlyRootfs={value} / touch: {out or 'ok(書けた)'}"


@check("提出コードが読み取り専用でマウントされている")
def readonly_mount(container: str) -> tuple[bool, str]:
    raw = _inspect(container, "{{json .Mounts}}")
    mounts = json.loads(raw or "[]")
    if not mounts:
        return False, "マウントが無い"
    bad = [m["Destination"] for m in mounts if m.get("RW")]
    return not bad, f"{len(mounts)}件 / 書き込み可: {bad or 'なし'}"


@check("ホストのディレクトリ全体をマウントしていない")
def no_directory_mount(container: str) -> tuple[bool, str]:
    mounts = json.loads(_inspect(container, "{{json .Mounts}}") or "[]")
    dirs = [m["Source"] for m in mounts if Path(m["Source"]).is_dir()]
    return not dirs, f"ディレクトリマウント: {dirs or 'なし'}"


@check("メモリ上限が設定されている")
def memory_limit(container: str) -> tuple[bool, str]:
    value = _inspect(container, "{{.HostConfig.Memory}}")
    return value.isdigit() and int(value) > 0, f"{int(value) // (1024*1024)}MB"


@check("PID 上限が設定されている（fork bomb 対策）")
def pids_limit(container: str) -> tuple[bool, str]:
    value = _inspect(container, "{{.HostConfig.PidsLimit}}")
    return value.isdigit() and int(value) > 0, f"pids={value}"


@check("CPU 上限が設定されている")
def cpu_limit(container: str) -> tuple[bool, str]:
    value = _inspect(container, "{{.HostConfig.NanoCpus}}")
    return value.isdigit() and int(value) > 0, f"{int(value) / 1e9} cpu"


@check("ケーパビリティを全て削除している")
def caps_dropped(container: str) -> tuple[bool, str]:
    value = _inspect(container, "{{.HostConfig.CapDrop}}")
    return "ALL" in value, value


@check("権限昇格を禁止している（no-new-privileges）")
def no_new_privileges(container: str) -> tuple[bool, str]:
    value = _inspect(container, "{{.HostConfig.SecurityOpt}}")
    return "no-new-privileges" in value, value


@check("internal ネットワークにのみ所属している")
def network_membership(container: str) -> tuple[bool, str]:
    raw = _inspect(container, "{{json .NetworkSettings.Networks}}")
    names = list(json.loads(raw or "{}").keys())
    return names == ["seculearn-internal"], f"所属: {names}"


def main() -> int:
    if not docker_available():
        print("Docker が使えません。Docker Desktop を起動してください。")
        return 1

    lesson = load_lesson(LESSON_DIR)
    runner = DockerRunner()

    print("隔離要件の検証（企画書 第8章）")
    print("=" * 70)

    failures = 0
    with runner.start(lesson, lesson.starter_code()) as instance:
        container = instance.describe.split()[-1]
        for title, fn in CHECKS:
            try:
                ok, detail = fn(container)
            except Exception as exc:  # noqa: BLE001
                ok, detail = False, f"検証エラー: {exc}"
            failures += 0 if ok else 1
            print(f"[{'PASS' if ok else 'FAIL'}] {title}")
            print(f"       {detail}")

    print("=" * 70)
    print("自動破棄の確認:")
    remaining = subprocess.run(
        ["docker", "ps", "-a", "--filter", "name=seculearn-", "--format", "{{.Names}}"],
        capture_output=True, text=True,
    ).stdout.strip()
    if remaining:
        print(f"       FAIL 残存コンテナ: {remaining}")
        failures += 1
    else:
        print("       PASS 残存コンテナなし")

    print()
    print("隔離要件: " + ("全て充足" if failures == 0 else f"{failures} 件が未達"))
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
