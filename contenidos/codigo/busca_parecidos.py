#!/usr/bin/env python3
"""Cruza un registro de DNS con los dominios parecidos al propio (lista de dnstwist).

dnstwist -f list tecnomarina.example > parecidos.txt
python3 busca_parecidos.py tecnomarina.example parecidos.txt dns.log
"""
import sys
from collections import defaultdict

def cargar(ruta, propio):
    with open(ruta, encoding="utf-8") as f:
        return {linea.strip().lower() for linea in f if linea.strip()} - {propio}

def coincide(consulta, parecidos):
    """Comprueba el nombre y sus dominios superiores: login.tecnomarlna.example también cuenta."""
    partes = consulta.lower().rstrip(".").split(".")
    for i in range(len(partes) - 1):
        candidato = ".".join(partes[i:])
        if candidato in parecidos:
            return candidato
    return None

def main(propio, lista, registro):
    parecidos = cargar(lista, propio)
    hallazgos = defaultdict(list)
    with open(registro, encoding="utf-8") as f:
        for linea in f:
            hora, equipo, consulta = linea.split()
            if d := coincide(consulta, parecidos):
                hallazgos[d].append((hora, equipo, consulta))
    print(f"{len(parecidos)} dominios parecidos en la lista")
    for d, filas in sorted(hallazgos.items()):
        print(f"\n{d.encode('idna').decode()}  ·  {len({e for _, e, _ in filas})} equipo(s)")
        for hora, equipo, consulta in filas:
            print(f"  {hora}  {equipo}  {consulta}")

if __name__ == "__main__":
    main(*sys.argv[1:4])
