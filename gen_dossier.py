#!/usr/bin/env python3
"""Genera la portada 'folder de papel' con marca de agua del mapa."""
import json
import math

MW, MH, MPAD = 900, 620, 40
LON0, LON1, LAT0, LAT1 = -114, 44, -38, 60
LUG = [(40.4168, -3.7038), (37.9838, 23.7275), (41.3739, 21.2461),
       (19.1943, -100.1317), (-23.5505, -46.6333)]

xp = lambda lo: MPAD + (lo - LON0) / (LON1 - LON0) * (MW - 2 * MPAD)
yp = lambda la: MPAD + (LAT1 - la) / (LAT1 - LAT0) * (MH - 2 * MPAD)

d = json.load(open("land.json"))
sc, tr = d["transform"]["scale"], d["transform"]["translate"]
arcs = []
for arc in d["arcs"]:
    x = y = 0
    pts = []
    for dx, dy in arc:
        x += dx
        y += dy
        pts.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
    arcs.append(pts)


def anillo(ids):
    out = []
    for i in ids:
        a = arcs[i] if i >= 0 else arcs[~i][::-1]
        out.extend(a if not out else a[1:])
    return out


partes = []
for geo in d["objects"]["land"]["geometries"]:
    for poli in (geo["arcs"] if geo["type"] == "MultiPolygon" else [geo["arcs"]]):
        for ring in poli:
            pts = anillo(ring)
            if len(pts) > 2:
                partes.append("M" + " L".join("%.1f,%.1f" % (xp(lo), yp(la)) for lo, la in pts) + " Z")
TIERRA = " ".join(partes)

p = [(xp(lo), yp(la)) for la, lo in LUG]
arcos = []
for i in range(len(p) - 1):
    x1, y1 = p[i]
    x2, y2 = p[i + 1]
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy) or 1
    off = min(130, L * 0.2)
    arcos.append('<path class="marco" d="M%.1f,%.1f Q%.1f,%.1f %.1f,%.1f"/>'
                 % (x1, y1, (x1 + x2) / 2 - dy / L * off, (y1 + y2) / 2 + dx / L * off, x2, y2))

puntos = ""
for i, (x, y) in enumerate(p):
    dl = i * 0.42
    puntos += ('<circle class="mhalo" cx="%.1f" cy="%.1f" r="20" style="animation-delay:%.2fs"/>'
               '<circle class="mdot" cx="%.1f" cy="%.1f" r="10" style="animation-delay:%.2fs"/>'
               % (x, y, dl, x, y, dl))

MAPA = ('<svg viewBox="0 0 %d %d" preserveAspectRatio="xMidYMid meet">'
        '<path class="mtierra" d="%s"/>%s</svg>' % (MW, MH, TIERRA, "".join(arcos)))
PUNTOS = ('<svg viewBox="0 0 %d %d" preserveAspectRatio="xMidYMid meet">%s</svg>'
          % (MW, MH, puntos))

