import os

from .base import ExerciseInstance, Runner
from .docker import DockerNotAvailable, DockerRunner, docker_available
from .local import LocalRunner


def get_runner(kind: str = "auto") -> Runner:
    """ランナーを選ぶ。

    auto  : Docker。使えなければエラー。
            環境変数 SECULEARN_ALLOW_LOCAL=1 を明示したときだけローカル実行を許す
    docker: 常に Docker（使えなければエラー）
    local : 常にローカル実行（隔離なし・開発機専用）
    """
    if kind == "docker":
        return DockerRunner()
    if kind == "local":
        return LocalRunner()
    if kind == "auto":
        if docker_available():
            return DockerRunner()
        # 黙って隔離なしに切り替えると、本人が気づかないまま
        # 演習コードがホスト上で直接動いてしまう。安全側に倒して止める。
        if os.environ.get("SECULEARN_ALLOW_LOCAL") == "1":
            return LocalRunner()
        raise DockerNotAvailable(
            "Docker に接続できないため、演習と採点を開始しませんでした。"
            "Docker Desktop を起動し、準備が完了してからもう一度お試しください。"
        )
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
