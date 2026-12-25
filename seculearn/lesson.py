"""レッスン定義の読み込み。

レッスンはコードではなくデータ（YAML + ファイル）として持つ。
新しいレッスンを追加するときに Python を書かなくて済むことを狙う。

## 採点は「HTTP リクエスト仕様 + 期待」で表す

SQLi は「ログインが突破できたか」、IDOR は「他人のリソースを読めたか」と、
攻撃の形はレッスンごとに違う。そこで採点対象を login/password のような
特定形式に固定せず、任意の HTTP リクエストと、その応答に対する期待として持つ。

    payloads.yaml … 攻撃。breach_when が真なら「突破された」＝不合格
    positive_tests.yaml … 正常系。expect が全て満たされないと不合格

これにより、演習アプリのエンドポイントが変わっても採点エンジンは変えずに済む。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml


@dataclass(frozen=True)
class Interaction:
    """1回の HTTP やり取り（攻撃 or 正常系テスト）。

    request    : {method, path, headers, json} のリクエスト仕様
    conditions : 攻撃なら breach_when（真＝突破）、正常系なら expect（真＝正常）
    """

    id: str
    description: str
    request: dict
    conditions: dict


@dataclass(frozen=True)
class Rule:
    id: str
    pattern: str
    message: str


@dataclass
class Lesson:
    root: Path
    meta: dict
    payloads: list[Interaction] = field(default_factory=list)
    positive_tests: list[Interaction] = field(default_factory=list)
    forbidden: list[Rule] = field(default_factory=list)
    required: list[Rule] = field(default_factory=list)

    @property
    def id(self) -> str:
        return self.meta["id"]

    @property
    def title(self) -> str:
        return self.meta["title"]

    @property
    def kind(self) -> str:
        """レッスン種別。"code"（既定, 演習＋採点）または "reading"（解説のみ）。

        reading は法と倫理・スキャナのトリアージ・CVSS 判断など、機械採点に馴染まない
        判断・知識型のために用いる。starter/solution/payloads を持たず content.md だけを表示する。
        """
        return self.meta.get("kind", "code")

    @property
    def editable(self) -> str:
        return self.meta.get("editable", "app.py")

    @property
    def entrypoint(self) -> str:
        return self.meta.get("entrypoint", "server.py")

    @property
    def health_path(self) -> str:
        return self.meta.get("health_path", "/__health")

    @property
    def container_port(self) -> int:
        return int(self.meta.get("container_port", 8000))

    @property
    def requires_docker(self) -> bool:
        """イメージ内に用意したファイルが必要で、ローカル実行では成立しないレッスン。"""
        return bool(self.meta.get("requires_docker", False))

    @property
    def attack_form(self) -> dict:
        """ステップ③「攻撃してみる」の入力フォーム定義（UI 用）。"""
        return self.meta.get("attack_form", {})

    @property
    def frequency(self) -> str:
        return self.meta.get("frequency", "")

    @property
    def chapter(self) -> int:
        return int(self.meta.get("chapter", 0))

    def starter_code(self) -> str:
        # reading レッスンは starter を持たない。欠如時は空文字を返す。
        path = self.root / "starter" / self.editable
        return path.read_text(encoding="utf-8") if path.exists() else ""

    def solution_code(self) -> str:
        path = self.root / "solution" / self.editable
        return path.read_text(encoding="utf-8") if path.exists() else ""

    def content_markdown(self) -> str:
        path = self.root / "content.md"
        return path.read_text(encoding="utf-8") if path.exists() else ""


def _load_yaml(path: Path) -> dict:
    if not path.exists():
        return {}
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def discover_lessons(lessons_dir: Path) -> list[Lesson]:
    """lessons/ 配下の lesson.yaml を持つディレクトリを全て読み込む。"""
    lessons = [
        load_lesson(child)
        for child in sorted(Path(lessons_dir).iterdir())
        if child.is_dir() and (child / "lesson.yaml").exists()
    ]
    lessons.sort(key=lambda le: le.id)
    return lessons


def _interactions(items: list[dict], condition_key: str) -> list[Interaction]:
    return [
        Interaction(
            id=item["id"],
            description=item.get("description", ""),
            request=item["request"],
            conditions=item.get(condition_key, {}),
        )
        for item in items
    ]


def load_lesson(root: Path) -> Lesson:
    root = Path(root)
    meta = _load_yaml(root / "lesson.yaml")
    if not meta:
        raise FileNotFoundError(f"lesson.yaml が見つかりません: {root}")

    payloads = _interactions(
        _load_yaml(root / "payloads.yaml").get("payloads", []), "breach_when"
    )
    positive_tests = _interactions(
        _load_yaml(root / "positive_tests.yaml").get("tests", []), "expect"
    )

    rules_doc = _load_yaml(root / "forbidden.yaml")
    to_rules = lambda key: [  # noqa: E731
        Rule(id=r["id"], pattern=r["pattern"], message=r.get("message", "").strip())
        for r in rules_doc.get(key, [])
    ]

    return Lesson(
        root=root,
        meta=meta,
        payloads=payloads,
        positive_tests=positive_tests,
        forbidden=to_rules("forbidden"),
        required=to_rules("required"),
    )
