#!/usr/bin/env python3
"""Busca órdenes pegadas en Win+R (clave RunMRU) que no escribiría un usuario normal. Datos inventados."""
import re

# (equipo, usuario, valor guardado en RunMRU) — Sysmon, evento 13
eventos = [
    ("win10", "uxia",  r"notepad\1"),
    ("win10", "brais", r"\\srvweb\compartida\1"),
    ("win10", "noa",   r"powershell -w hidden -c echo demo # Verificacion CAPTCHA 4821\1"),
    ("win10", "admin", r"powershell\1"),
]
INTERPRETE = re.compile(r"\b(powershell|pwsh|cmd|mshta|wscript|cscript|rundll32|curl)\b", re.I)
RAREZAS = {
    "ventana oculta": r"-w\w*\s+h",
    "orden codificada": r"\s-e(nc\w*)?\s",
    "descarga": r"https?://|\biwr\b|\bcurl\b",
    "texto señuelo": r"captcha|verif|robot",
}
for equipo, usuario, valor in eventos:
    orden = valor.removesuffix(r"\1")
    motivos = [n for n, p in RAREZAS.items() if re.search(p, orden, re.I)]
    if INTERPRETE.search(orden):
        nivel = "ALERTA" if motivos else "revisar"
    else:
        nivel = "normal"
    print(f"{nivel:8}{usuario:7}{orden[:45]:47}{', '.join(motivos)}")
