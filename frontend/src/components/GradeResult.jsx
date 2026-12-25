// ステップ⑥ 採点結果。
// 不合格のときの detail（破り方の開示 = R4）が最大の学習機会なので、不合格の項目を先に出す。

import { Badge } from "@astryxdesign/core/Badge";
import { Banner } from "@astryxdesign/core/Banner";
import { Collapsible } from "@astryxdesign/core/Collapsible";

// 不合格のとき、次に何をすればよいか
const NEXT_STEP = {
  R1: "攻撃がまだ通ります。通ってしまった入力を見て、コードのどこで止めるべきか考えましょう。",
  R2: "対策の方針に問題があります。下の説明を読んで、別の書き方に変えましょう。",
  R3: "正規の操作まで止めています。普通の利用者が使えるように直しましょう。",
};

const TITLES = {
  R1: "攻撃を防げているか",
  R2: "対策の方針が正しいか",
  R3: "正規の操作を壊していないか",
};

export default function GradeResult({ result, nextAction }) {
  if (!result) return null;

  if (result.error) {
    return (
      <div className="stack">
        <Banner
          status="error"
          title="コードを実行できませんでした"
          description="書き間違い（構文エラー）や import 忘れの可能性があります。下のログの最後の行を確認してください。"
        />
        <pre className="detail">{result.error}</pre>
      </div>
    );
  }

  const failed = result.requirements.filter((r) => !r.passed);

  return (
    <div className="stack">
      <Banner
        status={result.passed ? "success" : "error"}
        title={result.passed ? "合格です" : "不合格です"}
        description={
          result.passed ? (
            "攻撃を防ぎ、正規の操作も壊していません。模範解答とも見比べてみましょう。"
          ) : (
            <ul className="next-steps">
              {failed.map((r) => (
                <li key={r.code}>{NEXT_STEP[r.code] ?? r.title}</li>
              ))}
            </ul>
          )
        }
      />
      {result.passed && nextAction && <div>{nextAction}</div>}
      {result.requirements.map((r) => (
        <Requirement key={r.code} requirement={r} />
      ))}
    </div>
  );
}

function Requirement({ requirement: r }) {
  const ng = r.checks.filter((c) => !c.passed);
  const ok = r.checks.filter((c) => c.passed);
  return (
    <section className="requirement">
      <div className="requirement-head">
        <Badge variant={r.passed ? "success" : "error"} label={r.passed ? "合格" : "不合格"} />
        <h3>{TITLES[r.code] ?? r.title}</h3>
        <span className="hint">{ok.length} / {r.checks.length} 件</span>
      </div>

      {ng.length > 0 && (
        <ul className="checks">
          {ng.map((c) => (
            <li key={c.id}>
              <span className="mark-ng" aria-hidden="true">✗</span>
              <div>
                {c.description} <code className="check-id">{c.id}</code>
                {c.detail &&
                  // R1 はリクエストと応答の記録が長いので、開いたときだけ見せる
                  (r.code === "R1" ? (
                    <Collapsible trigger={<span className="fold">送った攻撃と応答を見る</span>} defaultIsOpen={false}>
                      <pre className="detail">{c.detail}</pre>
                    </Collapsible>
                  ) : (
                    <pre className="detail">{c.detail}</pre>
                  ))}
              </div>
            </li>
          ))}
        </ul>
      )}

      {ok.length > 0 && (
        <Collapsible trigger={<span className="fold">合格した項目（{ok.length} 件）</span>} defaultIsOpen={false}>
          <ul className="checks">
            {ok.map((c) => (
              <li key={c.id}>
                <span className="mark-ok" aria-hidden="true">✓</span>
                <div>
                  {c.description} <code className="check-id">{c.id}</code>
                </div>
              </li>
            ))}
          </ul>
        </Collapsible>
      )}
    </section>
  );
}
