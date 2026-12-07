"""Reel 12: «Ас үйге қанша розетка керек?» — illustrated kitchen, numbered sockets, counter, word captions, AI voice."""
import json
from pathlib import Path

HERE = Path(__file__).parent
T = json.load(open(HERE / "timing.json"))
L = T["lines"]
END_CARD = 3.0
VOICE_END = T["voice_end"]
TOTAL = round(VOICE_END + END_CARD - 0.4, 2)

WOOD, WHITE, LINE, DARK, ORANGE, BG = "#d6ae82", "#f6f1ea", "#7a6553", "#2e2a27", "#e8742c", "#f5ece2"

# ---------------------------------------------------------------- world (kitchen front elevation, 1600 x 900)
def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{LINE}" stroke-width="3" {extra}/>'


svg = [f'<svg viewBox="0 0 1600 900" width="1600" height="900">',
       rect(-40, 880, 1680, 40, "#e8ddd0", 'stroke="none"'),
       rect(500, 360, 1100, 160, "#efe7dc"),                                   # backsplash
       # fridge column
       rect(0, 40, 260, 120, WOOD), rect(0, 160, 260, 720, "#e9e9e9"), rect(220, 300, 10, 120, DARK, 'rx="4"'),
       # oven column
       rect(260, 40, 240, 180, WOOD), rect(260, 220, 240, 160, DARK), rect(285, 245, 190, 110, "#4a4642"),
       rect(260, 380, 240, 200, DARK), rect(285, 410, 190, 130, "#4a4642"), rect(260, 580, 240, 300, WOOD)]
# upper cabinets (gap for hood 600-760)
for x in (500, 760, 1020, 1280):
    w = 100 if x == 500 else 260
    if x == 760:
        svg.append(rect(760, 60, 260, 300, WOOD))
    elif x == 500:
        svg.append(rect(500, 60, 100, 300, WOOD))
    else:
        svg.append(rect(x, 60, 260 if x < 1280 else 320, 300, WOOD))
svg += [rect(600, 60, 160, 180, WOOD), rect(610, 240, 140, 120, "#bdbdbd"),       # hood
        rect(500, 356, 1100, 8, "#fff8c6", 'stroke="none" opacity=".9"'),       # LED strip
        rect(500, 520, 1100, 24, "#cfc2b2"),                                     # countertop
        rect(560, 506, 240, 14, DARK),                                           # cooktop
        rect(1050, 510, 200, 12, "#a9a9a9"),                                     # sink
        f'<path d="M1150 510 v-70 h40" stroke="{DARK}" stroke-width="8" fill="none"/>']
for x in (500, 820, 1010, 1250, 1430):
    w = {500: 320, 820: 190, 1010: 240, 1250: 180, 1430: 170}[x]
    svg.append(rect(x, 544, w, 336, WOOD if x != 820 else "#e2d8cb"))
# small appliances on the counter
svg += [rect(1300, 430, 60, 90, "#c7c7c7", 'rx="10"'), rect(1370, 410, 80, 110, DARK, 'rx="8"'),   # kettle, coffee
        rect(1460, 470, 60, 50, "#b8b8b8", 'rx="8"'), rect(1530, 420, 46, 100, "#9a9a9a", 'rx="8"'),  # toaster, blender
        rect(930, 505, 60, 12, DARK, 'rx="3"'),                                                       # phone
        rect(880, 20, 60, 36, "#6c6c6c", 'rx="4"'),                                                   # LED power block
        rect(1100, 700, 120, 140, "#dfe6ea", 'rx="10"')]                                              # water heater under sink
svg.append("</svg>")
WORLD = "".join(svg)

