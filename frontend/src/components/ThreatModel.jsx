// ミニ脅威モデル（企画書 3.1）。全レッスン共通の導入。

const LABELS = {
  trust_boundary: "信頼境界はどこか",
  attacker_goal: "攻撃者は何を得たいか",
  attacker_controls: "攻撃者が制御できるもの",
};

export default function ThreatModel({ threatModel }) {
  if (!threatModel || Object.keys(threatModel).length === 0) return null;
  return (
    <div className="threat-model">
      <h3>🎯 まず脅威モデルを確認する</h3>
      <dl>
        {Object.entries(LABELS).map(([key, label]) =>
          threatModel[key] ? (
            <div key={key} className="threat-row">
              <dt>{label}</dt>
              <dd>{threatModel[key]}</dd>
            </div>
          ) : null
        )}
      </dl>
    </div>
  );
}
