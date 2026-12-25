// ミニ脅威モデル（企画書 3.1）。全レッスン共通の導入。

import { Card } from "@astryxdesign/core/Card";

const LABELS = {
  trust_boundary: "信頼境界はどこか",
  attacker_goal: "攻撃者は何を得たいか",
  attacker_controls: "攻撃者が制御できるもの",
};

export default function ThreatModel({ threatModel }) {
  const rows = Object.entries(LABELS).filter(([key]) => threatModel?.[key]);
  if (rows.length === 0) return null;
  return (
    <Card variant="muted">
      <h2 className="block-title">まず脅威モデルを確認する</h2>
      <dl className="threat-list">
        {rows.map(([key, label]) => (
          <div key={key}>
            <dt>{label}</dt>
            <dd>{threatModel[key]}</dd>
          </div>
        ))}
      </dl>
    </Card>
  );
}
