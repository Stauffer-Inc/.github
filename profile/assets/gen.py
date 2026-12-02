"""Regenerate the profile SVGs: python3 profile/assets/gen.py profile/assets/wordmark.svg profile/assets"""
import re, sys, html
from pathlib import Path

logo, out = Path(sys.argv[1]).read_text(), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
# Wordmark = the masked "S" path + the "TAUFFER™" path (mask is just its bounding box, drop it).
S, REST = re.findall(r'<path fill-rule="evenodd" clip-rule="evenodd" d="([^"]+)"', logo)

BLUE, NAVY, LIME, LIGHT = "#3d69ff", "#08152c", "#d8ff62", "#eff3f6"
REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important;stroke-dashoffset:0!important;opacity:1!important;fill-opacity:1!important;transform:none!important}}"

def hero(bg, ink, dot, sub, accent):
    W, H, k = 1200, 340, 7.5          # wordmark is 97x20 → 727x150
    x0 = (W - 97 * k) / 2
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Stauffer — Creatively Engineering What's Next">
<style>
.wm path{{fill:{ink};fill-opacity:0;stroke:{BLUE};stroke-width:.18;stroke-dasharray:1;stroke-dashoffset:1;
  animation:draw 1.8s cubic-bezier(.65,0,.35,1) forwards, fill .9s ease 1.5s forwards}}
