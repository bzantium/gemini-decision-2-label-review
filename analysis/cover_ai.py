"""Photoreal plates for cover B (full-bleed tilted film, owner pick 2026-12-14). One generateContent
call per variant with the local GEMINI_API_KEY (from the environment, never printed). Prices are
ASSUMED from the 2026-12-05 Gemini image pricing (input USD 1.50 per 1M, text/thinking USD 7.50 per
1M, image USD 30 per 1M tokens); the real ones for this model weren't checked. Budget USD 1.50.
The red grease-pencil loops carry the meaning and are drawn in code afterwards (cover_ai_composite.py).

    python analysis/cover_ai.py VARIANT [VARIANT ...]     # variants: slides, negatives, warm
"""
import base64, json, os, pathlib, sys, time, urllib.request

MODEL = "gemini-nano-banana-3"
P_IN, P_TXT, P_IMG = 1.50e-6, 7.50e-6, 30e-6
WORST, BUDGET = 0.25, 1.50
OUT = pathlib.Path("docs/figures/cover_ai")
LEDGER = OUT / "ledger.jsonl"

COMMON = ("Photograph, top-down macro view of a backlit light table completely covered by strips of 35mm "
          "color slide film, laid parallel to each other and tilted about ten degrees, filling the entire 16:9 "
          "frame edge to edge and running off every edge; no table edge, no background visible, only thin gaps of "
          "warm white light between the strips. Each strip has black sprocket holes along both edges and a row of "
          "transparent color frames. Every frame is a first-person point-of-view photo of someone's two hands "
          "working at a table seen from their own eyes: folding a shirt, holding a mug, opening a box, using "
          "a screwdriver, pouring water, cutting vegetables; each frame a different everyday task. A single "
          "jeweler's loupe with a black rim rests on one frame right of center, magnifying it. "
          "No text, no numbers, no letters, no logos, no edge markings on the film, no pen marks. ")
SURF = {
    "slides": "Bright even backlight, crisp detail, slightly cool neutral colors, sharp focus across the frame.",
    "negatives": "Shallow depth of field: the frames near the loupe sharp, the strips toward the edges gently "
                 "blurred; warm backlight, rich saturated colors in the frames.",
    "warm": "Late-evening mood: the light table glows warm, the room around is dark so the film glows, "
            "soft vignetting toward the corners, slight film grain.",
}


def spent():
    if not LEDGER.exists():
        return 0.0
    return sum(json.loads(l)["usd"] for l in LEDGER.read_text().splitlines() if l.strip())


def cost(u):
    img = sum(x.get("tokenCount", 0) for x in u.get("candidatesTokensDetails", []) if x.get("modality") == "IMAGE")
    txt = max(0, u.get("candidatesTokenCount", 0) - img) + u.get("thoughtsTokenCount", 0)
    return round(u.get("promptTokenCount", 0) * P_IN + img * P_IMG + txt * P_TXT, 5), \
        {"prompt": u.get("promptTokenCount", 0), "image": img, "text_thinking": txt}


def call(variant):
    if spent() + WORST > BUDGET:
        sys.exit(f"budget: spent {spent():.3f}, one more call could pass {BUDGET}")
    prompt = COMMON + SURF[variant]
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "16:9", "imageSize": "2K"}}}
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
                                 data=json.dumps(body).encode(), method="POST",
                                 headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"], "Content-Type": "application/json"})
    t0 = time.time(); err = None; img = None; u = {}
    try:
        d = json.loads(urllib.request.urlopen(req, timeout=240).read())
        u = d.get("usageMetadata", {})
        for p in (d.get("candidates") or [{}])[0].get("content", {}).get("parts", []):
            if "inlineData" in p:
                img = base64.b64decode(p["inlineData"]["data"])
    except Exception as e:
        err = type(e).__name__ + (f" {e.code}" if hasattr(e, "code") else "")
    usd, tok = cost(u) if u else (WORST, {})
    n = len(LEDGER.read_text().splitlines()) + 1 if LEDGER.exists() else 1
    path = OUT / f"plate-{variant}-{n}.png" if img else None
    if img:
        path.write_bytes(img)
    rec = {"n": n, "variant": variant, "model": MODEL, "size": "2K 16:9", "usd": usd, "tokens": tok,
           "seconds": round(time.time() - t0, 1), "file": str(path) if path else None, "error": err,
           "date": time.strftime("%Y-%m-%d %H:%M")}
    with LEDGER.open("a") as f:
        f.write(json.dumps(rec) + "\n")
    print(json.dumps(rec), f"total {spent():.4f}")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for v in sys.argv[1:]:
        call(v)
