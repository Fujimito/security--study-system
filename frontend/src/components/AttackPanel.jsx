// ステップ③「攻撃してみる」。起動中の演習コンテナへリクエストを送る。
// フォームの項目はレッスンの attack_form 定義から動的に生成する（レッスン非依存）。

import { useEffect, useState } from "react";
import { Badge } from "@astryxdesign/core/Badge";
import { Banner } from "@astryxdesign/core/Banner";
import { Button } from "@astryxdesign/core/Button";
import { CodeBlock } from "@astryxdesign/core/CodeBlock";
import { Selector } from "@astryxdesign/core/Selector";
import { TextArea } from "@astryxdesign/core/TextArea";
import { TextInput } from "@astryxdesign/core/TextInput";
import { api } from "../api.js";

// 今の入力がどの入力例と同じか。正規の操作を「突破」と表示しないために使う。
function matchSample(attackForm, values) {
  const names = (attackForm?.fields ?? []).map((f) => f.name);
  return (attackForm?.samples ?? []).find((s) =>
    names.every((n) => (s.fields?.[n] ?? "") === (values[n] ?? ""))
  );
}

function classify(attackForm, values) {
  // 入力欄が無いレッスンは、ok の値が攻撃の成否を表さない（エラー文の漏れなど）
  if (!attackForm?.fields?.length) return "observe";
  const sample = matchSample(attackForm, values);
  if (!sample) return "custom";
  return sample.legit ? "legit" : "attack";
}

export default function AttackPanel({ lessonId, attackForm, isUnavailable }) {
  const fields = attackForm?.fields ?? [];
  const samples = attackForm?.samples ?? [];

  const [sessionId, setSessionId] = useState(null);
  const [isStarting, setIsStarting] = useState(false);
  const [isSending, setIsSending] = useState(false);
  const [error, setError] = useState("");
  const [values, setValues] = useState({});
  const [result, setResult] = useState(null);

  // アンマウント時にコンテナを破棄する
  useEffect(() => {
    return () => {
      if (sessionId) api.destroySession(sessionId).catch(() => {});
    };
  }, [sessionId]);

  async function startSession() {
    setIsStarting(true);
    setError("");
    try {
      const s = await api.createSession(lessonId);
      setSessionId(s.session_id);
    } catch (e) {
      setError(e.message);
    } finally {
      setIsStarting(false);
    }
  }

  async function sendRequest() {
    setIsSending(true);
    setResult(null);
    setError("");
    const intent = classify(attackForm, values);
    // 未入力の欄も空文字として送る
    const payload = Object.fromEntries(fields.map((f) => [f.name, values[f.name] ?? ""]));
    try {
      setResult({ ...(await api.attack(sessionId, { fields: payload })), intent });
    } catch (e) {
      // 時間切れなどで環境が消えている。もう一度起動してもらう
      setError(e.message);
      setSessionId(null);
    } finally {
      setIsSending(false);
    }
  }

  const setField = (name, v) => setValues((prev) => ({ ...prev, [name]: v ?? "" }));

  return (
    <div className="stack">
      <p className="lead">
        {attackForm?.description ||
          "使い捨ての演習環境（隔離された Docker コンテナ）を起動して試します。"}
      </p>
      <p className="hint">ここで動くのは初期コードです。直したコードは「採点する」で確かめます。</p>

      {error && <Banner status="error" title="演習環境でエラーが起きました" description={error} />}

      {!sessionId ? (
        <div>
          <Button
            variant="primary"
            label={isStarting ? "起動中…（初回は数秒かかります）" : "演習環境を起動する"}
            onClick={startSession}
            isLoading={isStarting}
            isDisabled={isUnavailable}
          />
        </div>
      ) : (
        <>
          {samples.length > 0 && fields.length > 0 && (
            <section>
              <h3 className="block-title">入力例（選ぶと下の欄に入ります）</h3>
              <ul className="samples">
                {samples.map((s, i) => (
                  <li key={i}>
                    <button
                      type="button"
                      className="sample"
                      aria-pressed={matchSample(attackForm, values) === s}
                      onClick={() => {
                        setValues({ ...s.fields });
                        setResult(null);
                      }}
                    >
                      <Badge
                        variant={s.legit ? "info" : "error"}
                        label={s.legit ? "正規の操作" : "試す"}
                      />
                      <span>{s.description}</span>
                    </button>
                  </li>
                ))}
              </ul>
            </section>
          )}

          <form
            className="attack-form"
            onSubmit={(e) => {
              e.preventDefault();
              if (!isSending) sendRequest();
            }}
          >
            {fields.map((f) => {
              const common = {
                label: f.label || f.name,
                value: values[f.name] ?? "",
                onChange: (v) => setField(f.name, v),
              };
              if (f.type === "select") {
                return (
                  <Selector
                    key={f.name}
                    {...common}
                    value={values[f.name] || undefined}
                    options={(f.options || []).map(String)}
                    placeholder="選択してください"
                  />
                );
              }
              const text = { ...common, placeholder: f.placeholder || "", hasSpellCheck: false };
              return f.type === "textarea" ? (
                <TextArea key={f.name} {...text} rows={4} />
              ) : (
                <TextInput key={f.name} {...text} autoComplete="off" />
              );
            })}
            <div>
              <Button
                type="submit"
                variant="primary"
                label="リクエストを送る"
                isLoading={isSending}
              />
            </div>
          </form>

          {result && <AttackResult result={result} />}
        </>
      )}
    </div>
  );
}

// 入力した内容と ok の値から成否が分かるときだけ、結果を言い切る。
// HTML の応答（XSS）などは機械的に判定できないので、中身を見てもらう。
function describe({ body, intent }) {
  if (intent === "observe" || !body || typeof body.ok !== "boolean") {
    return {
      status: "info",
      title: "応答を確認してください",
      text: "危険なものや、見えてはいけないものが含まれていないか、下の内容を確かめましょう。",
    };
  }
  const reason = body.error ? `理由: ${body.error}` : "";
  if (intent === "legit") {
    return body.ok
      ? {
          status: "success",
          title: "正規の操作が成功しました",
          text: "対策を入れたあとも、この操作は通るままにする必要があります。",
        }
      : { status: "warning", title: "正規の操作が失敗しました", text: reason };
  }
  if (!body.ok) {
    return {
      status: "info",
      title: "このリクエストは通りませんでした",
      text: reason || "サーバーが拒否しました。別の入力も試してみましょう。",
    };
  }
  return intent === "attack"
    ? {
        status: "error",
        title: "突破されました",
        text: "本来は拒否すべきリクエストが通っています。何が返ってきたか、下の内容を確かめましょう。",
      }
    : {
        status: "warning",
        title: "リクエストが通りました",
        text: "攻撃のつもりで送った入力なら、突破されています。返ってきた中身が、見えてよいものか確かめましょう。",
      };
}

function AttackResult({ result }) {
  const { status, title, text } = describe(result);
  const { body } = result;
  return (
    <div className="stack" aria-live="polite">
      <Banner status={status} title={title} description={text} />
      <CodeBlock
        title={`${result.request.method} ${result.request.path} → ${result.status}`}
        hasLanguageLabel={false}
        code={
          body !== null && body !== undefined
            ? JSON.stringify(body, null, 2)
            : result.text || "（応答の本文はありません）"
        }
        language={body !== null && body !== undefined ? "json" : "plaintext"}
        width="100%"
        isWrapped
        maxHeight={320}
      />
    </div>
  );
}
