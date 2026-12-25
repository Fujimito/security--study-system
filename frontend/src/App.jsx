import { useEffect, useMemo, useRef, useState } from "react";
import Editor from "@monaco-editor/react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { AlertDialog } from "@astryxdesign/core/AlertDialog";
import { AppShell } from "@astryxdesign/core/AppShell";
import { Badge } from "@astryxdesign/core/Badge";
import { Banner } from "@astryxdesign/core/Banner";
import { Button } from "@astryxdesign/core/Button";
import { CodeBlock } from "@astryxdesign/core/CodeBlock";
import { Tab, TabList } from "@astryxdesign/core/TabList";
import { TextArea } from "@astryxdesign/core/TextArea";
import { Theme } from "@astryxdesign/core/theme";
import { neutralTheme } from "@astryxdesign/theme-neutral/built";
import { api } from "./api.js";
import * as storage from "./lib/storage.js";
import remarkCjkBold from "./remarkCjkBold.js";
import AttackPanel from "./components/AttackPanel.jsx";
import GradeResult from "./components/GradeResult.jsx";
import LessonNav from "./components/LessonNav.jsx";
import ThreatModel from "./components/ThreatModel.jsx";

// 題名は画面の見出しに出しているので、教材の先頭にある同じ見出しは省く
const stripTitle = (md) => md.replace(/^\s*# .*(\r?\n)+/, "");

export default function App() {
  const [mode, setMode] = useState(storage.loadMode);
  const [lessons, setLessons] = useState([]);
  const [lesson, setLesson] = useState(null);
  const [completed, setCompleted] = useState(storage.loadCompleted);
  const [loadError, setLoadError] = useState("");
  // undefined: 未確認 / "docker" / "local": 隔離なし / null: 演習できない
  const [runner, setRunner] = useState(undefined);
  const requestedId = useRef(null);

  function checkRunner() {
    api
      .health()
      .then((h) => setRunner(h.runner))
      .catch(() => {});
  }

  async function selectLesson(id) {
    requestedId.current = id;
    try {
      const detail = await api.getLesson(id);
      // 続けて別のレッスンを選んだときは、後から選んだ方を優先する
      if (requestedId.current !== id) return;
      setLesson(detail);
      setLoadError("");
      storage.saveLastLesson(id);
    } catch (e) {
      if (requestedId.current === id) setLoadError(e.message);
    }
  }

  function loadAll() {
    setLoadError("");
    checkRunner();
    api
      .listLessons()
      .then((list) => {
        setLessons(list);
        // 前回開いていたレッスンから再開する
        const last = storage.loadLastLesson();
        const first = list.find((l) => l.id === last) ?? list[0];
        if (first) selectLesson(first.id);
      })
      .catch((e) => setLoadError(e.message));
  }
  useEffect(loadAll, []);

  function markCompleted(id) {
    setCompleted((prev) => {
      if (prev.has(id)) return prev;
      const next = new Set(prev).add(id);
      storage.saveCompleted(next);
      return next;
    });
  }

  function toggleMode() {
    const next = mode === "dark" ? "light" : "dark";
    setMode(next);
    storage.saveMode(next);
  }

  const idx = lessons.findIndex((l) => l.id === lesson?.id);

  let content;
  if (loadError) {
    content = (
      <div className="page-message">
        <Banner
          status="error"
          title="学習用サーバーに接続できません"
          description={`start.bat の黒い画面が開いているか確認してから、もう一度試してください。（${loadError}）`}
          endContent={<Button label="もう一度試す" onClick={loadAll} />}
        />
      </div>
    );
  } else if (!lesson) {
    content = <p className="page-message">読み込み中…</p>;
  } else {
    content = (
      // key でレッスンごとに作り直す。これが無いと、前のレッスンの
      // 演習コンテナや採点結果が残ってしまう。
      <LessonView
        key={lesson.id}
        lesson={lesson}
        prev={lessons[idx - 1]}
        next={lessons[idx + 1]}
        isCompleted={completed.has(lesson.id)}
        mode={mode}
        runner={runner}
        onToggleMode={toggleMode}
        onSelect={selectLesson}
        onComplete={() => markCompleted(lesson.id)}
      />
    );
  }

  return (
    <Theme theme={neutralTheme} mode={mode}>
      <AppShell
        variant="section"
        mobileNav={{ breakpoint: "lg" }}
        banner={
          runner === null || runner === "local" ? (
            <Banner
              container="section"
              status="warning"
              title={
                runner === null
                  ? "Docker に接続できないため、演習と採点は使えません"
                  : "隔離なしで動いています"
              }
              description={
                runner === null
                  ? "教材は読めます。Docker Desktop を起動してから再確認してください。"
                  : "演習コードがこの PC 上で直接動きます。"
              }
              endContent={<Button label="再確認" onClick={checkRunner} />}
            />
          ) : undefined
        }
        sideNav={
          <LessonNav
            lessons={lessons}
            currentId={lesson?.id}
            completed={completed}
            runner={runner}
            onSelect={selectLesson}
          />
        }
      >
        {content}
      </AppShell>
    </Theme>
  );
}

function LessonView({
  lesson, prev, next, isCompleted, mode, runner, onToggleMode, onSelect, onComplete,
}) {
  const isReading = lesson.kind === "reading";
  const markdown = useMemo(() => stripTitle(lesson.content_markdown), [lesson]);

  return (
    <div className="lesson">
      <header className="lesson-head">
        <div className="lesson-title">
          <p className="hint">{lesson.chapter}章 {lesson.chapter_title}</p>
          <h1>{lesson.title}</h1>
          <div className="badges">
            {lesson.frequency_badge && (
              <span title={lesson.frequency_note || undefined}>
                <Badge label={`実際の発生頻度 ${lesson.frequency_badge}`} />
              </span>
            )}
            {isReading && <Badge label="読み物（採点なし）" />}
            {isCompleted && <Badge variant="success" label="完了" />}
          </div>
        </div>
        <div className="lesson-actions">
          <Button
            variant="ghost"
            label={mode === "dark" ? "明るい画面にする" : "暗い画面にする"}
            onClick={onToggleMode}
          />
          <Button
            label="前へ"
            tooltip={prev?.title}
            isDisabled={!prev}
            onClick={() => onSelect(prev.id)}
          />
          <Button
            label="次へ"
            tooltip={next?.title}
            isDisabled={!next}
            onClick={() => onSelect(next.id)}
          />
        </div>
      </header>

      <div className={isReading ? "panes panes-reading" : "panes"}>
        <section className="pane" aria-label="教材">
          <div className="reading-column stack">
            <ThreatModel threatModel={lesson.threat_model} />
            <article className="markdown">
              <ReactMarkdown remarkPlugins={[remarkGfm, remarkCjkBold]}>{markdown}</ReactMarkdown>
            </article>

            {isReading && (
              <div>
                <Button
                  variant="primary"
                  label={next ? "読み終えた・次のレッスンへ" : "読み終えた"}
                  onClick={() => {
                    onComplete();
                    if (next) onSelect(next.id);
                  }}
                />
              </div>
            )}
          </div>
        </section>

        {!isReading && (
          <Workbench
            lesson={lesson}
            next={next}
            mode={mode}
            isUnavailable={runner === null}
            onSelect={onSelect}
            onComplete={onComplete}
          />
        )}
      </div>
    </div>
  );
}

// 右側: コードを直して採点する画面と、攻撃を試す画面
function Workbench({ lesson, next, mode, isUnavailable, onSelect, onComplete }) {
  const [tab, setTab] = useState("code");
  const [code, setCode] = useState(
    () => storage.loadDraft(lesson.id).code ?? lesson.starter_code
  );
  const [prediction, setPrediction] = useState(
    () => storage.loadDraft(lesson.id).prediction ?? ""
  );
  const [isGrading, setIsGrading] = useState(false);
  const [grade, setGrade] = useState(null);
  const [hasGraded, setHasGraded] = useState(false);
  const [showSolution, setShowSolution] = useState(false);
  const [isResetOpen, setIsResetOpen] = useState(false);
  const resultRef = useRef(null);
  const editorRef = useRef(null);
  const isEdited = code !== lesson.starter_code;

  function changeCode(v) {
    setCode(v);
    storage.saveDraft(lesson.id, { code: v === lesson.starter_code ? undefined : v });
  }

  async function runGrade() {
    setIsGrading(true);
    setGrade(null);
    try {
      const res = await api.grade(lesson.id, code);
      setGrade(res);
      if (res.passed) onComplete();
    } catch (e) {
      setGrade({ error: e.message });
    } finally {
      setHasGraded(true);
      setIsGrading(false);
    }
  }

  // 結果はエディタの下に出るので、見える位置まで送る
  useEffect(() => {
    if (grade) resultRef.current?.scrollIntoView({ block: "start", behavior: "smooth" });
  }, [grade]);

  return (
    <section className="pane pane-work" aria-label="演習">
      <TabList value={tab} onChange={setTab} hasDivider>
        <Tab value="code" label="コードを読む・直す" />
        <Tab value="attack" label="攻撃してみる" />
      </TabList>

      {/* 切り替えても演習環境や入力が消えないよう、隠すだけにする */}
      <div className="work-body" hidden={tab !== "attack"}>
        <AttackPanel
          lessonId={lesson.id}
          attackForm={lesson.attack_form}
          isUnavailable={isUnavailable}
        />
      </div>

      <div className="work-body stack" hidden={tab !== "code"}>
        <div className="editor-head">
          <code>{lesson.editable}</code>
          <span className="hint">{isEdited ? "変更あり（自動で保存しています）" : "初期コード"}</span>
          <Button
            size="sm"
            variant="ghost"
            label="初期コードに戻す"
            isDisabled={!isEdited}
            onClick={() => setIsResetOpen(true)}
          />
        </div>
        <div className="editor-wrap">
          <Editor
            height="100%"
            defaultLanguage="python"
            theme={mode === "dark" ? "vs-dark" : "vs"}
            // value で毎回書き戻すと、速く入力したときに古い内容で上書きされて
            // 文字が消える。初期値だけ渡し、内容はエディタ側を正とする
            defaultValue={code}
            onMount={(editor) => (editorRef.current = editor)}
            onChange={(v) => changeCode(v ?? "")}
            loading="エディタを読み込み中…"
            options={{
              fontSize: 14,
              minimap: { enabled: false },
              scrollBeyondLastLine: false,
              automaticLayout: true,
              // 日本語の全角記号に警告の枠を付けない
              unicodeHighlight: { ambiguousCharacters: false },
            }}
          />
        </div>
        <TextArea
          label="予測（どこが危ないか）"
          description="攻撃を試す前に書いてみましょう。正誤は判定しません。"
          rows={2}
          value={prediction}
          onChange={(v) => {
            setPrediction(v);
            storage.saveDraft(lesson.id, { prediction: v });
          }}
          placeholder="例: ここに記号を入れると、処理の意味が変わりそう…"
          hasSpellCheck={false}
        />
        <div className="actions">
          <Button
            variant={grade?.passed ? "secondary" : "primary"}
            label={isGrading ? "採点中…" : "採点する"}
            onClick={runGrade}
            isLoading={isGrading}
            isDisabled={isUnavailable}
          />
          <Button
            label={showSolution ? "模範解答を隠す" : "模範解答を見る"}
            isDisabled={!hasGraded}
            onClick={() => setShowSolution((s) => !s)}
          />
          {!hasGraded && <span className="hint">模範解答は、一度採点すると見られます</span>}
        </div>

        <div ref={resultRef} className="stack result-anchor" aria-live="polite">
          <GradeResult
            result={grade}
            nextAction={
              next && (
                <Button
                  variant="primary"
                  label={`次のレッスンへ: ${next.title}`}
                  onClick={() => onSelect(next.id)}
                />
              )
            }
          />
        </div>

        {showSolution && (
          <CodeBlock
            title="模範解答（実務ではこう書く）"
            code={lesson.solution_code}
            language="python"
            width="100%"
          />
        )}
      </div>

      <AlertDialog
        isOpen={isResetOpen}
        onOpenChange={setIsResetOpen}
        title="初期コードに戻しますか？"
        description="このレッスンで書いたコードは消えます。"
        actionLabel="戻す"
        cancelLabel="やめる"
        onAction={() => {
          changeCode(lesson.starter_code);
          editorRef.current?.setValue(lesson.starter_code);
          setIsResetOpen(false);
        }}
      />
    </section>
  );
}
