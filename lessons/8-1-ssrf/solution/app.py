"""模範解答。

危険な宛先を数え上げるのではなく、業務で必要な宛先だけを許可する。
URL は文字列のまま比べず、必ず分解してからホスト名を「完全一致」で比べる。
"""

from urllib.parse import urlsplit

ALLOWED_HOSTS = {"news.example.com", "blog.example.com"}


def is_allowed(url):
    try:
        parts = urlsplit(url)
        port = parts.port
    except ValueError:
        # 解釈できない URL は通さない
        return False
    return (
        parts.scheme == "https"
        and parts.hostname in ALLOWED_HOSTS
        and port in (None, 443)
    )
