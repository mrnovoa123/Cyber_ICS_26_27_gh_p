#!/usr/bin/env python3
"""Rotación del token de renovación y detección de robo (simulación, uso didáctico)."""
import secrets

familias = {}   # familia -> usuario y estado (una por inicio de sesión)
tokens = {}     # token   -> familia y si ya se ha usado

def emitir(familia):
    t = secrets.token_urlsafe(32)
    tokens[t] = {"familia": familia, "usado": False}
    return t

def iniciar_sesion(usuario):
    familia = secrets.token_hex(4)
    familias[familia] = {"usuario": usuario, "activa": True}
    return emitir(familia)

def renovar(t):
    """Devuelve (código HTTP, token nuevo o None, motivo)."""
    datos = tokens.get(t)
    if datos is None:
        return 401, None, "token desconocido"
    familia = familias[datos["familia"]]
    if not familia["activa"]:
        return 401, None, "sesión anulada"
    if datos["usado"]:                      # alguien presenta un token ya canjeado
        familia["activa"] = False           # no se sabe quién es el ladrón: fuera los dos
        return 401, None, f"ALERTA: token repetido de {familia['usuario']}, sesión anulada"
    datos["usado"] = True
    return 200, emitir(datos["familia"]), "renovado"

if __name__ == "__main__":
    robado = original = iniciar_sesion("brais")     # el atacante copia el token
    otro = iniciar_sesion("noa")
    codigo, del_atacante, motivo = renovar(robado)
    print("1. atacante renueva primero:", codigo, motivo)
    print("2. brais usa el suyo:       ", *renovar(original)[::2])
    print("3. atacante vuelve:         ", *renovar(del_atacante)[::2])
    print("4. noa, sin relación:       ", *renovar(otro)[::2])
