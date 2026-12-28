#!/usr/bin/env python3
"""Dos comprobaciones de OAuth que un conector no se puede saltar."""
import hmac, secrets
from urllib.parse import urlsplit

REGISTRADA = "https://asistente.tecnomarina.example/oauth/retorno"

def floja_prefijo(url):  return url.startswith("https://asistente.tecnomarina.example")
def floja_contiene(url): return "tecnomarina.example" in url
def exacta(url):         return url == REGISTRADA

PRUEBAS = [
    REGISTRADA,
    "https://asistente.tecnomarina.example.atacante.example/oauth/retorno",
    "https://asistente.tecnomarina.example@atacante.example/",
    "https://atacante.example/?x=tecnomarina.example",
]
print("prefijo contiene exacta  servidor real")
for u in PRUEBAS:
    print(f"{floja_prefijo(u)!s:<8}{floja_contiene(u)!s:<9}{exacta(u)!s:<8}{urlsplit(u).hostname}")

sesiones = {}
def iniciar(sesion):
    sesiones[sesion] = secrets.token_urlsafe(32)
    return sesiones[sesion]
def volver(sesion, state):
    esperado = sesiones.pop(sesion, None)          # un solo uso
    return bool(esperado and state) and hmac.compare_digest(esperado, state)

s_lucia = iniciar("lucia"); s_atacante = iniciar("atacante")
print("Lucía con su state:       ", volver("lucia", s_lucia))
print("Lucía lo reutiliza:       ", volver("lucia", s_lucia))
iniciar("lucia")
print("Lucía con enlace ajeno:   ", volver("lucia", s_atacante))
iniciar("lucia")
print("Lucía sin state:          ", volver("lucia", None))
