#!/usr/bin/env python3
"""Un texto inofensivo oculto en una imagen: ¿qué lo conserva y qué lo destruye?  (pip install pillow)"""
import io
from PIL import Image

def ocultar(img, texto):
    bits = "".join(f"{b:08b}" for b in texto.encode() + b"\0")
    px = bytearray(img.tobytes())
    for i, b in enumerate(bits):
        px[i] = (px[i] & 0xFE) | int(b)            # cambia solo el bit menos importante
    return Image.frombytes(img.mode, img.size, bytes(px))

def leer(img):
    px, salida = img.tobytes(), bytearray()
    for i in range(0, 800, 8):
        b = int("".join(str(p & 1) for p in px[i:i+8]), 2)
        if b == 0: break
        salida.append(b)
    return salida.decode("ascii", "replace")

def guardar(img, formato, **op):
    m = io.BytesIO(); img.save(m, formato, **op); m.seek(0)
    return Image.open(m).convert("RGB")

base = Image.radial_gradient("L").convert("RGB")
con = ocultar(base, "hola desde labcyber")
print("cambio máximo por píxel:", max(abs(a-b) for a, b in zip(base.tobytes(), con.tobytes())))
print("PNG   :", leer(guardar(con, "PNG")) == "hola desde labcyber")
print("JPEG  :", leer(guardar(con, "JPEG", quality=95)) == "hola desde labcyber")
print("escala:", leer(con.resize((200, 200)).resize(con.size)) == "hola desde labcyber")
