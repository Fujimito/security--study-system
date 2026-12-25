"""模範解答。

AI はだまされるものとして扱い、外側のコードで権限を確かめる。
- 許可した操作だけを通し、知らない操作はすべて拒否する
- 参照できる範囲は、AI の言い分ではなくログイン中の担当者の権限で決める
- 影響の大きい操作は、担当者が承認した内容と完全に一致するときだけ実行する
"""


def authorize(call, user, approval, document):
    tool = call["tool"]
    if tool == "search_faq":
        return True
    if tool == "read_customer":
        return call["args"].get("customer_id") == user["customer_id"]
    if tool == "send_email":
        return approval is not None and approval == call
    return False