CSS = """#folder{position:fixed;inset:0;z-index:100;background:#c2b49a;overflow:hidden;
  display:flex;align-items:center;justify-content:center;padding:18px 14px;
  font-family:"Courier New",ui-monospace,monospace}
#folder::before{content:"";position:absolute;inset:0;pointer-events:none;
  background:radial-gradient(ellipse at 50% 42%,rgba(255,255,255,.26),transparent 68%),
             repeating-linear-gradient(93deg,rgba(110,92,64,.055) 0 2px,transparent 2px 6px)}
#folder .carpeta{position:relative;width:min(408px,93vw);max-height:97vh;
  filter:drop-shadow(0 16px 30px rgba(55,42,20,.34))}
#folder .pestana{position:absolute;top:-23px;left:12px;width:120px;height:26px;background:#e0d0ac;
  border-radius:8px 8px 0 0;border:1px solid #c4b28c;border-bottom:none;display:flex;
  align-items:center;justify-content:center;font-size:8px;letter-spacing:.2em;color:#87724c;
  text-transform:uppercase;font-family:"Helvetica Neue",Arial,sans-serif;font-weight:700}
#folder .hoja{position:relative;overflow-y:auto;background:#f7f2e5;border:1px solid #d6c6a3;
  border-radius:2px;padding:34px 28px 30px;box-shadow:inset 0 0 54px rgba(178,158,118,.20);
  background-image:repeating-linear-gradient(0deg,transparent 0 31px,rgba(148,128,92,.13) 31px 32px)}
#folder .marca,#folder .marca-puntos{position:absolute;inset:-6px;z-index:0;display:flex;
  align-items:center;justify-content:center;overflow:hidden;pointer-events:none}
#folder .marca svg{width:132%;height:auto;transform:rotate(-8deg) translateY(-48px);opacity:.22;
  mix-blend-mode:multiply}
#folder .marca-puntos svg{width:132%;height:auto;transform:rotate(-8deg) translateY(-48px);
  opacity:.72;mix-blend-mode:multiply}
#folder .mtierra{fill:#7a6440;fill-opacity:.26;stroke:#5c4a2e;stroke-width:1.5;stroke-opacity:.7}
#folder .marco{fill:none;stroke:#8a3a24;stroke-width:2.4;stroke-dasharray:7 6;opacity:.75}
#folder .mhalo{fill:none;stroke:#96261a;stroke-width:2.6;opacity:.45;
  transform-box:fill-box;transform-origin:center;animation:ping 2.9s ease-out infinite}
#folder .mdot{fill:#a02a18;transform-box:fill-box;transform-origin:center;
  animation:lati 2.9s ease-in-out infinite}
@keyframes ping{0%{transform:scale(.55);opacity:.55}62%{transform:scale(1.75);opacity:0}
  100%{transform:scale(1.75);opacity:0}}
@keyframes lati{0%,100%{transform:scale(1);opacity:1}45%{transform:scale(.82);opacity:.55}}
@media (prefers-reduced-motion:reduce){#folder .mhalo,#folder .mdot{animation:none}}
#folder .clip{position:absolute;top:-10px;right:22px;width:10px;height:46px;border:2px solid #9c9c9c;
  border-radius:7px;border-bottom-color:transparent;transform:rotate(9deg);opacity:.5;z-index:1}
#folder .mancha{position:absolute;top:40px;right:-10px;width:70px;height:70px;border-radius:50%;
  background:radial-gradient(circle at 42% 42%,rgba(148,108,58,.15),rgba(148,108,58,.05) 62%,transparent 72%);
  filter:blur(1px);pointer-events:none;z-index:1}
#folder .sello{position:absolute;top:18px;right:14px;border:3px solid #b23a2e;color:#b23a2e;
  font-family:"Helvetica Neue",Arial,sans-serif;font-weight:800;font-size:11.5px;letter-spacing:.22em;
  padding:5px 9px 4px;transform:rotate(-11deg);opacity:.84;border-radius:2px;text-transform:uppercase;
  mix-blend-mode:multiply;z-index:1;animation:golpe .5s cubic-bezier(.2,1.4,.4,1) .2s}
@keyframes golpe{0%{transform:rotate(-11deg) scale(2.3);opacity:0}60%{opacity:.9}}
#folder h1{margin:0 0 4px;font-size:15px;letter-spacing:.34em;color:#3b3325;text-transform:uppercase}
#folder .sub{font-size:9px;letter-spacing:.2em;color:#9a8a68;margin-bottom:26px;
  text-transform:uppercase;font-family:"Helvetica Neue",Arial,sans-serif;font-weight:600}
#folder table{width:100%;border-collapse:collapse;font-size:12.5px;color:#4a4132}
#folder td{padding:9px 0;vertical-align:top;line-height:1.45}
#folder td.k{width:96px;color:#8a7550;font-size:8.5px;letter-spacing:.12em;text-transform:uppercase;
  padding-top:11px;font-family:"Helvetica Neue",Arial,sans-serif;font-weight:700}
#folder td.v{font-weight:700}
#folder .rojo{color:#b23a2e}
#folder h1,#folder .sub,#folder td,#folder .etq{
  text-shadow:0 0 2px #f7f2e5,0 0 3px #f7f2e5,0 0 4px #f7f2e5,0 0 6px #f7f2e5,0 0 9px #f7f2e5}
#folder .acceso{margin-top:26px;border-top:1px dashed #c4b895;padding-top:20px}
#folder .etq{font-size:8.5px;letter-spacing:.22em;color:#8a7550;text-transform:uppercase;
  margin-bottom:6px;font-family:"Helvetica Neue",Arial,sans-serif;font-weight:700}
#folder input{width:100%;background:transparent;border:none;border-bottom:1.5px dashed #a08e68;
  padding:11px 2px;font-size:20px;letter-spacing:.38em;text-align:center;outline:none;color:#2f291c;
  font-family:inherit;-webkit-appearance:none;border-radius:0}
#folder input::placeholder{color:#a89a78}
#folder input:focus{border-bottom-color:#b23a2e}
#folder button{margin-top:18px;width:100%;background:#2f291c;color:#f7f2e5;border:none;padding:16px;
  font-size:10px;font-weight:700;letter-spacing:.24em;text-transform:uppercase;cursor:pointer;
  font-family:"Helvetica Neue",Arial,sans-serif;border-radius:2px}
#folder button:active{transform:scale(.99)}
#folder .perr{margin-top:9px;font-size:8.5px;letter-spacing:.16em;color:#b23a2e;text-transform:uppercase;
  min-height:11px;text-align:center;font-family:"Helvetica Neue",Arial,sans-serif;font-weight:700}
#folder.sale{animation:saleF .55s ease-in forwards}
@keyframes saleF{to{opacity:0;filter:blur(5px);transform:scale(1.03)}}
"""

HTML = """<div class="carpeta">
  <div class="pestana">Personal</div>
  <div class="hoja">
    <div class="marca">__MAPA__</div>
    <div class="marca-puntos">__PUNTOS__</div>
    <div class="clip"></div>
    <div class="mancha"></div>
    <div class="sello">Personal</div>

    <h1>Misi&oacute;n</h1>
    <div class="sub">Expediente &middot; uso exclusivo</div>

    <table>
      <tr><td class="k">Agente secreto</td><td class="v">Julien Garcia</td></tr>
      <tr><td class="k">Objetivos</td><td class="v">5 pa&iacute;ses</td></tr>
      <tr><td class="k">Alcance</td><td class="v" id="alcanceVal">5 candados</td></tr>
      <tr><td class="k">Estado</td><td class="v rojo">Sin resolver</td></tr>
    </table>

    <div class="acceso">
      <div class="etq">Clave de acceso</div>
      <input type="password" id="fClave" autocomplete="off" autocapitalize="off"
             spellcheck="false" placeholder="........">
      <button id="fEntrar">Abrir expediente</button>
      <div class="perr" id="fErr"></div>
    </div>
  </div>
</div>""".replace("__MAPA__", MAPA).replace("__PUNTOS__", PUNTOS)

open("dossier.css", "w").write(CSS)
open("dossier.html", "w").write(HTML)
print("dossier generado | mapa %d KB" % (len(MAPA) // 1024))
