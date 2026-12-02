#!/usr/bin/env python3
"""Inserta/actualiza la sección «Notas» (fundamentos de ciberseguridad) bajo Recursos.

Uso:  python3 gen_notas.py && python3 sync_notas.py [ruta/index.html]
Fuente única: notas.json (generado por gen_notas.py). Idempotente. Sección pública:
build_alumnado.py la conserva en la versión de alumnado. Requiere que la web ya tenga Recursos.
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
target = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "index.html"
N = json.loads((ROOT / "notas.json").read_text(encoding="utf-8"))
MARK = "function notasSection("

CSS = """
/* --- notas --- */
.nfig{margin:16px 0;text-align:center}.nfig figcaption{font-size:12.5px;color:var(--muted);margin-top:6px;line-height:1.45}
.nsv{width:100%;max-width:640px;height:auto}
.nsv text{fill:var(--ink);font-family:var(--sans);font-size:13px}
.nsv .t{font-weight:600}.nsv .s{font-size:11.5px;fill:var(--muted)}.nsv .big{font-size:24px}.nsv .x{fill:var(--attack);font-size:22px}
.nsv .bx{fill:var(--surface-2);stroke:var(--border-strong);stroke-width:1.2}
.nsv .ar{stroke:var(--muted);stroke-width:1.5;fill:none}.nsv .mk{fill:var(--muted)}.nsv .dash{stroke-dasharray:5 4}
.nsv .k1{fill:var(--ud1);fill-opacity:.16;stroke:var(--ud1)}.nsv .k2{fill:var(--ud2);fill-opacity:.16;stroke:var(--ud2)}
.nsv .k3{fill:var(--ud3);fill-opacity:.16;stroke:var(--ud3)}.nsv .k4{fill:var(--ud4);fill-opacity:.16;stroke:var(--ud4)}
.nsv .k5{fill:var(--ud5);fill-opacity:.16;stroke:var(--ud5)}.nsv .kA{fill:var(--attack);fill-opacity:.14;stroke:var(--attack)}
.nsv .kD{fill:var(--defend);fill-opacity:.2;stroke:var(--defend)}.nsv .kP{fill:var(--surface-3);stroke:var(--border-strong)}
.nqa{border-top:1px solid var(--border);padding:8px 2px}.nqa summary{cursor:pointer;font-weight:600}.nqa p{margin:8px 0 2px;color:var(--muted)}
.ampblk h4{margin:18px 0 6px;font-family:var(--disp);font-size:15px}
"""

ENGINE_FN = r"""function notasSection(){var R=D.notas,s=el('section','unit ampunit recunit');s.id='notas';s.style.setProperty('--udc','var(--ud4)');
 var blocks=R.bloques.map(function(b){return '<details class="ampblk" id="notas-'+b.id+'"><summary><span class="ab-h">'+b.h+'</span><span class="chev">'+ICON.chev+'</span></summary><div class="ab-body">'+(b.d?'<p class="rc-cd">'+b.d+'</p>':'')+b.html+'</div></details>';}).join('');
 s.innerHTML='<div class="uhead"><div class="sec-head"><span class="tag" style="background:var(--ud4)">NOT</span><h2>Notas: fundamentos de ciberseguridad</h2></div><p class="lead">'+R.intro+'</p><p class="sec-meta amp-src">'+R.origen+' · actualizado '+R.actualizado.split('-').reverse().join('/')+'</p>'
  +'<div class="recctl"><button type="button" class="ampall" data-act="open">Abrir todo</button><button type="button" class="ampall" data-act="close">Cerrar todo</button></div></div>'+blocks;
 return s;}
"""

NAV_OLD = "h+='<li class=\"grp\">Cierre</li>';"
NAV_NEW = ("if(D.notas){h+='<li class=\"grp\">Notas</li>';var nsub=D.notas.bloques.map(function(c){return '<li class=\"l2\">'+nl('notas-'+c.id,'\\u00b7',c.h,'var(--ud4)')+'</li>';}).join('');"
           "h+='<li class=\"unit\" data-u=\"notas\"><div class=\"row\">'+nl('notas','NOT','Notas: fundamentos','var(--ud4)','udh')+TG+'</div><ul class=\"l2s\">'+nsub+'</ul></li>';}"
           + NAV_OLD)
MAIN_OLD = "if(D.recursos){main.appendChild(recursosSection());}\n"
MAIN_ADD = "if(D.notas){main.appendChild(notasSection());}\n"

s = target.read_text(encoding="utf-8")
j = s.find("window.DATA=") + len("window.DATA=")
D, end = json.JSONDecoder().raw_decode(s[j:])
head, eng = s[:j], s[j + end:]
D["notas"] = N
if MARK in eng:
    k = eng.index(MARK); e = eng.index(" return s;}\n", k) + len(" return s;}\n")
    eng = eng[:k] + ENGINE_FN + eng[e:]
else:
    assert MAIN_OLD in eng, "falta Recursos: ejecuta antes sync_recursos.py"
    k = eng.index("function evalSection(")
    eng = eng[:k] + ENGINE_FN + eng[k:]
    assert eng.count(NAV_OLD) == 1, "menú: grupo Cierre no hallado"
    eng = eng.replace(NAV_OLD, NAV_NEW)
    eng = eng.replace(MAIN_OLD, MAIN_OLD + MAIN_ADD, 1)
    head = head.replace("</style>", CSS + "</style>", 1)
    print("motor y CSS de notas añadidos")
else_css = "/* --- notas --- */"
if else_css in head:   # actualiza el CSS si ya existía
    a = head.index(else_css); b = head.index("</style>", a)
    head = head[:a] + CSS.strip("\n") + "\n" + head[b:]
target.write_text(head + json.dumps(D, ensure_ascii=False) + eng, encoding="utf-8")
print(f"{target.name}: notas con {len(N['bloques'])} bloques")
