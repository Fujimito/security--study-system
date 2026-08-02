# SecuLearn

セキュリティを**手を動かして学ぶ**サイト。脆弱なコードの防御を自分で書き、
3層の採点（攻撃を防げたか／手口が正しいか／正規利用を壊していないか）で
「攻撃を防げた＝正しい対策」ではないことを体験する。

企画書は [PLAN.md](PLAN.md)。

## 概要

- 全 **30レッスン**（第0〜7章）。コード演習 25本＋読み物 5本
- 各コード演習は、意図的に脆弱なアプリを**隔離 Docker コンテナ**で起動し、実際に攻撃して防御コードを書く
- 採点は **R1（攻撃を防げたか）／ R2（手口の方針が正しいか）／ R3（正規利用を壊していないか）** の3層
  - 例: シングルクォートを自力エスケープする実装は、攻撃は全部防げても（R1○）方針が誤り（R2×）で不合格になる

## 使い方

前提: Python 3.12+ / Node.js / Docker Desktop（起動しておくこと）

```bash
# ① バックエンド（採点 API・演習コンテナ制御）
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python -m uvicorn seculearn.api:app --port 8000
```

```bash
# ② フロントエンド（別ターミナル）
cd frontend
npm install   # 初回のみ
npm run dev
```

ブラウザで `http://localhost:5173` を開く。

Docker が使えない場合は隔離なしのローカル実行に自動フォールバックする（開発機専用、**公開環境では使用しないこと**）。

## 仕様

### レッスンの2種類

| kind | 内容 | 例 |
|---|---|---|
| `code`（既定） | 教材 → 攻撃体験 → 防御コードを書いて採点 | SQLi, IDOR, CSRF など |
| `reading` | 教材のみ（採点なし） | 法と倫理、CVSS 判断など判断・知識型 |

### 採点エンジン（コードレッスン）

| 層 | 内容 | 何を防ぐか |
|---|---|---|
| **R1** | ペイロードスイートを実行し、攻撃が通らないか確認 | 対策していない／不十分 |
| **R2** | 提出コードを静的パターンチェック | 「防げたが誤った方針」（自力エスケープ・ブラックリスト等） |
| **R3** | 正常系リクエストを実行し、機能が壊れていないか確認 | 過剰な制限で正規利用者を締め出す |

3層とも合格して初めて合格。R1のみだと自力エスケープのような誤った対策が合格してしまうため、
R2で「手口の方針」を、R3で「壊していないか」を別軸として見る。

### レッスンはデータ

Python コードを1行も書かずに、`lessons/<id>/` へ YAML・Markdown・Dockerfile を置くだけで
新しいレッスンを追加できる。採点は「特定エンドポイント」に依存せず、
**任意の HTTP リクエスト仕様＋期待する応答**として定義する。

### 隔離（企画書 第8章）

演習コンテナは以下を満たす（`verify_isolation.py` で検証）:

- 外部インターネットへ到達不可（`--internal` ネットワーク + 中継 gateway コンテナ）
- 非 root（uid 10001）、ルートFS読み取り専用、ケーパビリティ全削除、権限昇格禁止
- メモリ 256MB / PID 128 / CPU 0.5 に制限
- ホストディレクトリはマウントせず、提出コード1ファイルのみ読み取り専用マウント
- セッション終了・アイドル時に自動破棄

## 構成

```
seculearn/
  api.py                 FastAPI（レッスン配信・演習セッション・採点）
  sessions.py            演習コンテナのセッション管理（アイドル自動破棄）
  lesson.py              レッスン定義（YAML）の読み込み
  cli.py                 1件採点する CLI
  runners/
    base.py              演習環境の共通インターフェース
    local.py             ローカル実行（隔離なし・開発機専用）
    docker.py            Docker 実行（隔離要件を満たす）
  grading/
    engine.py             R1（攻撃）/ R3（正常系）の実行
    matcher.py            応答の条件マッチング
    static_check.py       R2（静的パターンチェック）
    result.py             採点結果のデータ構造

frontend/                 React + Vite + Monaco Editor（2ペイン UI）
  src/App.jsx              画面全体・進捗管理
  src/components/          ThreatModel / AttackPanel / GradeResult

lessons/<id>/
  lesson.yaml              メタ情報・脅威モデル・攻撃フォーム定義
  content.md                教材本文
  payloads.yaml             R1: 攻撃リクエスト
  forbidden.yaml             R2: 禁止/必須パターン
  positive_tests.yaml       R3: 正常系リクエスト
  runtime/                   固定ファイル（学習者は編集不可）
  starter/app.py             学習者に渡す初期コード
  solution/app.py            模範解答
  samples/                   採点エンジン検証用の不正提出 + expectations.yaml
  Dockerfile

verify_pipeline.py       採点エンジンの検証（全レッスンの期待判定を突き合わせる）
verify_isolation.py      隔離要件の検証
smoke_api.py             API のスモークテスト
```

## レッスン一覧

| 章 | テーマ | 頻度 |
|---|---|---|
| 0 はじめに | 法と倫理 📖 ／ クライアント側検証は防御ではない | 🔴 |
| 1 入力を信じない | SQLi ／ XSS ／ コマンドインジェクション ／ パストラバーサル | ⚪〜🟡 |
| 2 見ていい人を判定する | IDOR ／ 権限昇格 ／ マスアサインメント | 🔴〜🟡 |
| 3 ログインを守る | パスワード保管 ／ セッション管理 ／ 総当たり対策 ／ CSRF | 🔴〜🟡 |
| 4 仕様の穴を突く | 金額改ざん ／ フロー飛ばし ／ レースコンディション ／ 状態遷移 | 🔴〜🟡 |
| 5 アプリの外側を固める | 情報露出 ／ セキュリティヘッダ ／ 安全でないデシリアライズ ／ スキャナのトリアージ 📖 ／ ロギング | 🔴〜🟡 |
| 6 事故が起きた後 | 鍵のローテーション ／ 深刻度評価(CVSS) 📖 ／ ログフォレンジック | 🔴〜🟡 |
| 7 自分で見つける | 診断名なし演習①② ／ キャプストーン ／ BYOC 📖 ／ レビューチェックリスト 📖 | 🔴 |

（📖 = 読み物レッスン。詳細はアプリ内で確認）

## 検証コマンド

```bash
# 採点エンジンの検証（全レッスンの期待判定を突き合わせる）
python verify_pipeline.py --runner docker

# 隔離要件の検証
python verify_isolation.py

# 1件だけ採点
python -m seculearn.cli lessons/1-1-sqli --submission lessons/1-1-sqli/solution/app.py
```

## 既知の制約

- **ローカル実行フォールバック（`--runner local`）は隔離されていない**。Docker が無い環境専用で、
  複数人に公開する構成では `--runner docker` を強制すること。
- **R2 は静的な正規表現チェック**であり、書き方を変えれば原理的にすり抜けうる。
  誤検出（正しい実装を落とす）を避ける方向で保守的に運用している。
