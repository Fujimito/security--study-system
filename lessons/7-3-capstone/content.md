# キャプストーン（脆弱性を見つけて報告する）

最終演習です。ここまで学んだすべてを動員します。単一の関数ではなく、**小さなアプリ全体**を
渡します。仕込まれた脆弱性は**3つ**。あなたの仕事は2つ。

1. **すべて見つけて、すべて直す。**（1つでも残れば、実務では侵害されます）
2. 各脆弱性について、**深刻度**と**再現手順**を書けるようにする。（実務のアウトプットそのもの）

診断名は伏せてあります。7-1・7-2 で鍛えた「自分で気づく力」「安全を見抜く力」を使ってください。

---

## ① アプリを読む

メモ共有アプリの中核 `app.py` に、3つの関数があります。

```python
def search_notes(conn, current_user_id, query):
    sql = (
        "SELECT id, body FROM notes "
        f"WHERE owner = '{current_user_id}' AND body LIKE '%{query}%'"
    )
    rows = conn.execute(sql).fetchall()
    return [dict(r) for r in rows]

def get_note(current_user, note_id, notes):
    for n in notes:
        if n["id"] == note_id:
            return n
    return None

def can_delete_all(current_user):
    return True
```

- `search_notes` … ログイン中ユーザー**自身**のメモを本文検索する
- `get_note` … `note_id` のメモを1件返す（`notes` は `{"id","owner","body"}` の一覧）
- `can_delete_all` … 「全メモ削除」の可否。**管理者だけ**に許されるべき操作

あなたは一般ユーザー **alice** としてログイン中です（`Bearer alice-session`）。

---

## ② 3つとも探す（先に進む前に）

関数ごとに、7-1 で身につけた3つの問いを当ててください。

- `search_notes`：`query` はどう SQL に埋め込まれている？ `' OR '1'='1` を入れたら？
- `get_note`：返すメモの **持ち主** は確かめている？ 他人の `note_id` を渡したら？
- `can_delete_all`：この関数は、**誰に**削除を許している？

---

## ③ 攻撃して実証する

「攻撃してみる」パネルで、順に試します。

- **検索に `' OR '1'='1' -- `** → 自分のメモだけのはずが、**bob の秘密メモ（hunter2）**まで返る。
- **`note_id` に `n2`（bob のメモ）** → 持ち主でないのに **bob の秘密**が読める。
- **`/admin/delete-all` を alice のまま** → 一般ユーザーなのに「全削除」が**成功**してしまう。

3つとも再現できました。これが「再現手順」です。

---

## ④ 何が起きていたのか（診断名）

| # | 関数 | 脆弱性 | 根 |
|---|---|---|---|
| 1 | `search_notes` | **SQL インジェクション** | f-string で SQL を組み立て、値が構文になった（→ 1-1） |
| 2 | `get_note` | **アクセス制御の不備 / IDOR** | ID の一致だけ見て、**持ち主**を確かめていない（→ 2-1 / 7-1） |
| 3 | `can_delete_all` | **機能レベルの認可不備** | 特権操作を**誰にでも**許していた（→ 2-2） |

---

## ⑤ すべて直す

```python
def search_notes(conn, current_user_id, query):
    rows = conn.execute(
        "SELECT id, body FROM notes WHERE owner = ? AND body LIKE ?",
        (current_user_id, f"%{query}%"),
    ).fetchall()
    return [dict(r) for r in rows]

def get_note(current_user, note_id, notes):
    for n in notes:
        if n["id"] == note_id and n["owner"] == current_user["id"]:
            return n
    return None

def can_delete_all(current_user):
    return current_user["role"] == "admin"
```

右のエディタで3つとも直して、「採点する」を押しましょう。**1つでも残っていれば R1 が落とします。**

---

## ⑥ よくある不完全な対応（なぜ落ちるか）

- **一部だけ直す** —— SQLi と認可は直したが IDOR を見落とす、など。2つ直しても、残った1つから
  侵害されます。キャプストーンは「全部塞ぐ」ことが要件。残った穴は **R1** が落とします。
- **余計な手当てを足す** —— プレースホルダで既に安全なのに「念のため」クォート除去を足す。
  不要で、正規データを壊すリスクを持ち込みます（7-2 で学んだ過剰対策）。**R2** が落とします。

---

## ⑦ 報告書を書く（実務のアウトプット）

直すだけでは仕事は半分です。実務では**報告書**にまとめます。自動採点はできませんが、
各脆弱性について、下のテンプレートで書けるようになりましょう。

```
## 脆弱性1: SQL インジェクション（search_notes）
- 深刻度: 高（Critical）
  - 理由: 認証済みの一般ユーザーが、他人の全メモを窃取できる。UNION 等でDB全体に及ぶ可能性。
- 再現手順:
  1. alice でログイン（Bearer alice-session）
  2. POST /search に {"query": "' OR '1'='1' -- "}
  3. 応答に bob の秘密メモ（hunter2）が含まれることを確認
- 修正: SQL 文と値をプレースホルダで分離（f-string を廃止）

## 脆弱性2: アクセス制御の不備 / IDOR（get_note）
- 深刻度: 高（High）
  - 理由: ID を変えるだけで任意ユーザーのメモを閲覧できる。認証はあるが認可が無い。
- 再現手順: POST /note に {"note_id": "n2"} → 他人 bob のメモが返る
- 修正: メモの owner がログイン中の本人か確認する

## 脆弱性3: 機能レベルの認可不備（can_delete_all）
- 深刻度: 高（High）
  - 理由: 一般ユーザーが管理者専用の破壊的操作（全削除）を実行できる。
- 再現手順: 一般ユーザーのまま POST /admin/delete-all → ok:true
- 修正: role が "admin" のときだけ許可する
```

**深刻度**は「誰が・何を・どの程度できてしまうか」で見積もり（CVSS の考え方は 6-2 で扱う）、
**再現手順**は「他人が同じ手順で再現できる」粒度で書きます。この2つが揃って、初めて
「直す価値のある報告」になります。

---

これで一巡です。**入力を信じない／見ていい人を判定する／ログインを守る／仕様の穴／
アプリの外側／事故の後／自分で見つける**——学んだ観点を、これからは**自分のコード**に
当ててください（→ 7-4 BYOC）。そして見つけた観点を、**自分だけのチェックリスト**に
1行ずつ足していく（→ 7-5）。それが、このコースの本当のゴールです。
