#!/usr/bin/env python3
"""Genera contenidos/figura_ataques.html: doce ataques ordenados por lo que consigue el atacante."""
from pathlib import Path
F = [
 ("1 · Entrar", "Cómo llega hasta ti", "--accent", [
  ("Phishing y vishing", "Un mensaje o una llamada falsa te pide una clave, un código o un clic.", "T1566"),
  ("ClickFix", "Una verificación falsa te hace copiar, pegar y ejecutar tú la orden.", "T1204.004"),
  ("Vulnerabilidades", "Aprovecha un fallo, conocido o de día cero, en algo expuesto a internet.", "T1190"),
  ("Cadena de suministro", "Entra a través de un programa o proveedor en el que confías.", "T1195")]),
 ("2 · Hacerse pasar por ti", "Qué identidad consigue", "--ambar", [
  ("Credenciales", "Usa contraseñas robadas, reutilizadas o adivinadas.", "T1078 · T1110"),
  ("Infostealer", "Malware que se lleva claves guardadas, cookies y datos.", "T1555 · T1539"),
  ("Robo de sesión", "Con la cookie robada entra sin contraseña ni MFA.", "T1550.004"),
  ("Abuso de OAuth", "Autorizas una app y esta lee tu correo o tus ficheros.", "T1528")]),
 ("3 · Actuar y hacer daño", "Para qué lo usa", "--rojo", [
  ("Herramientas legítimas", "Usa programas normales, como PowerShell o acceso remoto, para no llamar la atención.", "T1059.001 · T1219"),
  ("Ransomware y extorsión", "Cifra los datos, amenaza con publicarlos o ambas cosas.", "T1486 · T1657"),
  ("DDoS", "Satura un servicio hasta dejarlo fuera. No necesita entrar.", "T1498"),
  ("Fraude del correo (BEC)", "Suplanta a un jefe o proveedor para desviar un pago.", "T1657")]),
]
css = """<style>
.atq{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:0;text-align:left}
.atq section{border-top:5px solid var(--c);background:var(--surface-2);border-radius:10px;padding:12px;min-width:0}
.atq .ft{font-weight:700;font-size:17px;line-height:1.25;color:var(--ink);margin:0}
.atq .fs{font-size:13px;color:var(--muted);margin:2px 0 10px}
.atq ul{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.atq li{background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:9px 11px;margin:0;font-size:13.5px;line-height:1.4;color:var(--ink)}
.atq li b{display:block;font-size:14.5px}
.atq li code{display:block;margin-top:4px;padding:0;background:none;border:0;font-family:var(--mono);font-size:11.5px;color:var(--muted)}
@media(max-width:760px){.atq{grid-template-columns:1fr}}
</style>"""
def panel(t, s, c, items):
    li = "".join(f"<li><b>{n}</b>{d}<code>{m}</code></li>" for n, d, m in items)
    return f'<section style="--c:var({c})"><p class="ft">{t}</p><p class="fs">{s}</p><ul>{li}</ul></section>'
html = css + '<figure class="nfig"><div class="atq">' + "".join(panel(*f) for f in F) + ('</div><figcaption>Doce ataques frecuentes ordenados por lo que consigue el atacante. '
 'Un incidente real suele encadenar varios. Códigos de MITRE ATT&amp;CK 20.2.</figcaption></figure>')
Path(__file__).with_suffix(".html").write_text(html, encoding="utf-8")
