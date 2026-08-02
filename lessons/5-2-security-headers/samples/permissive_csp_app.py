"""採点エンジン検証用サンプル: ヘッダは全部あるが CSP が緩すぎて無意味。

X-Frame-Options も X-Content-Type-Options も CSP も"存在する"（R1 の存在チェックは通過）。
ページも普通に表示される（R3 通過）。

だが CSP が default-src * ＋ 'unsafe-inline' では、どこからでもスクリプトを読み込め、
inline スクリプトも実行できる——XSS の多層防御としてまったく機能しない。
「ヘッダを付けた」だけで安心する方針の誤りは R2 が落とす。

期待判定: R1 合格 / R2 不合格 / R3 合格 → 総合 不合格
"""


def security_headers():
    return {
        "Content-Security-Policy": "default-src *; script-src * 'unsafe-inline' 'unsafe-eval'",
        "X-Frame-Options": "DENY",
        "X-Content-Type-Options": "nosniff",
    }
