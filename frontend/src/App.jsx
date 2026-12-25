import { useEffect, useState } from "react";
import Editor from "@monaco-editor/react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { api } from "./api.js";
import remarkCjkBold from "./remarkCjkBold.js";
import ThreatModel from "./components/ThreatModel.jsx";
import AttackPanel from "./components/AttackPanel.jsx";
import GradeResult from "./components/GradeResult.jsx";

// 完了レッスンの記録（ブラウザの localStorage に保存）。
const STORAGE_KEY = "seculearn.completed.v1";
function loadCompleted() {
  try {
    return new Set(JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]"));
  } catch {
    return new Set();
  }
}

export default function App() {
  const [lessons, setLessons] = useState([]);
  const [lesson, setLesson] = useState(null);
  const [code, setCode] = useState("");
  const [prediction, setPrediction] = useState("");
  const [grading, setGrading] = useState(false);
  const [grade, setGrade] = useState(null);
  const [showSolution, setShowSolution] = useState(false);
  const [hasGraded, setHasGraded] = useState(false);
  const [completed, setCompleted] = useState(loadCompleted);
  const [loadError, setLoadError] = useState("");

  // undefined: 未確認 / "docker" / "local": 隔離なし / null: 演習できない
  const [runner, setRunner] = useState(undefined);

  function checkRunner() {
    api
      .health()
      .then((h) => setRunner(h.runner))
      .catch(() => {});
  }
  useEffect(checkRunner, []);

  function markCompleted(id) {
    setCompleted((prev) => {
      if (prev.has(id)) return prev;
      const nextSet = new Set(prev);
      nextSet.add(id);
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify([...nextSet]));
      } catch {
        /* localStorage 不可でも致命ではない */
      }
      return nextSet;
    });
  }

  useEffect(() => {
    api
      .listLessons()
      .then((list) => {
        setLessons(list);
        if (list[0]) selectLesson(list[0].id);
      })
      .catch((e) => setLoadError(e.message));
  }, []);

  async function selectLesson(id) {
    setGrade(null);
    setShowSolution(false);
    setHasGraded(false);
    setPrediction("");
    try {
      const detail = await api.getLesson(id);
      setLesson(detail);
      setCode(detail.starter_code);
    } catch (e) {
      setLoadError(e.message);
    }
  }

  async function runGrade() {
    setGrading(true);
    setGrade(null);
    try {
      const res = await api.grade(lesson.id, code);
      setGrade(res);
      setHasGraded(true);
      if (res.passed) markCompleted(lesson.id);
    } catch (e) {
      setGrade({ error: e.message });
      setHasGraded(true);
    } finally {
      setGrading(false);
    }
  }

  if (loadError) {
    return (
      <div className="fatal">
        <h1>SecuLearn</h1>
        <div className="error-box">
          バックエンドに接続できません: {loadError}
          <br />
          <code>uvicorn seculearn.api:app</code> が起動しているか確認してください。
        </div>
      </div>
    );
  }

  if (!lesson) return <div className="loading">読み込み中…</div>;

  const isReading = lesson.kind === "reading";

  // 章ごとにグループ化（<optgroup> 用）。lessons は id 昇順で章順に並んでいる。
  const groups = [];
  for (const l of lessons) {
    const label = `${l.chapter}章 ${l.chapter_title || ""}`.trim();
    let g = groups.find((x) => x.label === label);
    if (!g) {
      g = { label, items: [] };
      groups.push(g);
    }
    g.items.push(l);
  }

  const idx = lessons.findIndex((l) => l.id === lesson.id);
  const prev = idx > 0 ? lessons[idx - 1] : null;
  const next = idx >= 0 && idx < lessons.length - 1 ? lessons[idx + 1] : null;

  return (
    <div className="app">
      <header className="topbar">
        <div className="brand">SecuLearn</div>
        <div className="nav">
          <button
            className="nav-btn"
            onClick={() => prev && selectLesson(prev.id)}
            disabled={!prev}
            title={prev ? `${prev.chapter}章 ${prev.title}` : ""}
          >
            ◀ 前
          </button>
          <select
            value={lesson.id}
            onChange={(e) => selectLesson(e.target.value)}
          >
            {groups.map((g) => (
              <optgroup key={g.label} label={g.label}>
                {g.items.map((l) => (
                  <option key={l.id} value={l.id}>
                    {completed.has(l.id) ? "✓ " : ""}{l.title} {l.kind === "reading" ? "📖" : ""}{l.frequency_badge}
                  </option>
                ))}
              </optgroup>
            ))}
          </select>
          <button
            className="nav-btn"
            onClick={() => next && selectLesson(next.id)}
            disabled={!next}
            title={next ? `${next.chapter}章 ${next.title}` : ""}
          >
            次 ▶
          </button>
        </div>
        <div className="progress-hint">
          <span className="done-count">✓ 完了 {completed.size}</span> / 全 {lessons.length}（現在 {idx + 1}）
        </div>
      </header>

      {(runner === null || runner === "local") && (
        <div className="runner-warning" role="alert">
          <span>
            {runner === null
              ? "Docker に接続できません。教材は読めますが、演習と採点は使えません。Docker Desktop を起動してから再確認してください。"
              : "隔離なしのローカル実行です。演習コードがこの PC 上で直接動きます。"}
          </span>
          <button className="btn" onClick={checkRunner}>再確認</button>
        </div>
      )}

      <div className={isReading ? "panes panes-reading" : "panes"}>
        {/* 左: 教材 */}
        <section className="pane pane-left">
          <div className="lesson-title">
            <h1>{lesson.title}</h1>
            <span className="freq">{lesson.frequency_badge}</span>
            {isReading && <span className="reading-badge">読み物（採点なし）</span>}
          </div>

          <ThreatModel threatModel={lesson.threat_model} />

          <article className="markdown">
            <ReactMarkdown remarkPlugins={[remarkGfm, remarkCjkBold]}>
              {lesson.content_markdown}
            </ReactMarkdown>
          </article>

          {!isReading && (
            <div className="predict">
              <h3>② どこが危ないか予測する</h3>
              <p className="muted">
                先へ進む前に書いてみましょう。正誤は判定しません。考えてから答えを見ると定着します。
              </p>
              <textarea
                value={prediction}
                onChange={(e) => setPrediction(e.target.value)}
                placeholder="例: username にシングルクォートを入れると SQL 文が壊れそう…"
                rows={3}
              />
            </div>
          )}

          {isReading && (
            <div className="reading-actions">
              <button
                className="btn primary"
                onClick={() => {
                  markCompleted(lesson.id);
                  if (next) selectLesson(next.id);
                }}
              >
                読み終えた{next ? "・次のレッスンへ →" : ""}
              </button>
              {completed.has(lesson.id) && <span className="done-badge">✓ 完了済み</span>}
            </div>
          )}
        </section>

        {/* 右: 演習（コードレッスンのみ） */}
        {!isReading && (
          <section className="pane pane-right">
            {/* key でレッスンごとに作り直す。これが無いとレッスンを切り替えても
                前のレッスンの演習コンテナ（sessionId）を使い続けてしまう。 */}
            <AttackPanel
              key={lesson.id}
              lessonId={lesson.id}
              attackForm={lesson.attack_form}
            />

            <div className="editor-block">
              <div className="panel-head">
                <h4>⑤ 防御コードを書く（{lesson.editable}）</h4>
                <button className="link" onClick={() => setCode(lesson.starter_code)}>
                  初期コードに戻す
                </button>
              </div>
              <div className="editor-wrap">
                <Editor
                  height="100%"
                  defaultLanguage="python"
                  theme="vs-dark"
                  value={code}
                  onChange={(v) => setCode(v ?? "")}
                  options={{
                    fontSize: 13,
                    minimap: { enabled: false },
                    scrollBeyondLastLine: false,
                    automaticLayout: true,
                  }}
                />
              </div>

              <div className="actions">
                <button className="btn primary" onClick={runGrade} disabled={grading}>
                  {grading ? "採点中…" : "⑥ 採点する"}
                </button>
                <button
                  className="link"
                  onClick={() => hasGraded && setShowSolution((s) => !s)}
                  disabled={!hasGraded}
                  title={hasGraded ? "" : "まず一度「採点する」を押すと解放されます"}
                >
                  {showSolution ? "模範解答を隠す" : "⑦ 実務ではこう書く（模範解答）"}
                </button>
                {!hasGraded && (
                  <span className="muted lock-hint">まず一度採点すると解放されます</span>
                )}
              </div>

              {showSolution && hasGraded && (
                <pre className="solution">{lesson.solution_code}</pre>
              )}
            </div>

            <GradeResult result={grade} />

            {grade?.passed && next && (
              <button className="btn primary next-lesson" onClick={() => selectLesson(next.id)}>
                次のレッスンへ → {next.chapter}章 {next.title}
              </button>
            )}
          </section>
        )}
      </div>
    </div>
  );
}
