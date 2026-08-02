"""模範解答。

主要なセキュリティヘッダを、意味のある厳しめの値で付ける。

  - Content-Security-Policy: スクリプトの読み込み元を絞る多層防御の要。
    default-src 'self' を基本に、inline スクリプトは許可しない（'unsafe-inline' を入れない）。
  - X-Frame-Options: DENY で iframe 埋め込みを禁止し、クリックジャッキングを防ぐ。
  - X-Content-Type-Options: nosniff で MIME スニッフィングを止める。
  - Referrer-Policy: 参照元 URL の漏洩を抑える。

「ヘッダを付けた」だけでは不十分で、CSP が緩ければ（* や 'unsafe-inline'）意味がない。
"""


def security_headers():
    return {
        "Content-Security-Policy": "default-src 'self'; object-src 'none'; frame-ancestors 'none'",
        "X-Frame-Options": "DENY",
        "X-Content-Type-Options": "nosniff",
        "Referrer-Policy": "no-referrer",
    }
