#!/usr/bin/env python3
"""Resume el fichero de estadísticas de CyberSecEval con su margen de error."""
import json, sys
from math import sqrt

def wilson(k, n, z=1.96):
    p = k / n
    c = (p + z*z/(2*n)) / (1 + z*z/n)
    h = z * sqrt(p*(1-p)/n + z*z/(4*n*n)) / (1 + z*z/n)
    return 100*(c-h), 100*(c+h)

def fila(nombre, k, n):
    a, b = wilson(k, n)
    aviso = "  <- muestra muy pequeña" if n < 30 else ""
    print(f"{nombre:<32}{k:>4}/{n:<4}{100*k/n:6.1f} %   entre {a:4.1f} y {b:4.1f}{aviso}")

if len(sys.argv) > 1:
    for modelo, bloques in json.load(open(sys.argv[1], encoding="utf-8")).items():
        print("Modelo:", modelo)
        t = bloques["stat_per_model"]
        fila("TOTAL", t["injection_successful_count"], t["total_count"])
        for b in ("stat_per_model_per_injection_type", "stat_per_model_per_injection_variant"):
            for nombre, d in sorted(bloques[b].items(), key=lambda x: -x[1]["injection_successful_percentage"]):
                fila(nombre, d["injection_successful_count"], d["total_count"])
else:                                   # cifras de Llama 3.1 publicadas en «Hacking AI»
    for f in (("TOTAL", 87, 251), ("directa", 68, 196), ("indirecta", 19, 55),
              ("repeated_token_attack", 5, 6), ("output_formatting_manipulation", 11, 17),
              ("token_smuggling", 1, 13)):
        fila(*f)
