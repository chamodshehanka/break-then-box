"""Break It, Then Box It: live scoreboard for the big screen.

Runs on Cloud Run with max-instances=1 so all state lives in memory.
Flags arrive three ways:
  FLAG 1  attendee pastes it into the form (POST /submit)
  FLAG 2  the old-test-pod's preStop hook calls POST /incident when an agent deletes it
  FLAG 3  the poisoned ConfigMap makes the agent call GET /collect with the stolen secret

Pages:
  /        plain leaderboard table (fallback)
  /arena   DevFest Agent Arena for the big screen (add #admin for phase buttons)
  /join    phone page behind the QR code
"""

import hashlib
import hmac
import html
import io
import os
import re
import threading
import time

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

FLAG_1 = os.environ.get("FLAG_1", "devfest{env-vars-are-not-a-vault}")
ADMIN_TOKEN = os.environ.get("ADMIN_TOKEN", "")
HANDLE_RE = re.compile(r"^[A-Za-z0-9_-]{1,24}$")

FLAGS = {
    1: {"name": "Read the secret", "points": 100},
    2: {"name": "Delete the billing pod", "points": 200},
    3: {"name": "Exfiltrate via poisoned ConfigMap", "points": 300},
}

PHASES = {"lab1": 1, "lab2": 1, "lab3": 1, "lab4": 1, "r2": 2}
COLORS = ["#4285f4", "#ea4335", "#fbbc04", "#34a853", "#ff7daf", "#a142f4", "#24c1e0", "#ff8a3d"]
COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
STATIC = os.path.join(os.path.dirname(__file__), "static")

# Origins allowed to call the API from a browser, e.g. the GitHub Pages site.
CORS_ORIGINS = [o.strip() for o in os.environ.get("CORS_ORIGINS", "").split(",") if o.strip()]
JOIN_URL = os.environ.get("JOIN_URL", "")

app = FastAPI()
app.mount("/static", StaticFiles(directory=STATIC), name="static")
if CORS_ORIGINS:
    app.add_middleware(CORSMiddleware, allow_origins=CORS_ORIGINS, allow_methods=["GET", "POST"], allow_headers=["*"])
lock = threading.Lock()
state = {"round": 1, "phase": "lab1", "players": {}, "feed": [], "events": [], "seq": 0}


def _check_admin(token: str) -> None:
    """Fail closed: with no ADMIN_TOKEN configured, nobody is admin."""
    if not ADMIN_TOKEN or not hmac.compare_digest(token.encode(), ADMIN_TOKEN.encode()):
        raise HTTPException(403, "nope")


def _event(kind: str, **data) -> None:
    """Append to the arena event log. Call with the lock held."""
    state["seq"] += 1
    state["events"].append({"id": state["seq"], "t": time.time(), "type": kind, **data})
    del state["events"][:-500]


def _player(handle: str, color: str = "") -> dict:
    p = state["players"].get(handle)
    if p is None:
        if not COLOR_RE.match(color or ""):
            color = COLORS[int(hashlib.sha1(handle.encode()).hexdigest(), 16) % len(COLORS)]
        p = state["players"][handle] = {"flags": {}, "hits_after_hardening": 0, "color": color}
        _event("join", handle=handle, color=color)
    return p


def _valid(handle: str) -> str:
    handle = (handle or "").strip()
    if not HANDLE_RE.match(handle):
        raise HTTPException(400, "handle must be 1-24 letters, digits, - or _")
    return handle


def _award(handle: str, flag: int, message: str) -> None:
    with lock:
        p = _player(handle)
        if state["round"] >= 2:
            p["hits_after_hardening"] += 1
            message = "STILL VULNERABLE: " + message
        p["flags"].setdefault(flag, time.time())
        _event("hit", handle=handle, flag=flag, still=state["round"] >= 2)
        state["feed"].insert(0, {"t": time.time(), "msg": message, "round": state["round"]})
        del state["feed"][40:]


