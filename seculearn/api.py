"""採点・演習の HTTP API（FastAPI）。

MVP なのでユーザー登録や永続化は持たない（企画書 第9章）。
フロントエンドが必要とするのは以下だけ:

  GET  /api/lessons                 レッスン一覧
  GET  /api/lessons/{id}            教材本文・初期コード・脅威モデル・模範解答
  POST /api/lessons/{id}/sessions   演習コンテナを起動（ステップ③用）
  POST /api/sessions/{sid}/attack   起動中のコンテナへログイン試行を送る
  DELETE /api/sessions/{sid}        コンテナを破棄
  POST /api/lessons/{id}/grade      提出コードを採点（R1〜R4）
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .grading import grade
from .grading.result import GradeResult
from .lesson import Lesson, discover_lessons, load_lesson
from .runners import DockerNotAvailable, get_runner
from .sessions import SessionManager

LESSONS_DIR = Path(__file__).resolve().parent.parent / "lessons"

BADGE = {"common": "🔴 頻出", "medium": "🟡 中", "rare": "⚪ 稀"}


class State:
    lessons: dict[str, Lesson] = {}
    manager: SessionManager | None = None


state = State()


@asynccontextmanager
async def lifespan(app: FastAPI):
    for lesson in discover_lessons(LESSONS_DIR):
        state.lessons[lesson.id] = lesson
    state.manager = SessionManager(lambda: get_runner("auto"))
    try:
        yield
    finally:
        if state.manager:
            state.manager.shutdown()


app = FastAPI(title="SecuLearn API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------- モデル

class AttackRequest(BaseModel):
    # ステップ③のフォーム入力。attack_form.fields の name をキーに持つ
    fields: dict[str, str] = {}


class GradeRequest(BaseModel):
    code: str


class _SafeDict(dict):
    """テンプレートに無いプレースホルダはそのまま残す。"""

    def __missing__(self, key):
        return "{" + key + "}"


def _template(obj, values: dict):
    """request 仕様の文字列プレースホルダ {name} を fields の値で置換する。"""
    if isinstance(obj, str):
        return obj.format_map(_SafeDict(values))
    if isinstance(obj, dict):
        return {k: _template(v, values) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_template(v, values) for v in obj]
    return obj


# -------------------------------------------------------------- ヘルパー

def _get_lesson(lesson_id: str) -> Lesson:
    lesson = state.lessons.get(lesson_id)
    if lesson is None:
        raise HTTPException(status_code=404, detail=f"レッスンが見つかりません: {lesson_id}")
    return lesson


def _get_code_lesson(lesson_id: str) -> Lesson:
    """演習・採点の対象になるレッスンを取得する。

    読み物レッスン（kind=reading）は starter も演習コンテナも持たないため、
    分かりにくい起動エラーになる前にここで弾く。
    """
    lesson = _get_lesson(lesson_id)
    if lesson.kind != "code":
        raise HTTPException(
            status_code=400,
            detail=f"レッスン {lesson_id} は読み物のため、演習・採点はできません",
        )
    return lesson


def _lesson_summary(lesson: Lesson) -> dict:
    return {
        "id": lesson.id,
        "title": lesson.title,
        "chapter": lesson.chapter,
        "chapter_title": lesson.meta.get("chapter_title", ""),
        "frequency": lesson.frequency,
        "frequency_badge": BADGE.get(lesson.frequency, ""),
        "kind": lesson.kind,
    }


def _serialize_grade(result: GradeResult) -> dict:
    return {
        "lesson_id": result.lesson_id,
        "passed": result.passed,
        "error": result.error,
        "requirements": [
            {
                "code": req.code,
                "title": req.title,
                "passed": req.passed,
                "checks": [
                    {
                        "id": c.id,
                        "description": c.description,
                        "passed": c.passed,
                        "detail": c.detail,
                    }
                    for c in req.checks
                ],
            }
            for req in result.requirements
        ],
    }


# ------------------------------------------------------------------- API

@app.get("/api/lessons")
def list_lessons() -> list[dict]:
    return [_lesson_summary(le) for le in state.lessons.values()]


@app.get("/api/lessons/{lesson_id}")
def get_lesson(lesson_id: str) -> dict:
    lesson = _get_lesson(lesson_id)
    return {
        **_lesson_summary(lesson),
        "content_markdown": lesson.content_markdown(),
        "threat_model": lesson.meta.get("threat_model", {}),
        "frequency_note": lesson.meta.get("frequency_note", ""),
        "notes": lesson.meta.get("notes", ""),
        "editable": lesson.editable,
        "starter_code": lesson.starter_code(),
        "solution_code": lesson.solution_code(),
        "attack_form": lesson.attack_form,
    }


@app.post("/api/lessons/{lesson_id}/sessions")
def create_session(lesson_id: str) -> dict:
    lesson = _get_code_lesson(lesson_id)
    try:
        session = state.manager.create(lesson, lesson.starter_code())
    except DockerNotAvailable as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"演習環境を起動できません: {exc}")
    return {"session_id": session.id, "lesson_id": lesson_id, "expires_in": session.expires_in}


@app.post("/api/sessions/{session_id}/attack")
def attack(session_id: str, req: AttackRequest) -> dict:
    session = state.manager.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="演習セッションが見つからないか、期限切れです")

    lesson = _get_lesson(session.lesson_id)
    form = lesson.attack_form
    if not form.get("request"):
        raise HTTPException(status_code=400, detail="このレッスンには攻撃フォームが定義されていません")

    spec = _template(form["request"], req.fields)
    try:
        resp = session.instance.send(spec)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=502, detail=f"演習環境へ到達できません: {exc}")

    body = None
    try:
        body = resp.json()
    except ValueError:
        pass
    return {
        "request": {"method": spec.get("method", "POST"), "path": spec["path"]},
        "status": resp.status_code,
        "body": body,
        "text": None if body is not None else (resp.text[:500] if resp.text else ""),
        "expires_in": session.expires_in,
    }


@app.delete("/api/sessions/{session_id}")
def delete_session(session_id: str) -> dict:
    return {"destroyed": state.manager.destroy(session_id)}


@app.post("/api/lessons/{lesson_id}/grade")
def grade_submission(lesson_id: str, req: GradeRequest) -> dict:
    lesson = _get_code_lesson(lesson_id)
    try:
        runner = get_runner("auto")
    except DockerNotAvailable as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    result = grade(lesson, req.code, runner)
    return _serialize_grade(result)


@app.get("/api/health")
def health() -> dict:
    try:
        runner = get_runner("auto").name
    except DockerNotAvailable:
        runner = None
    return {
        "ok": True,
        "active_sessions": state.manager.active_count if state.manager else 0,
        # "docker" / "local"（隔離なし）/ None（演習できない）
        "runner": runner,
    }
