"""Blind judging page for the owner's E6 verdicts (stdlib only).

    python3 tools/judge_ui/server.py [--manifest results/human_judge/manifest.json] [--port 8796] [--bind 127.0.0.1]

manifest.json: {"items": [{"id": str, "clip": path to mp4 (absolute or repo-relative), "label": str}]}, already
shuffled, with no model scores in it. --bind (or JUDGE_BIND) picks the interface; the default
serves this machine only. Verdicts append to results/human_judge/verdicts.jsonl (last one per id wins).
"""
import argparse, json, os, time
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("--manifest", default="results/human_judge/manifest.json")
ap.add_argument("--port", type=int, default=8796)
ap.add_argument("--bind", default=os.environ.get("JUDGE_BIND", "127.0.0.1"))
a = ap.parse_args()
MAN = os.path.join(ROOT, a.manifest)
OUT = os.path.join(os.path.dirname(MAN), "verdicts.jsonl")

def manifest():
    m = json.load(open(MAN))
    for it in m["items"]:
        it["_path"] = it["clip"] if os.path.isabs(it["clip"]) else os.path.join(ROOT, it["clip"])
    return m

def verdicts():
    v = {}
    if os.path.exists(OUT):
        for l in open(OUT):
            r = json.loads(l)
            if r["verdict"] == "undo": v.pop(r["id"], None)
            else: v[r["id"]] = r
    return v

class H(SimpleHTTPRequestHandler):
    def log_message(self, *x): pass
    def _json(self, obj, code=200):
        b = json.dumps(obj).encode(); self.send_response(code)
        self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        p = self.path.split("?")[0]
        if p in ("/", "/index.html"):
            b = open(os.path.join(HERE, "index.html"), "rb").read(); self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(b)))
            self.end_headers(); self.wfile.write(b); return
        if p == "/api/state":
            m = manifest(); v = verdicts()
            items = [{"id": it["id"], "label": it["label"], "n": i} for i, it in enumerate(m["items"])]
            return self._json({"items": items, "verdicts": {k: {"verdict": r["verdict"], "note": r.get("note", ""), "clauses": r.get("clauses", [])} for k, r in v.items()}})
        if p.startswith("/static/") and "/.." not in p:
            f = os.path.join(HERE, p.lstrip("/"))
            if not os.path.isfile(f): return self.send_error(404)
            b = open(f, "rb").read(); self.send_response(200)
            self.send_header("Content-Type", "font/woff2" if f.endswith(".woff2") else "application/octet-stream")
            self.send_header("Cache-Control", "max-age=86400"); self.send_header("Content-Length", str(len(b)))
            self.end_headers(); self.wfile.write(b); return
        if p.startswith("/clip/"):
            cid = p[len("/clip/"):]
            it = next((x for x in manifest()["items"] if x["id"] == cid), None)
            if not it: return self.send_error(404)
            data = open(it["_path"], "rb").read(); rng = self.headers.get("Range")
            if rng:
                s, e = rng.replace("bytes=", "").split("-"); s = int(s); e = int(e) if e else len(data) - 1
                self.send_response(206); self.send_header("Content-Range", f"bytes {s}-{e}/{len(data)}"); chunk = data[s:e + 1]
            else:
                self.send_response(200); chunk = data
            self.send_header("Content-Type", "video/mp4"); self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(len(chunk))); self.end_headers(); self.wfile.write(chunk); return
        self.send_error(404)
    def do_POST(self):
        if self.path != "/api/verdict": return self.send_error(404)
        r = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        ok = {"correct", "hand", "action", "object", "absent", "other", "unclear"}
        if r.get("verdict") == "undo":
            with open(OUT, "a") as f: f.write(json.dumps({"id": r.get("id"), "verdict": "undo", "t": time.time()}) + "\n")
            return self._json({"ok": True})
        if r.get("verdict") not in ok or not any(x["id"] == r.get("id") for x in manifest()["items"]):
            return self._json({"error": "bad verdict"}, 400)
        clauses = [int(c) for c in r.get("clauses", []) if str(c).isdigit()][:20]
        rec = {"id": r["id"], "verdict": r["verdict"], "clauses": clauses, "note": str(r.get("note", ""))[:500], "t": time.time()}
        with open(OUT, "a") as f: f.write(json.dumps(rec) + "\n")
        self._json({"ok": True})

print(f"judging page: http://{a.bind}:{a.port}/  ({len(manifest()['items'])} clips)", flush=True)
ThreadingHTTPServer((a.bind, a.port), H).serve_forever()
