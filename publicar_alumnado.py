#!/usr/bin/env python3
"""Copia la versión de alumnado a los dos repositorios públicos, con un control previo.

Uso:  python3 build_alumnado.py && python3 publicar_alumnado.py

Nunca se copia index.html de este repositorio (profesorado) a los públicos. Si el fichero
que se va a copiar lleva contenido docente, el programa se detiene. No hace commit ni push.
"""
import json, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ORIGEN = ROOT / "alumnado"
DESTINOS = {ROOT.parent / "ciber_cdm_ic_apuntes": ["index.html", "recursos.json"],
            ROOT.parent / "cyber_ics_26_27_gh": ["index.html"]}

def comprobar(f):
    s = f.read_text(encoding="utf-8")
    D, _ = json.JSONDecoder().raw_decode(s[s.index("window.DATA=") + len("window.DATA="):])
    malo = [k for k in ("sols", "prac", "resumen") if k in D]
    malo += [c["id"] for c in D["recursos"]["cats"] if c.get("profe") or any(i.get("profe") for i in c["items"])]
    malo += [a["id"] for a in D["ampliacion"] if a["id"] != "segia"]
    if D["role"] != "alumno" or malo or "<!--p" in s:
        sys.exit(f"{f}: contiene material de profesorado (rol {D['role']}; {', '.join(malo)}). No se publica.")

comprobar(ORIGEN / "index.html")
for repo, ficheros in DESTINOS.items():
    if not repo.is_dir():
        print(f"{repo.name}: no está clonado, se omite"); continue
    for n in ficheros:
        shutil.copyfile(ORIGEN / n, repo / n)
    comprobar(repo / "index.html")
    print(f"{repo.name}: {', '.join(ficheros)} copiados y comprobados")