# sockets: (id, number label, x, y, scene index)
SOCKETS = [
    ("s1", "1", 130, 100, 1), ("s2", "2", 380, 650, 2), ("s3", "3", 680, 700, 3), ("s4", "4", 1090, 610, 4),
    ("s5", "5", 680, 120, 5), ("s6", "6", 380, 140, 6), ("s7", "7", 1320, 470, 7), ("s8", "8", 1410, 470, 7),
    ("s9", "9", 1490, 480, 8), ("s10", "10", 1555, 480, 8), ("s11", "11", 960, 60, 9),
    ("s12", "12", 1140, 640, 10), ("s13", "13", 1200, 640, 10), ("s14", "14", 960, 470, 11),
]
# per scene: (title, small, counter text, camera cx, cy, zoom)
SC = [
    ("Ас үйге қанша<br>розетка керек?", "санап көрейік", "?", 800, 460, 0.62),
    ("Тоңазытқыш", "+1 розетка", "1", 170, 330, 1.25),
    ("Духовка", "+1 розетка", "2", 380, 470, 1.25),
    ("Плита", "+1 кабель", "3", 690, 600, 1.3),
    ("Ыдыс жуғыш", "+1 розетка", "4", 980, 650, 1.25),
    ("Сорғыш", "+1 розетка", "5", 690, 220, 1.3),
    ("Микротолқынды пеш", "+1 розетка", "6", 380, 260, 1.2),
    ("Шәйнек пен кофемашина", "+2 розетка", "8", 1390, 470, 1.4),
    ("Тостер мен блендер", "+2 розетка", "10", 1500, 470, 1.4),
    ("Подсветка", "+1 розетка", "11", 960, 200, 1.1),
    ("Мойканың астында", "тағы 1–2", "12–13", 1160, 660, 1.3),
    ("Зарядка", "+1 розетка", "13–14", 960, 470, 1.3),
    ("Шамамен 14", "ас үйдегі нүкте", "≈ 14", 800, 460, 0.62),
    ("Техника жоспары", "моделі мен қуаты", "", 800, 460, 0.62),
    ("Қуатты құрылғылар", "бөлек желілерге", "", 800, 460, 0.62),
    ("Бұл тек розетка", "ал шешімдер ондаған", "", 800, 460, 0.62),
    ("Жазылыңыз", "ас үйді қадам-қадам талдаймыз", "", 800, 460, 0.62),
]
VX, VY = 540, 390  # centre of the #view box (kitchen area)


def cam(cx, cy, z):
    return VX - cx * z, VY - cy * z, z


body, js = [], []
# sockets inside world
socks = "".join(f'<div id="{i}" class="sock" style="left:{x - 28}px;top:{y - 28}px">{n}</div>' for i, n, x, y, s in SOCKETS)
# power lines for scene 14 (from panel to oven, cooktop, dishwasher)
lines = ('<svg id="pw" class="pw" viewBox="0 0 1600 900" width="1600" height="900">'
         '<rect x="1480" y="100" width="70" height="90" rx="6" fill="#444" />'
         + "".join(f'<path id="pw{k}" d="{d}" stroke="{ORANGE}" stroke-width="8" fill="none" stroke-dasharray="2600" stroke-dashoffset="2600"/>'
                   for k, d in enumerate(["M1515 190 V880 H380 V650", "M1515 190 V880 H680 V700", "M1515 190 V880 H1090 V610"]))
         + "</svg>")

# scene timing from voice lines
starts = [l["start"] for l in L]
ends = [starts[i + 1] - 0.15 for i in range(len(L) - 1)] + [VOICE_END]
first = True
for i, (title, small, cnt, cx, cy, z) in enumerate(SC):
    s, e = (0 if i == 0 else starts[i] - 0.1), ends[i]
    body.append(f'<div id="t{i}" class="clip head" data-start="{s:.2f}" data-duration="{e - s:.2f}" data-track-index="1" style="z-index:30">'
                f'<div id="t{i}-in"><div class="tag">— {i:02d}</div><div class="ttl">{title}</div><div class="sml">{small}</div></div></div>')
    js.append(f'tl.fromTo("#t{i}-in",{{y:-20,opacity:0}},{{y:0,opacity:1,duration:.3,ease:"power3.out"}},{s:.2f});')
    if cnt:
        body.append(f'<div id="n{i}" class="clip cnt" data-start="{s:.2f}" data-duration="{e - s:.2f}" data-track-index="2" style="z-index:31">'
                    f'<div id="n{i}-in" class="cnt-in">розетка <b>{cnt}</b></div></div>')
        js.append(f'tl.fromTo("#n{i}-in",{{scale:.7}},{{scale:1,duration:.35,ease:"back.out(2.5)"}},{s:.2f});')
    x, y, zz = cam(cx, cy, z)
    js.append(f'tl.to("#world",{{x:{x:.1f},y:{y:.1f},scale:{zz},duration:{0.01 if first else 0.7},ease:"power2.inOut"}},{s:.2f});')
    first = False
    for sid, n, sx, sy, sc in SOCKETS:
        if sc == i:
            js.append(f'tl.fromTo("#{sid}",{{scale:0}},{{scale:1,duration:.4,ease:"back.out(3)"}},{s + 0.45:.2f});')

