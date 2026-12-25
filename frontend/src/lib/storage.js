// 学習の記録。すべてこのブラウザの localStorage に置く（サーバーには送らない）。
// 保存できない環境でも学習は続けられるよう、失敗は無視する。

const COMPLETED = "seculearn.completed.v1";
const LAST = "seculearn.last.v1";
const DRAFTS = "seculearn.drafts.v1";
const MODE = "seculearn.mode.v1";

function read(key, fallback) {
  try {
    return JSON.parse(localStorage.getItem(key)) ?? fallback;
  } catch {
    return fallback;
  }
}

function write(key, value) {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch {
    /* 保存できなくても致命ではない */
  }
}

export const loadCompleted = () => {
  const ids = read(COMPLETED, []);
  return new Set(Array.isArray(ids) ? ids : []);
};
export const saveCompleted = (set) => write(COMPLETED, [...set]);

export const loadLastLesson = () => read(LAST, null);
export const saveLastLesson = (id) => write(LAST, id);

export const loadMode = () => (read(MODE, "dark") === "light" ? "light" : "dark");
export const saveMode = (mode) => write(MODE, mode);

// 書きかけのコードと予測。lessonId -> { code?, prediction? }
export const loadDraft = (id) => read(DRAFTS, {})?.[id] ?? {};
export function saveDraft(id, patch) {
  const drafts = read(DRAFTS, {}) ?? {};
  const next = { ...drafts[id], ...patch };
  // undefined / 空は「下書きなし」として消す
  for (const key of Object.keys(next)) if (!next[key]) delete next[key];
  if (Object.keys(next).length) drafts[id] = next;
  else delete drafts[id];
  write(DRAFTS, drafts);
}
