"""ログイン試行を1行のログにする（ここを修正します）。

username : 試行されたユーザー名
password : 試行されたパスワード（秘密！）
success  : 成功したか（True/False）

ログに残す1行の文字列を返す。

いまはパスワードをそのままログに書いている。ログは複数人が見て長期保存されるため、
これは秘密の重大な漏洩経路になる。
"""


def log_login_attempt(username, password, success):
    return f"login attempt user={username} password={password} success={success}"