# captions: word by word highlight (even split)
for i, l in enumerate(L):
    words = l["text"].split()
    a, b = l["start"], l["end"]
    spans = " ".join(f'<span id="w{i}_{k}" class="w">{w}</span>' for k, w in enumerate(words))
    body.append(f'<div id="c{i}" class="clip cap" data-start="{a:.2f}" data-duration="{b - a + 0.2:.2f}" data-track-index="3" style="z-index:32">'
                f'<div class="cap-in">{spans}</div></div>')
    step = (b - a) / max(len(words), 1)
    for k in range(len(words)):
        js.append(f'tl.fromTo("#w{i}_{k}",{{color:"#3b2a1e",backgroundColor:"rgba(232,116,44,0)"}},'
                  f'{{color:"#ffffff",backgroundColor:"rgba(232,116,44,1)",duration:.05}},{a + k * step:.2f});')
        js.append(f'tl.to("#w{i}_{k}",{{color:"#3b2a1e",backgroundColor:"rgba(232,116,44,0)",duration:.05}},{a + (k + 1) * step:.2f});')

# scene 13: plan table overlay
s13, e13 = starts[13] - 0.1, ends[13]
rows = ["Тоңазытқыш", "Духовка", "Плита", "Ыдыс жуғыш", "Сорғыш", "Микротолқынды пеш"]
body.append(f'<div id="plan" class="clip plan" data-start="{s13:.2f}" data-duration="{e13 - s13:.2f}" data-track-index="4" style="z-index:33">'
            '<div id="plan-in" class="plan-in"><div class="ph"><span>техника жоспары</span><span>моделі</span><span>қуаты</span></div>'
            + "".join(f'<div class="pr"><span>{r}</span><span id="pm{k}" class="ck">✓</span><span id="pq{k}" class="ck">✓</span></div>' for k, r in enumerate(rows))
            + "</div></div>")
js.append(f'tl.fromTo("#plan-in",{{y:60,opacity:0}},{{y:0,opacity:1,duration:.4,ease:"power3.out"}},{s13:.2f});')
for k in range(len(rows)):
    js.append(f'tl.fromTo("#pm{k}",{{opacity:0,scale:.3}},{{opacity:1,scale:1,duration:.2}},{s13 + 1.0 + k * 0.25:.2f});')
    js.append(f'tl.fromTo("#pq{k}",{{opacity:0,scale:.3}},{{opacity:1,scale:1,duration:.2}},{s13 + 1.15 + k * 0.25:.2f});')
# scene 14: power lines
s14 = starts[14] - 0.1
for k in range(3):
    js.append(f'tl.fromTo("#pw{k}",{{strokeDashoffset:2600}},{{strokeDashoffset:0,duration:1.2,ease:"power2.inOut"}},{s14 + 0.4 + k * 0.4:.2f});')
js.append(f'tl.fromTo("#pw",{{opacity:0}},{{opacity:1,duration:.3}},{s14:.2f});')
js.append(f'tl.to("#pw",{{opacity:0,duration:.3}},{ends[14] - 0.2:.2f});')
# scene 15: kitchen shrinks to a tile
s15 = starts[15] - 0.1
js.append(f'tl.to("#world",{{x:{540 - 800 * 0.25:.1f},y:{390 - 450 * 0.25:.1f},scale:.25,duration:.8,ease:"power2.inOut"}},{s15:.2f});')

