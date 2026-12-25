// バックエンド API の薄いラッパー。

async function request(path, options) {
  const resp = await fetch(`/api${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!resp.ok) {
    let detail = resp.statusText;
    try {
      detail = (await resp.json()).detail || detail;
    } catch {
      /* JSON でなければステータステキストのまま */
    }
    throw new Error(detail);
  }
  return resp.json();
}

export const api = {
  health: () => request("/health"),
  listLessons: () => request("/lessons"),
  getLesson: (id) => request(`/lessons/${id}`),
  createSession: (id) => request(`/lessons/${id}/sessions`, { method: "POST" }),
  attack: (sid, payload) =>
    request(`/sessions/${sid}/attack`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  destroySession: (sid) => request(`/sessions/${sid}`, { method: "DELETE" }),
  grade: (id, code) =>
    request(`/lessons/${id}/grade`, {
      method: "POST",
      body: JSON.stringify({ code }),
    }),
};
