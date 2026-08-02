"""演習用データ（学習者は編集しない）。

ユーザーには役割(role)がある。member は一般利用者、admin は管理者。
管理者向けのユーザー台帳（全員のメールと役割）は admin だけが見てよい。
"""

# token → username。server.py がこの対応で「認証済みの本人」を確定する。
# これは信頼できる値（サーバー側が発行したトークンから引くため）。
TOKENS = {
    "alice-token": "alice",
    "bob-token": "bob",
    "carol-token": "carol",
}

# ユーザー台帳。role はサーバーが管理する信頼できる属性であることに注意
# （リクエストから受け取る値ではない）。
USERS = {
    "alice": {"name": "alice", "role": "member", "email": "alice@example.com"},
    "bob":   {"name": "bob",   "role": "member", "email": "bob@example.com"},
    "carol": {"name": "carol", "role": "admin",  "email": "carol@example.com"},
}


def user_for_token(token: str):
    name = TOKENS.get(token)
    return USERS.get(name) if name else None


def all_users():
    # 管理者ページが返す一覧（全員の個人情報を含む）。
    return list(USERS.values())
