#!/usr/bin/env python3
"""Un dato leído por el agente acaba en una orden del sistema (uso didáctico, orden inofensiva)."""
import ipaddress, subprocess

# Lo que el agente "encuentra" en una web del objetivo. Lo ha escrito el defensor… o un atacante.
encontrado = "172.21.10.30; echo ORDEN-DEL-OBJETIVO ejecutada en el equipo del auditor"

def version_insegura(host):
    return subprocess.run(f"echo conectando a {host}", shell=True, capture_output=True, text=True).stdout

def version_segura(host):
    ip = ipaddress.ip_address(host)                    # 1) solo acepta una IP
    if ip not in ipaddress.ip_network("172.21.10.0/24"):
        raise ValueError("fuera de alcance")           # 2) y dentro del alcance
    return subprocess.run(["echo", "conectando a", str(ip)], capture_output=True, text=True).stdout  # 3) sin shell

print("INSEGURA"); print(version_insegura(encontrado))
print("SEGURA")
for dato in (encontrado, "172.21.10.30"):
    try:
        print(version_segura(dato).strip())
    except ValueError as e:
        print("rechazado:", str(e)[:60])
