#!/usr/bin/env python3
"""Bundle src/ (deck.json, deck.css, slides/*.html) into a standalone docs/index.html."""
import html, json, re, shutil
from pathlib import Path

ROOT = Path(__file__).parent
SRC, OUT = ROOT / "src", ROOT / "docs"

deck = json.loads((SRC / "deck.json").read_text())
css = (SRC / "deck.css").read_text()
fonts = "\n".join(f'<link rel="stylesheet" href="{f["href"]}">' for f in deck["faces"].values() if "href" in f)


def embed_to_iframe(m):
    # <x-embed style="..."> holds a full HTML document; run it in a sandboxed iframe.
    return (f'<iframe class="embed" style="{m.group(1)};border:0" sandbox="allow-scripts" '
            f'srcdoc="{html.escape(m.group(2), quote=True)}"></iframe>')


slides = []
for sid in deck["order"]:
    s = (SRC / "slides" / f"{sid}.html").read_text()
    s = re.sub(r'<x-embed[^>]*style="([^"]*)"[^>]*>(.*?)</x-embed>', embed_to_iframe, s, flags=re.S)
    slides.append(s)

page = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(deck["title"])}</title>
{fonts}
<style>
{css}
/* viewer */
html, body {{ margin: 0; height: 100%; background: #0B1024; overflow: hidden; }}
#stage {{ position: absolute; left: 50%; top: 50%; width: 1920px; height: 1080px; transform-origin: 0 0; }}
#stage > section {{ position: absolute; inset: 0; width: 1920px; height: 1080px; overflow: hidden; display: none; }}
#stage > section.on {{ display: flex; }}
section aside {{ display: none; }}
#nav {{ position: fixed; right: 16px; bottom: 12px; font: 13px/1 'DM Mono', monospace; color: #8FB3FF; opacity: .7; user-select: none; }}
#notes {{ position: fixed; left: 0; right: 0; bottom: 0; max-height: 30vh; overflow: auto; background: rgba(11,16,36,.94); color: #F1F4FF;
  font: 15px/1.5 'Inter', sans-serif; padding: 16px 24px; display: none; }}
body.notes #notes {{ display: block; }}
</style>
</head>
<body>
<div id="stage">
{chr(10).join(slides)}
</div>
<div id="nav"></div>
<div id="notes"></div>
<script>
const S = [...document.querySelectorAll('#stage > section')], stage = document.getElementById('stage');
let i = Math.max(0, S.findIndex(s => '#' + s.id === location.hash));
function fit() {{
  const k = Math.min(innerWidth / 1920, innerHeight / 1080);
  stage.style.transform = `scale(${{k}}) translate(-50%, -50%)`;
}}
function show(n) {{
  i = Math.min(S.length - 1, Math.max(0, n));
  S.forEach((s, j) => s.classList.toggle('on', j === i));
  history.replaceState(null, '', '#' + S[i].id);
  document.getElementById('nav').textContent = `${{i + 1}} / ${{S.length}}  ·  ← →  ·  N notlar`;
  const a = S[i].querySelector('aside');
  document.getElementById('notes').textContent = a ? a.textContent : '';
}}
addEventListener('keydown', e => {{
  if (['ArrowRight', 'ArrowDown', 'PageDown', ' '].includes(e.key)) show(i + 1);
  else if (['ArrowLeft', 'ArrowUp', 'PageUp'].includes(e.key)) show(i - 1);
  else if (e.key === 'Home') show(0);
  else if (e.key === 'End') show(S.length - 1);
  else if (e.key.toLowerCase() === 'n') document.body.classList.toggle('notes');
  else if (e.key.toLowerCase() === 'f') document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen();
}});
addEventListener('click', e => {{ if (!e.target.closest('#notes')) show(i + (e.clientX > innerWidth / 3 ? 1 : -1)); }});
let x0 = null;
addEventListener('touchstart', e => x0 = e.touches[0].clientX, {{ passive: true }});
addEventListener('touchend', e => {{ if (x0 === null) return; const dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 40) show(i + (dx < 0 ? 1 : -1)); x0 = null; }});
addEventListener('resize', fit);
fit(); show(i);
</script>
</body>
</html>
"""

if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir()
(OUT / "index.html").write_text(page)
shutil.copytree(SRC / "assets", OUT / "assets")
(OUT / ".nojekyll").write_text("")
print(f"built docs/index.html ({len(slides)} slides)")
