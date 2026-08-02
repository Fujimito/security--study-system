# セキュリティヘッダ / CSP（多層防御）

入力対策（1-2 XSS）を頑張っても、どこかで1箇所すり抜ければ攻撃は成立します。
そこで**もう一枚の壁**——ブラウザ側の防御を効かせる**セキュリティヘッダ**が要ります。
**CSP**（Content-Security-Policy）はスクリプトの実行元を絞って XSS を封じ、
**X-Frame-Options** は iframe 埋め込みを禁じてクリックジャッキングを防ぎます。

第5章の2本目、そして **1-2 XSS の続編**です。「入力対策だけでは守り切れない、
**多層防御**が要る」というセキュリティの本質を体験します（🟡 中）。

---

## ① 脆弱なコードを読む

レスポンスに付けるヘッダを `security_headers()` が返します。いまは空です。

```python
def security_headers():
    return {}          # 防御ヘッダがゼロ
```

CSP も X-Frame-Options も無いので、XSS の多層防御もクリックジャッキング対策も
一切効いていません。

---

## ② どこが危ないか予測する（考えてから先へ）

- 1-2 の XSS 対策を1箇所忘れたとします。CSP が無いと、注入されたスクリプトはどうなりますか？
- あなたのページを攻撃者が透明な iframe で重ねたら（クリックジャッキング）、何を防げますか？

---

## ③ 攻撃してみる

「攻撃してみる」パネルで「リクエストを送る」を押し、設定されているヘッダを見てみましょう。

- `headers` が**空**です。CSP も X-Frame-Options も X-Content-Type-Options もありません。
- ブラウザ側の防御は何も働きません。入力対策の“最後の砦”が無い状態です。

---

## ④ なぜ成立するのか

**ブラウザに「何を許して何を禁じるか」を伝えていない**からです。
ヘッダが無ければ、ブラウザは既定の緩い挙動をします。

ただし、**「ヘッダを付けさえすればよい」わけではありません**。

- CSP に `*`（どこからでも）や `'unsafe-inline'`（inline スクリプト許可）を入れると、
  **付けていないのとほぼ同じ**。多層防御の意味がありません。
- 「厳しく絞る」ことに意味があります。`default-src 'self'` を基本に、必要な元だけ許可します。

このレッスンの採点は、**緩い CSP**（`*` や `'unsafe-inline'` 入り）を、
ヘッダが揃っていても**不合格**にします（→ ⑥）。

---

## ⑤ 防御コードを書く

主要ヘッダを、意味のある厳しめの値で返します。

```python
def security_headers():
    return {
        "Content-Security-Policy": "default-src 'self'; object-src 'none'; frame-ancestors 'none'",
        "X-Frame-Options": "DENY",
        "X-Content-Type-Options": "nosniff",
        "Referrer-Policy": "no-referrer",
    }
```

右のエディタで書き換えて、「採点する」を押しましょう。

---

## ⑦ 実務ではこう書く

- **CSP は段階的に厳しくする** — いきなり厳格にすると正規のスクリプトも壊れる。
  まず `Content-Security-Policy-Report-Only` で違反を観測し、直してから強制へ。
- **inline を避ける** — `'unsafe-inline'` を使わずに済むよう、スクリプトは外部ファイル化するか
  nonce / hash で個別許可する。これが CSP の効果を決める肝。
- **HTTPS を強制** — `Strict-Transport-Security`（HSTS）で常時 HTTPS を要求する。
- **Cookie 属性とセットで** — `HttpOnly` / `Secure` / `SameSite`（3-2, 3-4 参照）も“外側”の防御。
- **フレームワーク／ミドルウェアで一括付与** — 各レスポンスで付け忘れないよう、
  `flask-talisman`、`helmet`（Node）などで一元管理する。
- **定期的に検証** — securityheaders.com や CSP Evaluator で設定の穴を点検する。

セキュリティヘッダは「入力対策が破れても効く保険」。
**一枚の壁に頼らず、何枚も重ねる**——それが多層防御の考え方です。
