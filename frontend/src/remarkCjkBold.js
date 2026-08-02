import { visit } from "unist-util-visit";

/**
 * 日本語の全角括弧に隣接した強調（**「…」** など）を救済する remark プラグイン。
 *
 * CommonMark の flanking ルールは全角括弧（「」（）等）を句読点として扱うため、
 * `**「攻撃してよい」と明示的に…**` のような記法が強調と認識されず、
 * ** が本文にそのまま表示されてしまう。
 *
 * ここではパース後の text ノードに残った **…** を strong ノードへ変換する。
 * - 正しく解釈済みの強調は既に strong ノードなので二重処理されない
 * - コードブロック / インラインコードは text ノードではないため影響を受けない
 *   （Python の可変長引数や C 形式のコメントが壊れることはない）
 */
export default function remarkCjkBold() {
  const re = /\*\*(?=\S)([^*]+?)\*\*/g;

  return (tree) => {
    visit(tree, "text", (node, index, parent) => {
      if (!parent || index == null || !node.value.includes("**")) return;

      const parts = [];
      let last = 0;
      let m;
      re.lastIndex = 0;

      while ((m = re.exec(node.value))) {
        if (m.index > last) {
          parts.push({ type: "text", value: node.value.slice(last, m.index) });
        }
        parts.push({ type: "strong", children: [{ type: "text", value: m[1] }] });
        last = re.lastIndex;
      }

      if (!parts.length) return;
      if (last < node.value.length) {
        parts.push({ type: "text", value: node.value.slice(last) });
      }

      parent.children.splice(index, 1, ...parts);
      return index + parts.length; // 挿入したノードを再訪しない
    });
  };
}
