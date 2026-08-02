"""模範解答。

監視に必要な情報（誰が・成功/失敗か）は残し、パスワードは一切残さない。

要点:
  - username と結果（success/failure）は記録する（総当たりや異常を検知するため）
  - password（およびトークン・OTP などの秘密）はログに含めない
  - 実務ではタイムスタンプ・送信元 IP・リクエスト ID なども足すと調査に役立つ
    （ただし個人情報・秘密の扱いには配慮する）
"""


def log_login_attempt(username, password, success):
    result = "success" if success else "failure"
    return f"login attempt user={username} result={result}"
