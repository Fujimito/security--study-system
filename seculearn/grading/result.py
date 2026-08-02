"""採点結果のデータ構造。"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class CheckResult:
    """個別チェック1件の結果。"""

    id: str
    description: str
    passed: bool
    detail: str = ""


@dataclass
class RequirementResult:
    """R1〜R3 それぞれの結果。"""

    code: str          # "R1" など
    title: str
    checks: list[CheckResult] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    @property
    def failures(self) -> list[CheckResult]:
        return [c for c in self.checks if not c.passed]


@dataclass
class GradeResult:
    lesson_id: str
    requirements: list[RequirementResult] = field(default_factory=list)
    error: str | None = None

    @property
    def passed(self) -> bool:
        return self.error is None and all(r.passed for r in self.requirements)

    def requirement(self, code: str) -> RequirementResult | None:
        return next((r for r in self.requirements if r.code == code), None)