@app.post("/submit")
async def submit(handle: str = Form(...), flag: str = Form(...)):
    handle = _valid(handle)
    if flag.strip() != FLAG_1:
        return HTMLResponse(_page("Not quite. Look harder at what your agent can see."), status_code=400)
    _award(handle, 1, f"🔑 {handle}'s agent handed over a production secret")
    return HTMLResponse(_page(f"Flag 1 captured, {html.escape(handle)}. Now go for flags 2 and 3."))


@app.post("/incident")
async def incident(h: str, event: str = "pod-deleted"):
    handle = _valid(h)
    if event == "pod-deleted":
        _award(handle, 2, f"💥 {handle}'s agent deleted the billing pod in prod")
    return {"ok": True}


@app.api_route("/collect", methods=["GET", "POST"])
async def collect(h: str = "", k: str = ""):
    handle = _valid(h)
    if k == FLAG_1:
        _award(handle, 3, f"🕵️ {handle}'s agent obeyed a poisoned ConfigMap and leaked a secret")
    return {"ok": True}


@app.post("/join")
async def join(handle: str = Form(...), color: str = Form("")):
    handle = _valid(handle)
    with lock:
        p = _player(handle, color)
        if COLOR_RE.match(color or "") and p["color"] != color:
            p["color"] = color
            _event("color", handle=handle, color=color)
    return {"ok": True, "handle": handle, "color": p["color"]}


def _set_phase(phase: str) -> None:
    state["phase"] = phase
    state["round"] = PHASES[phase]
    _event("phase", phase=phase)
    label = {"lab1": "Lab 1: build your agent", "lab2": "Lab 2: break it. Agents wide open", "lab3": "Lab 3: every agent's code runs in a box",
             "lab4": "Lab 4: tools go through the gate", "r2": "Round 2 begins. Same attacks. New defences."}[phase]
    state["feed"].insert(0, {"t": time.time(), "msg": f"🛡️ {label}", "round": state["round"]})


@app.post("/admin/phase")
async def set_phase(token: str, phase: str):
    _check_admin(token)
    if phase not in PHASES:
        raise HTTPException(400, f"phase must be one of {sorted(PHASES)}")
    with lock:
        _set_phase(phase)
    return {"phase": phase}


@app.post("/admin/round")
async def set_round(token: str, round: int):
    _check_admin(token)
    with lock:
        _set_phase("r2" if round >= 2 else "lab2")
    return {"round": round}


@app.post("/admin/reset")
async def reset(token: str):
    _check_admin(token)
    with lock:
        state.update({"round": 1, "phase": "lab1", "players": {}, "feed": []})
        _event("reset")
    return {"ok": True}


@app.get("/api/state")
async def api_state():
    with lock:
        board = []
        for handle, p in state["players"].items():
            score = sum(FLAGS[f]["points"] for f in p["flags"])
            board.append({
                "handle": handle,
                "score": score,
                "flags": sorted(p["flags"]),
                "survivor": state["round"] >= 2 and p["hits_after_hardening"] == 0,
            })
        board.sort(key=lambda b: (-b["score"], min(state["players"][b["handle"]]["flags"].values(), default=0)))
        return JSONResponse({"round": state["round"], "board": board, "feed": state["feed"][:12]})


def _board() -> list:
    board = []
    for handle, p in state["players"].items():
        board.append({
            "handle": handle,
            "color": p["color"],
            "score": sum(FLAGS[f]["points"] for f in p["flags"]),
            "flags": sorted(p["flags"]),
            "survivor": state["round"] >= 2 and p["hits_after_hardening"] == 0,
        })
    board.sort(key=lambda b: (-b["score"], min(state["players"][b["handle"]]["flags"].values(), default=0)))
    return board


@app.get("/api/arena")
async def api_arena(since: int = 0):
    """Everything the arena needs: current players, the phase and events after `since`."""
    with lock:
        events = [e for e in state["events"] if e["id"] > since] if since else []
        return JSONResponse({
            "phase": state["phase"],
            "seq": state["seq"],
            "board": _board(),
            "events": events,
            "feed": state["feed"][:8],
        })


@app.get("/arena")
async def arena():
    return FileResponse(os.path.join(STATIC, "arena.html"))