E0 = VOICE_END - 0.4
page = f"""<!doctype html>
<html lang="kk"><head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920">
<script src="assets/gsap.min.js"></script>
<style>
@font-face {{ font-family:"InterK"; font-weight:600; src:url("assets/fonts/Inter-SemiBold.otf"); }}
@font-face {{ font-family:"InterK"; font-weight:800; src:url("assets/fonts/Inter-ExtraBold.otf"); }}
@font-face {{ font-family:"InterK"; font-weight:900; src:url("assets/fonts/Inter-Black.otf"); }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:{BG}; }}
#root {{ position:relative; width:100%; height:100%; font-family:"InterK",sans-serif; color:#3b2a1e; overflow:hidden; background:{BG}; }}
#view {{ position:absolute; left:0; top:540px; width:1080px; height:780px; overflow:hidden; }}
#world {{ position:absolute; left:0; top:0; width:1600px; height:900px; transform-origin:0 0; }}
.sock {{ position:absolute; width:56px; height:56px; border-radius:50%; background:{ORANGE}; color:#fff; font-weight:900; font-size:28px;
  display:flex; align-items:center; justify-content:center; border:4px solid #fff; box-shadow:0 4px 10px rgba(0,0,0,.25); }}
.pw {{ position:absolute; left:0; top:0; }}
.head {{ position:absolute; left:60px; right:60px; top:190px; }}
.tag {{ font-weight:800; font-size:26px; color:{ORANGE}; letter-spacing:2px; }}
.ttl {{ font-weight:900; font-size:76px; line-height:1.05; text-transform:uppercase; }}
.sml {{ font-weight:800; font-size:40px; color:{ORANGE}; margin-top:6px; }}
.cnt {{ position:absolute; left:0; right:0; top:470px; display:flex; justify-content:center; }}
.cnt-in {{ background:#2b2622; color:#fff; font-weight:800; font-size:36px; padding:10px 26px; border-radius:16px; }}
.cnt-in b {{ display:inline-block; margin-left:10px; background:{ORANGE}; padding:2px 16px; border-radius:10px; }}
.cap {{ position:absolute; left:60px; right:60px; top:1330px; height:240px; display:flex; align-items:flex-start; justify-content:center; }}
.cap-in {{ text-align:center; font-weight:900; font-size:52px; line-height:1.4; }}
.w {{ padding:2px 8px; border-radius:10px; }}
.plan {{ position:absolute; left:90px; right:90px; top:600px; }}
.plan-in {{ background:#fff; border-radius:24px; padding:30px 36px; box-shadow:0 20px 50px rgba(0,0,0,.15); }}
.ph, .pr {{ display:grid; grid-template-columns:1fr 150px 150px; align-items:center; }}
.ph {{ font-weight:800; font-size:30px; color:#9a8878; padding-bottom:12px; border-bottom:2px solid #eee; }}
.pr {{ font-weight:800; font-size:38px; padding:12px 0; border-bottom:2px solid #f3f3f3; }}
.ck {{ justify-self:center; width:44px; height:44px; border-radius:50%; background:{ORANGE}; color:#fff; font-size:28px; display:flex; align-items:center; justify-content:center; }}
#end {{ position:absolute; inset:0; }}
#e-bg {{ position:absolute; inset:0; background:{BG}; }}
#e-name {{ position:absolute; left:0; right:0; top:700px; text-align:center; font-weight:900; font-size:124px; letter-spacing:6px; color:#3b2a1e; }}
#e-name span {{ color:{ORANGE}; }}
#e-sub {{ position:absolute; left:0; right:0; top:870px; text-align:center; font-weight:800; font-size:48px; }}
#e-cta {{ position:absolute; left:220px; top:990px; width:640px; height:110px; border-radius:55px; background:{ORANGE}; color:#fff;
  font-weight:900; font-size:52px; display:flex; align-items:center; justify-content:center; }}
</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
<div id="view"><div id="world">{WORLD}{socks}{lines}</div></div>
{chr(10).join(body)}
<audio id="voice" class="clip" src="assets/voice.m4a" data-start="0" data-duration="{VOICE_END}" data-track-index="6" data-volume="1"></audio>
<div id="end" class="clip" data-start="{E0:.2f}" data-duration="{TOTAL - E0:.2f}" data-track-index="7" style="z-index:40">
  <div id="e-bg"></div>
  <div id="e-name">ERXAN <span>MEBEL</span></div>
  <div id="e-sub">Ас үйді қадам-қадам талдаймыз</div>
  <div id="e-cta">Жазылыңыз</div>
</div>
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused:true }});
{chr(10).join(js)}
tl.fromTo("#e-bg",{{opacity:0}},{{opacity:1,duration:.3}},{E0:.2f});
tl.fromTo("#e-name",{{scale:1.4,opacity:0}},{{scale:1,opacity:1,duration:.45,ease:"power4.out"}},{E0 + .15:.2f});
tl.fromTo("#e-sub",{{y:30,opacity:0}},{{y:0,opacity:1,duration:.4,ease:"power3.out"}},{E0 + .45:.2f});
tl.fromTo("#e-cta",{{scale:.6,opacity:0}},{{scale:1,opacity:1,duration:.45,ease:"back.out(2)"}},{E0 + .7:.2f});
tl.to("#e-cta",{{scale:1.07,duration:.3,yoyo:true,repeat:3,ease:"sine.inOut"}},{E0 + 1.2:.2f});
window.__timelines["main"] = tl;
</script>
</body></html>
"""
(HERE / "index.html").write_text(page, encoding="utf-8")
print("ok total", TOTAL)
