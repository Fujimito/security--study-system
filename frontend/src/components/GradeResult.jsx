// ステップ⑥ 採点結果。R1〜R4 を表示する。
// 不合格のときの detail（破り方の開示 = R4）が最大の学習機会なので、目立たせる。

export default function GradeResult({ result }) {
  if (!result) return null;

  if (result.error) {
    return (
      <div className="grade">
        <div className="error-box">
          <strong>コードを実行できませんでした</strong>
          <p className="error-hint">
            提出コードが起動時にエラーになった可能性があります（構文エラーや import 忘れなど）。
            下のログの最後の行を確認してください。
          </p>
          <pre className="check-detail">{result.error}</pre>
        </div>
      </div>
    );
  }

  return (
    <div className="grade">
      <div className={`grade-verdict ${result.passed ? "pass" : "fail"}`}>
        {result.passed ? "合格 🎉" : "不合格"}
      </div>

      {result.requirements.map((req) => {
        const failed = req.checks.filter((c) => !c.passed).length;
        // R1 は各ペイロードのリクエスト/応答ダンプが長く、初心者には情報過多。
        // 詳細は折りたたみ、まず「何件中何件」を示す。
        const collapseDetail = req.code === "R1";
        return (
          <div key={req.code} className="req">
            <div className="req-head">
              <span className={`req-mark ${req.passed ? "pass" : "fail"}`}>
                {req.passed ? "PASS" : "FAIL"}
              </span>
              <span className="req-title">
                {req.code}: {req.title}
              </span>
              {!req.passed && failed > 0 && (
                <span className="req-count">
                  {req.checks.length} 件中 {failed} 件 不合格
                </span>
              )}
            </div>

            <ul className="checks">
              {req.checks.map((c) => (
                <li key={c.id} className={c.passed ? "ok" : "ng"}>
                  <span className="check-icon">{c.passed ? "✓" : "✗"}</span>
                  <span className="check-desc">{c.description}</span>
                  <span className="check-id">{c.id}</span>
                  {!c.passed &&
                    c.detail &&
                    (collapseDetail ? (
                      <details className="check-fold">
                        <summary>リクエストと応答を見る</summary>
                        <pre className="check-detail">{c.detail}</pre>
                      </details>
                    ) : (
                      <pre className="check-detail">{c.detail}</pre>
                    ))}
                </li>
              ))}
            </ul>
          </div>
        );
      })}
    </div>
  );
}
