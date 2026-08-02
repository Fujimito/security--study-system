"""採点エンジン検証用サンプル: パスワードの一部だけをログに残す。

「全部は載せていないから大丈夫」と、先頭数文字だけログに書いた"つもり"の対策。
用意した漏洩検知（フルのパスワード文字列）には引っかからない（R1 通過）。
username も結果も残るので監視もできる（R3 通過）。

だがパスワードの一部でも、桁数・文字種のヒントになり、総当たりを大幅に助ける。
秘密は「一部でも」ログに残してはいけない。この方針の誤りは R2 が落とす。

期待判定: R1 合格 / R2 不合格 / R3 合格 → 総合 不合格
"""


def log_login_attempt(username, password, success):
    return f"login user={username} pass_prefix={password[:3]} success={success}"
