"""演習環境ランナーの共通インターフェース。

採点エンジンは「どこで動いているか」を知らない。
base_url に HTTP でアクセスできることだけを前提にする。
これにより、ローカル実行 / Docker / 将来のリモート実行を差し替えられる。

ライフサイクルは2通り用意する。

- launch() / close() : 演習中ずっと生かしておく（UI の「攻撃してみる」ステップ用）
- start()            : 起動から破棄までを1つの with で囲む（採点用）

start() は launch()/close() の薄いラッパーであり、実装が二重にならないようにする。
"""

from __future__ import annotations

import abc
import os
import socket
import time
from contextlib import contextmanager
from typing import Callable

import requests


class ExerciseInstance:
    """起動中の演習アプリ1インスタンス。"""

    def __init__(self, base_url: str, describe: str, cleanup: Callable[[], None]):
        self.base_url = base_url.rstrip("/")
        self.describe = describe
        self._cleanup = cleanup
        self._closed = False

    def post(self, path: str, payload: dict, timeout: float = 5.0):
        return requests.post(f"{self.base_url}{path}", json=payload, timeout=timeout)

    def send(self, spec: dict, timeout: float = 5.0):
        """{method, path, headers, json} のリクエスト仕様を送る。"""
        method = spec.get("method", "POST").upper()
        return requests.request(
            method,
            f"{self.base_url}{spec['path']}",
            json=spec.get("json"),
            headers=spec.get("headers"),
            timeout=timeout,
        )

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        self._cleanup()

    @property
    def closed(self) -> bool:
        return self._closed


class Runner(abc.ABC):
    """演習アプリを起動・破棄する。"""

    name: str = "base"

    @abc.abstractmethod
    def launch(self, lesson, submitted_code: str) -> ExerciseInstance:
        """演習アプリを起動する。呼び出し側が close() する責任を持つ。"""
        raise NotImplementedError

    @contextmanager
    def start(self, lesson, submitted_code: str):
        """起動から破棄までを囲む。採点はこちらを使う。"""
        instance = self.launch(lesson, submitted_code)
        try:
            yield instance
        finally:
            instance.close()


def find_free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def remove_workdir(path, attempts: int = 10, interval: float = 0.3) -> None:
    """一時ディレクトリを確実に削除する。

    Windows では停止直後のプロセスや Docker のバインドマウントが
    ディレクトリハンドルを掴んだままのことがあり、1回の rmtree では消えない。
    演習ごとにゴミが積み上がるため、少し待って再試行する。
    """
    import shutil

    for _ in range(attempts):
        shutil.rmtree(path, ignore_errors=True)
        if not os.path.exists(path):
            return
        time.sleep(interval)


def wait_until_healthy(base_url: str, health_path: str, timeout: float = 20.0) -> None:
    """起動完了までポーリングする。時間内に応答しなければ例外。"""
    deadline = time.monotonic() + timeout
    last_error: Exception | None = None
    while time.monotonic() < deadline:
        try:
            resp = requests.get(f"{base_url}{health_path}", timeout=1.0)
            if resp.status_code == 200:
                return
        except requests.RequestException as exc:
            last_error = exc
        time.sleep(0.2)
    raise TimeoutError(f"演習アプリが起動しませんでした: {base_url} ({last_error})")
