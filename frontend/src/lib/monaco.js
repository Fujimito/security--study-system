// エディタ（Monaco）を手元の部品から読み込む。
// 既定では外部の CDN から取得するため、オフラインだと「Loading...」のまま使えない。
// Python しか扱わないので、必要な言語だけを含める。
import { loader } from "@monaco-editor/react";
import * as monaco from "monaco-editor/editor/editor.api.js";
import EditorWorker from "monaco-editor/editor/editor.worker.js?worker";
import "monaco-editor/features/register.all.js";
import "monaco-editor/languages/definitions/python/register.js";

self.MonacoEnvironment = { getWorker: () => new EditorWorker() };
loader.config({ monaco });
