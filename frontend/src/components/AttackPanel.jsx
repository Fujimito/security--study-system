// ステップ③「攻撃してみる」。起動中の演習コンテナへリクエストを送る。
// フォームの項目はレッスンの attack_form 定義から動的に生成する（レッスン非依存）。

import { useEffect, useMemo, useState } from "react";
import { api } from "../api.js";

export default function AttackPanel({ lessonId, attackForm }) {
  const fields = useMemo(() => attackForm?.fields ?? [], [attackForm]);

  const [sessionId, setSessionId] = useState(null);
  const [status, setStatus] = useState("idle"); // idle | starting | ready | error
  const [error, setError] = useState("");
  const [values, setValues] = useState({});
  const [result, setResult] = useState(null);

  // レッスンが変わったら入力を初期化
  useEffect(() => {
    const init = {};
    fields.forEach((f) => (init[f.name] = ""));
    setValues(init);
    setResult(null);
  }, [fields]);

  // アンマウント時にコンテナを破棄する
  useEffect(() => {
    return () => {
      if (sessionId) api.destroySession(sessionId).catch(() => {});
    };
  }, [sessionId]);

  async function startSession() {
    setStatus("starting");
    setError("");
    try {
      const s = await api.createSession(lessonId);
      setSessionId(s.session_id);
      setStatus("ready");
    } catch (e) {
      setError(e.message);
      setStatus("error");
    }
  }

  async function sendAttack() {
    setResult(null);
    setError("");
    try {
      setResult(await api.attack(sessionId, { fields: values }));
    } catch (e) {
      setError(e.message);
      setStatus("idle");
      setSessionId(null);
    }
  }

  const setField = (name, v) => setValues((prev) => ({ ...prev, [name]: v }));
  const useSample = (s) => setValues({ ...values, ...s.fields });

  return (
    <div className="attack-panel">
      <div className="panel-head">
        <h4>③ 攻撃してみる</h4>
        {status === "ready" && <span className="badge-live">演習環境 起動中</span>}
      </div>

      {status !== "ready" && (
        <>
          <p className="muted">
            {attackForm?.description ||
              "使い捨ての演習環境（隔離された Docker コンテナ）を起動して試します。"}
          </p>
          <button className="btn" onClick={startSession} disabled={status === "starting"}>
            {status === "starting" ? "起動中…（初回は数秒）" : "演習環境を起動する"}
          </button>
        </>
      )}

      {status === "ready" && (
        <>
          <div className="attack-form">
            {fields.map((f) => (
              <label key={f.name}>
                {f.label || f.name}
                {f.type === "select" ? (
                  <select value={values[f.name] ?? ""} onChange={(e) => setField(f.name, e.target.value)}>
                    <option value="">選択…</option>
                    {(f.options || []).map((o) => (
                      <option key={o} value={o}>{o}</option>
                    ))}
                  </select>
                ) : (
                  <input
                    value={values[f.name] ?? ""}
                    onChange={(e) => setField(f.name, e.target.value)}
                    placeholder={f.placeholder || ""}
                    spellCheck={false}
                  />
                )}
              </label>
            ))}
            <button className="btn" onClick={sendAttack}>リクエストを送る</button>
          </div>

          {attackForm?.samples?.length > 0 && (
            <details className="samples">
              <summary>入力例</summary>
              <ul>
                {attackForm.samples.map((s, i) => (
                  <li key={i}>
                    <button className="link" onClick={() => useSample(s)}>使う</button>
                    {Object.entries(s.fields).map(([k, v]) => (
                      <span key={k}>
                        {" "}
                        <code>{k}={v || "(空)"}</code>
                      </span>
                    ))}
                    <span className="muted"> — {s.description}</span>
                  </li>
                ))}
              </ul>
            </details>
          )}

          {result && <AttackResult result={result} />}
        </>
      )}

      {error && <div className="error-box">{error}</div>}
    </div>
  );
}

function AttackResult({ result }) {
  const body = result.body;
  // JSON 応答で ok が真偽値なら合否を色で示す（SQLi / IDOR）。
  // HTML など JSON でない応答は、機械的に「突破」と断定せず中立表示にする（XSS）。
  const hasVerdict = body && typeof body.ok === "boolean";
  const state = hasVerdict ? (body.ok ? "breached" : "blocked") : "neutral";

  return (
    <div className={`attack-result ${state}`}>
      <div className="result-verdict">
        {hasVerdict
          ? body.ok
            ? "⚠️ 突破されました — この攻撃が通ってしまいました"
            : "🛡️ 防げています — この攻撃は拒否されました"
          : "ℹ️ 応答を確認してください"}
      </div>

      <div className="result-line">
        <span className={`status-pill ${state === "breached" ? "bad" : state === "blocked" ? "good" : ""}`}>
          {result.request.method} {result.request.path} → {result.status}
        </span>
      </div>

      <span>
        {hasVerdict
          ? body.ok
            ? "リクエストが成功し、データが返ってきました。返ってきた中身が、本来あなたに見えてよいものか確認しましょう。"
            : body.error
              ? `拒否 / エラー: ${body.error}`
              : "このリクエストは拒否されました。"
          : "サーバーの応答です。危険な入力がそのまま残っていないか、下の内容を確認しましょう。"}
      </span>

      {body !== null && body !== undefined && (
        <pre className="result-body">{JSON.stringify(body, null, 2)}</pre>
      )}
      {result.text && <pre className="result-body">{result.text}</pre>}
    </div>
  );
}
