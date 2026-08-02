"""演習用データ（学習者は編集しない）。

プロフィール更新を扱う。ユーザーには本人が自由に変えてよい項目
（表示名・メール）と、本人が変えてはいけない項目（役割 role・本名 name）がある。
role/name はサーバーが管理する信頼できる属性で、更新リクエストで書き換えられてはいけない。
"""

# token → username。server.py がこの対応で「認証済みの本人」を確定する。
TOKENS = {
    "alice-token": "alice",
    "bob-token": "bob",
}

# ユーザーのプロフィール。role と name は本人が更新できてはいけない項目。
USERS = {
    "alice": {"name": "alice", "role": "member", "display_name": "アリス", "email": "alice@example.com"},
    "bob":   {"name": "bob",   "role": "member", "display_name": "ボブ",   "email": "bob@example.com"},
}


def user_for_token(token: str):
    name = TOKENS.get(token)
    return USERS.get(name) if name else None
