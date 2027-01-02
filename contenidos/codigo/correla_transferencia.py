#!/usr/bin/env python3
"""¿Esta transferencia la hizo el usuario? Junta cuatro fuentes y cuenta indicios. Datos inventados."""
from datetime import datetime, timedelta

# hora UTC, fuente, usuario, suceso, ¿es raro para ese usuario?
eventos = [
    ("2027-01-11T08:02:10", "identidad", "noa",   "inicio de sesión desde la oficina",          False),
    ("2027-01-11T08:15:40", "banca",     "noa",   "nuevo beneficiario: papelería",              True),
    ("2027-01-11T08:20:05", "banca",     "noa",   "TRANSFERENCIA 310 EUR",                      False),
    ("2027-01-11T09:41:33", "equipo",    "brais", "WINWORD.EXE abre powershell.exe",            True),
    ("2027-01-11T09:42:07", "red",       "brais", "conexión a un dominio visto por primera vez", True),
    ("2027-01-11T10:12:04", "identidad", "brais", "inicio de sesión desde IP desconocida",      True),
    ("2027-01-11T10:18:27", "banca",     "brais", "nuevo beneficiario: cuenta extranjera",      True),
    ("2027-01-11T10:22:36", "banca",     "brais", "TRANSFERENCIA 48500 EUR",                    True),
]
VENTANA = timedelta(hours=24)
hora = datetime.fromisoformat

for t, _, usuario, suceso, _ in eventos:
    if not suceso.startswith("TRANSFERENCIA"):
        continue
    raros = [e for e in eventos
             if e[2] == usuario and e[4] and timedelta(0) <= hora(t) - hora(e[0]) <= VENTANA]
    fuentes = sorted({e[1] for e in raros})
    veredicto = ("INCIDENTE: llamar al banco ya" if len(fuentes) >= 3 else
                 "revisar con el usuario" if fuentes else "sin indicios")
    print(f"{suceso} · {usuario} · {len(fuentes)} fuente(s): {', '.join(fuentes)} -> {veredicto}")
    for e in raros:
        print(f"   {e[0][11:]}  {e[1]:10}{e[3]}")
