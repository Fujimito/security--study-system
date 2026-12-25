"""プレビューしてよい URL かどうかを判定する（ここを修正します）。

url : 利用者が入力した URL（文字列）

取得してよければ True、だめなら False を返す。
業務で必要な取得先は news.example.com と blog.example.com（https）だけ。
"""


def is_allowed(url):
    # http か https で始まっていれば、どこへでも取りに行ってしまう。
    return url.startswith(("http://", "https://"))
