"""演習コンテナのセッション管理。

ステップ③「攻撃してみる」では、学習者が何度もペイロードを送り込む。
その都度コンテナを起動していては待ち時間が長すぎるため、
一定時間コンテナを生かしたまま使い回す。

ただし生かしっぱなしにはしない。企画書 第8章の
「一定時間経過で自動破棄、セッション単位で使い捨て」を満たすため、
アイドル時間で回収するリーパーを常駐させる。
"""

from __future__ import annotations

import threading
import time
import uuid
from dataclasses import dataclass, field

# アイドルがこれを超えたら破棄する
IDLE_TIMEOUT_SECONDS = 10 * 60
# 起動からの上限。使い続けられても必ず作り直す
MAX_LIFETIME_SECONDS = 30 * 60
REAP_INTERVAL_SECONDS = 20


@dataclass
class Session:
    id: str
    lesson_id: str
    instance: object
    created_at: float = field(default_factory=time.monotonic)
    last_used_at: float = field(default_factory=time.monotonic)

    def touch(self) -> None:
        self.last_used_at = time.monotonic()

    def expired(self, now: float) -> bool:
        return (
            now - self.last_used_at > IDLE_TIMEOUT_SECONDS
            or now - self.created_at > MAX_LIFETIME_SECONDS
        )

    @property
    def expires_in(self) -> int:
        remaining = min(
            IDLE_TIMEOUT_SECONDS - (time.monotonic() - self.last_used_at),
            MAX_LIFETIME_SECONDS - (time.monotonic() - self.created_at),
        )
        return max(0, int(remaining))


class SessionManager:
    """演習コンテナを id で引けるように保持し、期限切れを回収する。"""

    def __init__(self, runner_factory):
        # 起動のたびにランナーを選ぶ。サーバー起動後に Docker を
        # 起動・停止しても、その時点の状態で判定できる。
        self._runner_factory = runner_factory
        self._sessions: dict[str, Session] = {}
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._reaper = threading.Thread(target=self._reap_loop, daemon=True)
        self._reaper.start()

    # ------------------------------------------------------------- 公開 API

    def create(self, lesson, code: str) -> Session:
        instance = self._runner_factory().launch(lesson, code)
        session = Session(
            id=uuid.uuid4().hex, lesson_id=lesson.id, instance=instance
        )
        with self._lock:
            self._sessions[session.id] = session
        return session

    def get(self, session_id: str) -> Session | None:
        with self._lock:
            session = self._sessions.get(session_id)
        if session is None:
            return None
        if session.expired(time.monotonic()):
            self.destroy(session_id)
            return None
        session.touch()
        return session

    def destroy(self, session_id: str) -> bool:
        with self._lock:
            session = self._sessions.pop(session_id, None)
        if session is None:
            return False
        session.instance.close()
        return True

    def destroy_all(self) -> None:
        with self._lock:
            sessions = list(self._sessions.values())
            self._sessions.clear()
        for session in sessions:
            session.instance.close()

    def shutdown(self) -> None:
        self._stop.set()
        self.destroy_all()

    @property
    def active_count(self) -> int:
        with self._lock:
            return len(self._sessions)

    # -------------------------------------------------------------- リーパー

    def _reap_loop(self) -> None:
        while not self._stop.wait(REAP_INTERVAL_SECONDS):
            now = time.monotonic()
            with self._lock:
                expired = [s for s in self._sessions.values() if s.expired(now)]
                for session in expired:
                    self._sessions.pop(session.id, None)
            for session in expired:
                session.instance.close()
