"""API のスモークテスト。UI を作る前に、バックエンド単体で一連の流れを通す。

    python smoke_api.py [--runner local|docker]
"""

from __future__ import annotations

import argparse
import sys

from fastapi.testclient import TestClient

from seculearn import api


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runner", default="auto")
    args = parser.parse_args(argv)

    # get_runner をテスト用に固定したい場合に備える（既定は auto）
    if args.runner != "auto":
        from seculearn import runners
        api.get_runner = lambda kind="auto", _k=args.runner: runners.get_runner(_k)

    ok = True
    with TestClient(api.app) as client:
        print("GET /api/lessons")
        lessons = client.get("/api/lessons").json()
        print(f"  → {len(lessons)}件"
              f"（code {sum(1 for le in lessons if le['kind'] == 'code')} / "
              f"reading {sum(1 for le in lessons if le['kind'] == 'reading')}）")
        assert lessons, "レッスンが1件も無い"

        # 読み物レッスン（kind=reading）は starter も攻撃フォームも持たない。
        # 演習・採点の流れを試すので、最初のコードレッスンを対象にする。
        code_lessons = [le for le in lessons if le["kind"] == "code"]
        assert code_lessons, "コードレッスンが1件も無い"
        lid = code_lessons[0]["id"]
        print(f"  → 対象レッスン: {lid}")

        print(f"GET /api/lessons/{lid}")
        detail = client.get(f"/api/lessons/{lid}").json()
        print(f"  → title={detail['title']} / 教材{len(detail['content_markdown'])}字 "
              f"/ 脅威モデル{len(detail['threat_model'])}項目")
        assert detail["content_markdown"], "content.md が空"
        assert detail["starter_code"], "starter が空"

        print(f"POST /api/lessons/{lid}/sessions")
        session = client.post(f"/api/lessons/{lid}/sessions").json()
        sid = session["session_id"]
        print(f"  → session={sid[:8]}… expires_in={session['expires_in']}s")

        print("POST /api/sessions/{sid}/attack  （脆弱な初期コードを攻撃）")
        sample = detail["attack_form"]["samples"][0]["fields"]
        atk = client.post(f"/api/sessions/{sid}/attack", json={"fields": sample}).json()
        breached = bool((atk.get("body") or {}).get("ok"))
        print(f"  → status={atk['status']} body={atk['body']}")
        if not breached:
            print("  !! 初期コードは攻撃が通るはず。失敗"); ok = False

        print("DELETE /api/sessions/{sid}")
        print(f"  → {client.delete(f'/api/sessions/{sid}').json()}")

        print(f"POST /api/lessons/{lid}/grade  （初期コード → 不合格のはず）")
        g1 = client.post(f"/api/lessons/{lid}/grade",
                         json={"code": detail["starter_code"]}).json()
        print(f"  → passed={g1['passed']} "
              f"({', '.join(r['code']+':'+('○' if r['passed'] else '×') for r in g1['requirements'])})")
        if g1["passed"]:
            print("  !! 初期コードが合格してしまった"); ok = False

        print(f"POST /api/lessons/{lid}/grade  （模範解答 → 合格のはず）")
        g2 = client.post(f"/api/lessons/{lid}/grade",
                         json={"code": detail["solution_code"]}).json()
        print(f"  → passed={g2['passed']} "
              f"({', '.join(r['code']+':'+('○' if r['passed'] else '×') for r in g2['requirements'])})")
        if not g2["passed"]:
            print("  !! 模範解答が不合格になった"); ok = False

        # --- 読み物レッスン（kind=reading）---
        reading = [le for le in lessons if le["kind"] == "reading"]
        if reading:
            rid = reading[0]["id"]
            print(f"GET /api/lessons/{rid}  （読み物レッスン）")
            rdetail = client.get(f"/api/lessons/{rid}").json()
            print(f"  → 教材{len(rdetail['content_markdown'])}字 / starter='' / 攻撃フォーム無し")
            if not rdetail["content_markdown"]:
                print("  !! 読み物の本文が空"); ok = False

            # 読み物には演習コンテナも採点も無い。500 ではなく 400 で明示的に断ること。
            for path, label in ((f"/api/lessons/{rid}/sessions", "演習開始"),
                                (f"/api/lessons/{rid}/grade", "採点")):
                body = {} if path.endswith("sessions") else {"code": "x = 1"}
                resp = client.post(path, json=body)
                print(f"POST {path}  （{label} → 400 のはず）  → {resp.status_code}")
                if resp.status_code != 400:
                    print(f"  !! 読み物レッスンの{label}が 400 にならなかった"); ok = False

    print()
    print("スモークテスト: " + ("成功" if ok else "失敗"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