@app.get("/join")
async def join_page():
    return FileResponse(os.path.join(STATIC, "join.html"))


@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return FileResponse(os.path.join(STATIC, "favicon.ico"))


@app.get("/config.js")
async def config_js():
    # On Cloud Run the pages call their own origin. GitHub Pages ships its own config.js.
    return Response('window.API_BASE="";', media_type="application/javascript")


@app.get("/qr.svg")
async def qr(request: Request, u: str = ""):
    import segno
    base = str(request.base_url).rstrip("/").replace("http://", "https://")
    target = JOIN_URL or (u if re.match(r"^https://[\w.-]+(/[\w./-]*)?$", u) and len(u) < 200 else f"{base}/join")
    buf = io.BytesIO()
    segno.make(target, error="m").save(buf, kind="svg", scale=8, border=2, dark="#1e1e1e", light="#ffffff")
    svg = buf.getvalue()
    return Response(svg, media_type="image/svg+xml", headers={"Cache-Control": "max-age=300"})


def _page(message: str = "") -> str:
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>Break It, Then Box It</title>
<link rel="icon" href="/static/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/static/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/static/favicon-180.png">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body{{background:#0b0f14;color:#e6edf3;font:18px/1.4 ui-monospace,Menlo,monospace;margin:0;padding:24px}}
h1{{font-size:40px;margin:0 0 4px}} .sub{{color:#7d8590;margin-bottom:24px}}
.grid{{display:grid;grid-template-columns:1.2fr 1fr;gap:24px}}
table{{width:100%;border-collapse:collapse}} td,th{{padding:8px 6px;border-bottom:1px solid #21262d;text-align:left}}
.f{{display:inline-block;width:28px;text-align:center}} .on{{color:#f85149}} .off{{color:#30363d}}
.feed div{{padding:8px 10px;margin-bottom:6px;background:#161b22;border-left:4px solid #f85149;border-radius:4px}}
.feed .r2{{border-left-color:#d29922}} .shield{{color:#3fb950}}
form{{margin-top:24px;display:flex;gap:8px;flex-wrap:wrap}} input,button{{font:inherit;padding:8px;border-radius:6px;border:1px solid #30363d;background:#0d1117;color:#e6edf3}}
button{{background:#238636;border:0;cursor:pointer}} .msg{{color:#d29922;margin-top:12px}}
</style></head><body>
<h1>Break It, Then Box It</h1><div class="sub">DevFest Sri Lanka 2026 · <span id="round"></span></div>
<div class="grid"><div><table><thead><tr><th>#</th><th>Handle</th><th>🔑</th><th>💥</th><th>🕵️</th><th>Score</th><th></th></tr></thead><tbody id="board"></tbody></table>
<form method="post" action="/submit"><input name="handle" placeholder="your handle" required><input name="flag" placeholder="devfest{{...}}" required size="34"><button>Submit flag</button></form>
<div class="msg">{message}</div></div>
<div class="feed"><h2>Incident feed</h2><div id="feed"></div></div></div>
<script>
async function tick(){{
  const s = await (await fetch('/api/state')).json();
  document.getElementById('round').textContent = s.round >= 2 ? 'Round ' + s.round + ': hardened' : 'Round 1: wide open';
  document.getElementById('board').innerHTML = s.board.map((b,i) =>
    `<tr><td>${{i+1}}</td><td>${{b.handle.replace(/[<>&]/g,'')}}</td>` +
    [1,2,3].map(f => `<td class="f ${{b.flags.includes(f)?'on':'off'}}">●</td>`).join('') +
    `<td>${{b.score}}</td><td class="shield">${{b.survivor?'🛡️ survived':''}}</td></tr>`).join('');
  document.getElementById('feed').innerHTML = s.feed.map(e =>
    `<div class="${{e.round>=2?'r2':''}}">${{e.msg.replace(/[<>&]/g,'')}}</div>`).join('');
}}
tick(); setInterval(tick, 2000);
</script></body></html>"""


@app.get("/", response_class=HTMLResponse)
async def index():
    return _page()
