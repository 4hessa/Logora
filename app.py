import json
import os
from difflib import SequenceMatcher
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse


def load_db():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "errors_db.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


DB = load_db()


def similarity(a, b):
    a, b = a.lower(), b.lower()
    score = SequenceMatcher(None, a, b).ratio()
    words_a, words_b = set(a.split()), set(b.split())
    bonus = len(words_a & words_b) * 0.05
    return min(score + bonus, 1.0)


def search(query, top_k=3):
    results = sorted(DB, key=lambda r: similarity(query, r["error"]), reverse=True)
    return results[:top_k]


HTML = r"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Logora</title>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600&family=Tajawal:wght@300;400;500&display=swap" rel="stylesheet">
<style>
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

  :root {
    --pink-bg:     #fde8e4;
    --pink-mid:    #f9d5cf;
    --pink-deep:   #f2b8b0;
    --blue-baby:   #a8d8ea;
    --blue-light:  #c9eaf5;
    --brown-warm:  #6b3f2a;
    --brown-mid:   #8b5a42;
    --brown-light: #c49a85;
    --gray-mid:    #8a8078;
    --gray-light:  #b5ada8;
    --white-soft:  #fff8f6;
    --card-bg:     #fff3f0;
    --card-border: #f0cdc7;
  }

  @media (prefers-reduced-motion: reduce) {
    * { animation-duration: 0.01ms !important; animation-iteration-count: 1 !important; }
  }

  body {
    font-family: 'Tajawal', Arial, sans-serif;
    background: var(--pink-bg);
    color: var(--brown-warm);
    min-height: 100vh;
    overflow-x: hidden;
  }

  /* ── BUBBLES ── */
  .bubbles-bg {
    position: fixed; inset: 0; pointer-events: none; z-index: 0; overflow: hidden;
  }
  .bubble {
    position: absolute; border-radius: 50%;
    background: radial-gradient(circle at 35% 35%, var(--blue-light), var(--blue-baby));
    opacity: 0.18;
    animation: floatBubble linear infinite;
  }
  .bubble:nth-child(1)  { width:70px;  height:70px;  left:8%;   animation-duration:18s; animation-delay:0s;   }
  .bubble:nth-child(2)  { width:45px;  height:45px;  left:20%;  animation-duration:22s; animation-delay:-4s;  }
  .bubble:nth-child(3)  { width:90px;  height:90px;  left:35%;  animation-duration:26s; animation-delay:-8s;  }
  .bubble:nth-child(4)  { width:55px;  height:55px;  left:55%;  animation-duration:20s; animation-delay:-2s;  }
  .bubble:nth-child(5)  { width:80px;  height:80px;  left:72%;  animation-duration:24s; animation-delay:-6s;  }
  .bubble:nth-child(6)  { width:40px;  height:40px;  left:88%;  animation-duration:16s; animation-delay:-10s; }
  .bubble:nth-child(7)  { width:60px;  height:60px;  left:48%;  animation-duration:28s; animation-delay:-14s; }
  .bubble:nth-child(8)  { width:35px;  height:35px;  left:62%;  animation-duration:19s; animation-delay:-3s;  }

  @keyframes floatBubble {
    0%   { transform: translateY(110vh) scale(0.8); opacity: 0; }
    10%  { opacity: 0.18; }
    90%  { opacity: 0.18; }
    100% { transform: translateY(-15vh) scale(1.1); opacity: 0; }
  }

  /* ── HEADER ── */
  .header {
    position: relative; z-index: 10;
    background: linear-gradient(160deg, #fff0ec 0%, #fde0da 100%);
    padding: 28px 24px 28px;
    text-align: center;
    box-shadow: 0 2px 16px rgba(107,63,42,0.06);
  }

  .site-name {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 2.2rem; font-weight: 600;
    color: var(--brown-warm); letter-spacing: 2px; margin-bottom: 4px;
  }

  .site-tagline {
    font-size: 0.88rem; color: var(--gray-mid);
    font-weight: 300; margin-bottom: 0;
  }

  /* ── MONKEY ── */
  .monkey-stage {
    display: flex; justify-content: center; align-items: center;
    margin: 18px 0 8px; height: 110px;
  }

  .monkey-wrap {
    position: relative; width: 90px; height: 100px;
    animation: monkeyDance 1.6s ease-in-out infinite;
    transform-origin: center bottom;
  }

  @keyframes monkeyDance {
    0%   { transform: rotate(-12deg) translateY(0px); }
    25%  { transform: rotate(0deg)   translateY(-10px) scaleX(1.05); }
    50%  { transform: rotate(12deg)  translateY(0px); }
    75%  { transform: rotate(0deg)   translateY(-8px) scaleX(0.96); }
    100% { transform: rotate(-12deg) translateY(0px); }
  }

  /* tail curls around */
  .monkey-tail {
    position: absolute; bottom: -8px; left: -18px;
    animation: tailSwing 1.6s ease-in-out infinite;
    transform-origin: right center;
  }

  @keyframes tailSwing {
    0%,100% { transform: rotate(-20deg); }
    50%     { transform: rotate(20deg); }
  }

  /* ── SEARCH ── */
  .search-section {
    position: relative; z-index: 10;
    max-width: 680px; margin: 0 auto 32px;
    padding: 0 20px;
  }

  .search-form {
    display: flex; align-items: center; gap: 0;
    background: var(--white-soft);
    border: 2px solid var(--pink-deep);
    border-radius: 50px;
    padding: 5px 5px 5px 18px;
    box-shadow: 0 4px 20px rgba(107,63,42,0.08);
    transition: box-shadow 0.25s, border-color 0.25s;
  }

  .search-form:focus-within {
    border-color: var(--blue-baby);
    box-shadow: 0 4px 24px rgba(168,216,234,0.4);
  }

  .search-input {
    flex: 1; border: none; background: transparent;
    font-family: 'Consolas', monospace;
    font-size: 0.95rem; color: var(--brown-warm);
    direction: ltr; outline: none;
    padding: 8px 4px;
  }

  .search-input::placeholder { color: var(--brown-light); font-style: italic; }

  .search-btn {
    padding: 10px 28px; border: none; border-radius: 40px;
    background: linear-gradient(135deg, var(--blue-baby), #8ec8df);
    color: var(--brown-warm); font-family: 'Tajawal', sans-serif;
    font-size: 0.95rem; font-weight: 500; cursor: pointer;
    transition: transform 0.18s, box-shadow 0.18s;
    box-shadow: 0 2px 10px rgba(168,216,234,0.5);
    white-space: nowrap;
  }

  .search-btn:hover { transform: translateY(-1px); box-shadow: 0 4px 16px rgba(168,216,234,0.65); }

  /* ── RESULTS ── */
  .results-wrap {
    position: relative; z-index: 10;
    max-width: 680px; margin: 0 auto 48px;
    padding: 0 20px;
    display: flex; flex-direction: column; gap: 16px;
  }

  .results-label {
    text-align: center; font-size: 0.8rem;
    color: var(--gray-light); margin-bottom: 4px; letter-spacing: 0.5px;
  }

  .card {
    background: var(--card-bg);
    border: 1.5px solid var(--card-border);
    border-radius: 18px; overflow: hidden;
    box-shadow: 0 3px 18px rgba(107,63,42,0.07);
    transition: transform 0.2s, box-shadow 0.2s;
  }

  .card:hover { transform: translateY(-2px); box-shadow: 0 6px 28px rgba(107,63,42,0.12); }

  .card-top { height: 4px; background: linear-gradient(90deg, var(--blue-baby), var(--pink-deep)); }

  .card-head {
    display: flex; justify-content: space-between; align-items: flex-start;
    gap: 12px; padding: 14px 18px 10px;
    border-bottom: 1px solid var(--card-border);
  }

  .card-error {
    font-family: 'Consolas', monospace; font-size: 0.85rem;
    color: #b04060; direction: ltr; line-height: 1.4; flex: 1;
  }

  .badge { flex-shrink: 0; padding: 3px 12px; border-radius: 20px; font-size: 0.7rem; font-weight: 500; }
  .badge-Python { background: #ddeeff; color: #3a6fa8; }
  .badge-Linux  { background: #dff0e4; color: #3a7a52; }
  .badge-CUDA   { background: #fff0dd; color: #a06020; }
  .badge-Git    { background: #ffe8e8; color: #a04040; }
  .badge-Docker { background: #e4f0ff; color: #3060a0; }

  .card-body {
    padding: 14px 18px 16px;
    display: grid; grid-template-columns: 1fr 1fr; gap: 12px 20px;
  }

  .field label {
    display: block; font-size: 0.68rem; font-weight: 500;
    color: var(--gray-mid); text-transform: uppercase;
    letter-spacing: 0.6px; margin-bottom: 4px;
  }

  .field p { font-size: 0.88rem; color: var(--brown-warm); line-height: 1.55; }
  .field.full { grid-column: 1 / -1; }

  .field.fix p {
    font-family: 'Consolas', monospace; font-size: 0.83rem; color: #4a8a5a;
    background: #f0f9f3; border: 1px solid #c8e6d0;
    border-radius: 8px; padding: 7px 12px;
    direction: ltr; display: inline-block; width: 100%;
  }

  .state-msg {
    text-align: center; padding: 48px 20px;
    color: var(--gray-mid); font-size: 0.95rem; line-height: 1.8;
  }
  .state-msg span { font-size: 2rem; display: block; margin-bottom: 10px; }

  @media (max-width: 520px) {
    .card-body { grid-template-columns: 1fr; }
    .field.full { grid-column: 1; }
    .site-name { font-size: 1.6rem; }
  }
</style>
</head>
<body>

<div class="bubbles-bg" aria-hidden="true">
  <div class="bubble"></div><div class="bubble"></div>
  <div class="bubble"></div><div class="bubble"></div>
  <div class="bubble"></div><div class="bubble"></div>
  <div class="bubble"></div><div class="bubble"></div>
</div>

<header class="header">
  <div class="site-name">Logora</div>
  <p class="site-tagline">محرك بحث متخصص للأخطاء التقنية يوفر التشخيص السريع والحلول الفعالة</p>

  <!-- dancing monkey -->
  <div class="monkey-stage" aria-hidden="true">
    <div class="monkey-wrap">

      <!-- tail -->
      <div class="monkey-tail">
        <svg width="38" height="34" viewBox="0 0 38 34" fill="none">
          <path d="M36 4 Q28 0 20 8 Q12 16 18 24 Q22 30 30 28" stroke="#f4a8c0" stroke-width="4" stroke-linecap="round" fill="none"/>
          <circle cx="30" cy="28" r="4" fill="#f4a8c0"/>
        </svg>
      </div>

      <svg width="90" height="96" viewBox="0 0 90 96" fill="none" xmlns="http://www.w3.org/2000/svg">

        <!-- left arm up -->
        <path d="M22 42 Q10 28 14 18 Q18 30 22 42Z" fill="#a8d8ea"/>
        <circle cx="13" cy="16" r="6" fill="#a8d8ea"/>

        <!-- right arm up -->
        <path d="M68 42 Q80 28 76 18 Q72 30 68 42Z" fill="#f9c0d0"/>
        <circle cx="77" cy="16" r="6" fill="#f9c0d0"/>

        <!-- body -->
        <ellipse cx="45" cy="60" rx="24" ry="22" fill="#f9c0d0"/>

        <!-- belly -->
        <ellipse cx="45" cy="65" rx="14" ry="13" fill="#fde8f0"/>

        <!-- left leg -->
        <path d="M34 78 Q28 88 30 94" stroke="#f9c0d0" stroke-width="7" stroke-linecap="round"/>
        <ellipse cx="30" cy="94" rx="7" ry="4" fill="#a8d8ea"/>

        <!-- right leg -->
        <path d="M56 78 Q62 88 60 94" stroke="#a8d8ea" stroke-width="7" stroke-linecap="round"/>
        <ellipse cx="60" cy="94" rx="7" ry="4" fill="#f9c0d0"/>

        <!-- head -->
        <circle cx="45" cy="32" r="22" fill="#f9c0d0"/>

        <!-- ears -->
        <circle cx="20" cy="30" r="9" fill="#f9c0d0"/>
        <circle cx="20" cy="30" r="5.5" fill="#fde8f0"/>
        <circle cx="70" cy="30" r="9" fill="#a8d8ea"/>
        <circle cx="70" cy="30" r="5.5" fill="#d6f0fa"/>

        <!-- face patch -->
        <ellipse cx="45" cy="36" rx="13" ry="10" fill="#fde8f0"/>

        <!-- eyes -->
        <circle cx="38" cy="27" r="5" fill="white"/>
        <circle cx="39" cy="26" r="3" fill="#2a1a0a"/>
        <circle cx="40" cy="25" r="1" fill="white"/>

        <circle cx="52" cy="27" r="5" fill="white"/>
        <circle cx="53" cy="26" r="3" fill="#2a1a0a"/>
        <circle cx="54" cy="25" r="1" fill="white"/>

        <!-- nose -->
        <ellipse cx="45" cy="33" rx="4" ry="2.5" fill="#e8a0b8"/>
        <circle cx="43.5" cy="33" r="1" fill="#c0607a"/>
        <circle cx="46.5" cy="33" r="1" fill="#c0607a"/>

        <!-- smile -->
        <path d="M38 38 Q45 44 52 38" stroke="#c0607a" stroke-width="2" stroke-linecap="round" fill="none"/>

        <!-- rosy cheeks -->
        <ellipse cx="32" cy="35" rx="5" ry="3" fill="#f4a8c0" opacity="0.55"/>
        <ellipse cx="58" cy="35" rx="5" ry="3" fill="#f4a8c0" opacity="0.55"/>

        <!-- tiny sparkles -->
        <text x="4" y="14" font-size="10" opacity="0.7">✨</text>
        <text x="70" y="10" font-size="9" opacity="0.6">⭐</text>
      </svg>
    </div>
  </div>
</header>

<!-- search -->
<div class="search-section">
  <form class="search-form" method="GET" action="/" role="search">
    <input
      class="search-input"
      type="text"
      name="q"
      placeholder="ModuleNotFoundError: No module named 'torch'"
      value="{query}"
      autofocus
      aria-label="رسالة الخطأ"
    >
    <button class="search-btn" type="submit">بحث</button>
  </form>
</div>

{content}

</body>
</html>"""


CARD_TPL = """
<div class="card">
  <div class="card-top"></div>
  <div class="card-head">
    <span class="card-error">{error}</span>
    <span class="badge badge-{category}">{category}</span>
  </div>
  <div class="card-body">
    <div class="field">
      <label>السبب</label>
      <p>{cause}</p>
    </div>
    <div class="field">
      <label>المكوّن المسؤول</label>
      <p>{component}</p>
    </div>
    <div class="field full">
      <label>التشخيص</label>
      <p>{diagnosis}</p>
    </div>
    <div class="field fix full">
      <label>الإصلاح</label>
      <p>{fix}</p>
    </div>
  </div>
</div>
"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def do_GET(self):
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        query  = params.get("q", [""])[0].strip()

        if query:
            results   = search(query)
            top_score = similarity(query, results[0]["error"])
            if top_score < 0.1:
                content = '<div class="results-wrap"><div class="state-msg"><span>🐋</span>لم أجد تطابقاً — جربي كلمات مختلفة</div></div>'
            else:
                cards = "".join(
                    CARD_TPL.format(
                        error=r["error"], category=r["category"],
                        cause=r["cause"], component=r["component"],
                        diagnosis=r["diagnosis"], fix=r["fix"],
                    )
                    for r in results
                )
                content = f'<div class="results-wrap"><p class="results-label">أفضل {len(results)} نتائج</p>{cards}</div>'
        else:
            content = '<div class="results-wrap"></div>'

        body = HTML.replace("{query}", query).replace("{content}", content).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    server = HTTPServer(("localhost", 5000), Handler)
    print("Logora يعمل على: http://localhost:5000")
    print("اضغطي Ctrl+C للإيقاف")
    server.serve_forever()
