from .base import ExerciseInstance, Runner
from .docker import DockerNotAvailable, DockerRunner, docker_available
from .local import LocalRunner


def get_runner(kind: str = "auto") -> Runner:
    """ランナーを選ぶ。

    auto  : Docker が使えれば Docker、使えなければローカル実行にフォールバック
    docker: 常に Docker（使えなければエラー）
    local : 常にローカル実行（隔離なし・開発機専用）
    """
    if kind == "docker":
        return DockerRunner()
    if kind == "local":
        return LocalRunner()
    if kind == "auto":
        return DockerRunner() if docker_available() else LocalRunner()
    raise ValueError(f"不明なランナー: {kind}")


__all__ = [
    "DockerNotAvailable",
    "DockerRunner",
    "ExerciseInstance",
    "LocalRunner",
    "Runner",
    "docker_available",
    "get_runner",
]
