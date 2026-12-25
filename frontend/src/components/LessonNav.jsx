// 左のレッスン一覧。章ごとの進み具合と、今いる場所が常に見えるようにする。

import { useEffect } from "react";
import { ProgressBar } from "@astryxdesign/core/ProgressBar";
import {
  SideNav,
  SideNavHeading,
  SideNavItem,
  SideNavSection,
} from "@astryxdesign/core/SideNav";

export default function LessonNav({ lessons, currentId, completed, runner, onSelect }) {
  // 途中から再開したときも、今のレッスンが一覧の見える位置に来るようにする。
  // runner が分かると上に警告が出て一覧の高さが変わるので、そのときも合わせ直す
  useEffect(() => {
    document
      .querySelector('nav [aria-current="page"]')
      ?.scrollIntoView({ block: "center" });
  }, [currentId, runner]);

  const chapters = [];
  for (const l of lessons) {
    let c = chapters.find((x) => x.chapter === l.chapter);
    if (!c) {
      c = { chapter: l.chapter, title: l.chapter_title, items: [] };
      chapters.push(c);
    }
    c.items.push(l);
  }
  const doneCount = lessons.filter((l) => completed.has(l.id)).length;

  return (
    <SideNav
      aria-label="レッスン一覧"
      header={<SideNavHeading heading="SecuLearn" subheading="手を動かすセキュリティ学習" />}
      topContent={
        <div className="nav-progress">
          <ProgressBar
            label="完了したレッスン"
            value={doneCount}
            max={lessons.length || 1}
            variant="success"
            hasValueLabel
            formatValueLabel={(v) => `${v} / ${lessons.length}`}
          />
        </div>
      }
    >
      {chapters.map((c) => (
        <SideNavSection
          key={c.chapter}
          title={`${c.chapter}章 ${c.title || ""}`.trim()}
          endContent={
            <span className="nav-count">
              {c.items.filter((l) => completed.has(l.id)).length}/{c.items.length}
            </span>
          }
        >
          {c.items.map((l) => (
            <SideNavItem
              key={l.id}
              label={l.title}
              isSelected={l.id === currentId}
              onClick={() => onSelect(l.id)}
              endContent={
                completed.has(l.id) ? (
                  <span className="nav-done" role="img" aria-label="完了">✓</span>
                ) : l.kind === "reading" ? (
                  <span className="nav-count">読み物</span>
                ) : null
              }
            />
          ))}
        </SideNavSection>
      ))}
    </SideNav>
  );
}