.wm path+path{{animation-delay:.15s,1.6s}}
.bar{{transform-box:fill-box;transform-origin:left;transform:scaleX(0);animation:grow .7s cubic-bezier(.22,1,.36,1) 2.1s forwards}}
.tag{{opacity:0;animation:up .8s ease 2.5s forwards}}
.glow{{animation:pulse 6s ease-in-out infinite alternate}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}
@keyframes fill{{to{{fill-opacity:1;stroke-width:0}}}}
@keyframes grow{{to{{transform:scaleX(1)}}}}
@keyframes up{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
@keyframes pulse{{from{{opacity:.35}}to{{opacity:.7}}}}
{REDUCED}
</style>
<defs>
<pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="{dot}"/></pattern>
<radialGradient id="g" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{BLUE}" stop-opacity=".45"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></radialGradient>
<linearGradient id="fade" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{bg}" stop-opacity="0"/><stop offset="1" stop-color="{bg}"/></linearGradient>
</defs>
<rect width="{W}" height="{H}" rx="16" fill="{bg}"/>
<rect width="{W}" height="{H}" rx="16" fill="url(#dots)"/>
<ellipse class="glow" cx="{W/2}" cy="140" rx="460" ry="170" fill="url(#g)"/>
<rect y="{H-120}" width="{W}" height="120" rx="16" fill="url(#fade)"/>
<g class="wm" transform="translate({x0} 40) scale({k})">
<path pathLength="1" d="{S}"/>
<path pathLength="1" d="{REST}"/>
</g>
<rect class="bar" x="{x0}" y="210" width="{97*k}" height="6" rx="3" fill="{accent}"/>
<text class="tag" x="{W/2}" y="275" text-anchor="middle" fill="{sub}" font-family="'Space Grotesk',ui-sans-serif,system-ui,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif" font-size="22" font-weight="500" letter-spacing="7">CREATIVELY ENGINEERING WHAT&#8217;S NEXT</text>
</svg>
'''

(out / "hero-dark.svg").write_text(hero(NAVY, LIGHT, "#1b2a4a", "#9fb0cc", LIME))
# Lime on light gray has no contrast; use brand blue for the bar in light mode.
(out / "hero-light.svg").write_text(hero(LIGHT, NAVY, "#d0d4d6", "#4a5873", BLUE))

# ---- terminal -------------------------------------------------------------
# (kind, text): "cmd" lines type out char by char, "out" lines appear whole, "" = blank.
SCRIPT = [
    ("cmd", "stauffer --whoami"),
    ("out", "Digital agency · strategy, design & engineering at one table"),
    ("", ""),
    ("cmd", "stauffer services --list"),
    ("out", "✦ Strategy      the clearest path from big ideas to real results"),
    ("out", "✦ Design        thoughtful, on-brand, built for everyone"),
    ("out", "✦ Engineering   fast, secure, accessible, made to last"),
    ("out", "✦ Partnership   we stick around to evolve what we build"),
    ("", ""),
    ("cmd", "stauffer contact"),
    ("out", "→ https://www.stauffer.com"),
]
FS, CW, LH, PAD, TOP = 15, 9.0, 26, 28, 64   # ponytail: CW assumes ~0.6em monospace advance; tweak if a font renders wider
TYPE, PAUSE = 0.055, 0.35                     # seconds per char, pause after each line
W = 860
H = TOP + LH * (len(SCRIPT) + 1) + PAD
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

t, body, defs = 0.6, [], []
for i, (kind, text) in enumerate(SCRIPT + [("cursor", "")]):
    y = TOP + LH * i
    if kind == "":
        continue
    esc = html.escape(text)
    if kind == "cmd":
        n = len(text)
        dur = n * TYPE
        # discrete width steps = one char at a time
        vals = ";".join(str(round(CW * (c + 2), 1)) for c in range(n + 1))  # "$ " prompt + c chars
        defs.append(f'<clipPath id="c{i}"><rect x="{PAD}" y="{y-18}" height="{LH}" width="0">'
                    f'<animate attributeName="width" values="{vals}" dur="{dur:.2f}s" begin="{t:.2f}s" calcMode="discrete" fill="freeze"/></rect></clipPath>')
        body.append(f'<g opacity="0"><set attributeName="opacity" to="1" begin="{t:.2f}s" fill="freeze"/>'
                    f'<g clip-path="url(#c{i})"><text x="{PAD}" y="{y}"><tspan fill="{LIME}">$</tspan> <tspan fill="#ffffff">{esc}</tspan></text></g></g>')
        t += dur + PAUSE
    elif kind == "out":
        # colour the leading glyph + label blue, the rest muted
        m = re.match(r"(✦ \S+|→)(.*)", text)
        inner = (f'<tspan fill="{BLUE}">{html.escape(m[1])}</tspan><tspan fill="#c6d0e1">{html.escape(m[2])}</tspan>'
                 if m else f'<tspan fill="#c6d0e1">{esc}</tspan>')
        body.append(f'<text x="{PAD+20}" y="{y}" opacity="0" xml:space="preserve">{inner}'
                    f'<set attributeName="opacity" to="1" begin="{t:.2f}s" fill="freeze"/></text>')
        t += 0.12
    else:
        body.append(f'<g opacity="0"><set attributeName="opacity" to="1" begin="{t:.2f}s" fill="freeze"/>'
                    f'<text x="{PAD}" y="{y}" fill="{LIME}">$</text>'
                    f'<rect x="{PAD+20}" y="{y-14}" width="9" height="18" fill="{LIME}">'
                    f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1.1s" repeatCount="indefinite"/></rect></g>')
        t += PAUSE

term = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Terminal: stauffer services — Strategy, Design, Engineering, Partnership">
<defs>{"".join(defs)}
<linearGradient id="bar" x1="0" x2="1"><stop offset="0" stop-color="{BLUE}"/><stop offset="1" stop-color="{LIME}"/></linearGradient>
</defs>
<rect width="{W}" height="{H}" rx="14" fill="{NAVY}"/>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="13.5" fill="none" stroke="#1f3156"/>
<rect width="{W}" height="3" rx="1.5" fill="url(#bar)"/>
<circle cx="26" cy="24" r="6" fill="#ff5f57"/><circle cx="46" cy="24" r="6" fill="#febc2e"/><circle cx="66" cy="24" r="6" fill="#28c840"/>
<text x="{W/2}" y="29" text-anchor="middle" fill="#6b7a96" font-family="{MONO}" font-size="13">stauffer — zsh</text>
<g font-family="{MONO}" font-size="{FS}" xml:space="preserve">
{chr(10).join(body)}
</g>
</svg>
'''
(out / "terminal.svg").write_text(term)
print("ok", t)
