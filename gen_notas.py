#!/usr/bin/env python3
"""Genera notas.json (apuntes de fundamentos de ciberseguridad con gráficos SVG propios).

Fuente de las «Notas»: se edita aquí (texto y gráficos) y se vuelca con
    python3 gen_notas.py && python3 sync_notas.py [ruta/index.html]
Los gráficos son SVG en línea que usan las variables de color de la web (claro/oscuro).
"""
import json
from html import escape as E
from pathlib import Path

ROOT = Path(__file__).resolve().parent
AVISOS = []


# ───────────────────────── utilidades de dibujo ─────────────────────────
def svg(w, h, body, titulo):
    return (f'<svg class="nsv" viewBox="0 0 {w} {h}" role="img" aria-label="{E(titulo)}" xmlns="http://www.w3.org/2000/svg">'
            '<defs><marker id="nar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            '<path class="mk" d="M0,0 L10,5 L0,10 z"/></marker></defs>' + body + '</svg>')


def fig(svgtxt, caption):
    return f'<figure class="nfig">{svgtxt}<figcaption>{caption}</figcaption></figure>'


def txt(x, y, s, cls="", anchor="middle"):
    c = f' class="{cls}"' if cls else ""
    return f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="{anchor}"{c}>{E(s)}</text>'


def box(x, y, w, h, title, subs=(), cls="k1", dash=False):
    """Caja con título en negrita y líneas secundarias centradas."""
    for line in [title, *subs]:
        if len(line) * 6.3 > w - 8:
            AVISOS.append(f"texto largo ({len(line)*6.3:.0f}>{w-8:.0f}): {line}")
    o = f'<rect class="bx {cls}{" dash" if dash else ""}" x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" rx="9"/>'
    n = 1 + len(subs)
    top = y + h / 2 - (n - 1) * 8 + 4
    o += txt(x + w / 2, top, title, "t")
    for i, s in enumerate(subs):
        o += txt(x + w / 2, top + 16 * (i + 1) - 1, s, "s")
    return o


def arrow(x1, y1, x2, y2, dash=False):
    return f'<line class="ar{" dash" if dash else ""}" x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" marker-end="url(#nar)"/>'


def flow(steps, per_row, W=600, gap=26, loop=False, title="Proceso"):
    """steps: [(título, [subs], clase)] en filas de per_row; devuelve svg."""
    pad = 4
    bw = (W - 2 * pad - (per_row - 1) * gap) / per_row
    nsub = max(len(s[1]) for s in steps)
    bh = 30 + 16 * nsub
    rows = (len(steps) + per_row - 1) // per_row
    rowgap = 34
    H = rows * bh + (rows - 1) * rowgap + 2 * pad + (30 if loop else 0)
    o = ""
    pos = []
    for i, (t, subs, cls) in enumerate(steps):
        r, c = divmod(i, per_row)
        x = pad + c * (bw + gap)
        y = pad + r * (bh + rowgap)
        pos.append((x, y))
        o += box(x, y, bw, bh, t, subs, cls)
    for i in range(len(steps) - 1):
        (x1, y1), (x2, y2) = pos[i], pos[i + 1]
        if y1 == y2:
            o += arrow(x1 + bw, y1 + bh / 2, x2, y2 + bh / 2)
        else:  # salto de fila: codo
            mid = y1 + bh + rowgap / 2
            o += (f'<path class="ar" d="M{x1 + bw / 2:.0f},{y1 + bh:.0f} V{mid:.0f} H{x2 + bw / 2:.0f} V{y2:.0f}" marker-end="url(#nar)"/>')
    if loop:  # vuelta del último al primero (una sola fila)
        yb = pad + bh
        xl, xf = pos[-1][0] + bw / 2, pos[0][0] + bw / 2
        o += (f'<path class="ar dash" d="M{xl:.0f},{yb:.0f} V{yb + 22:.0f} H{xf:.0f} V{yb + 2:.0f}" marker-end="url(#nar)"/>')
    return svg(W, H, o, title)


def tbl(headers, rows, small=False):
    th = "".join(f"<th>{h}</th>" for h in headers)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tbl-wrap"><table{" class=nsm" if small else ""}><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def code(who, lines):
    return (f'<div class="code"><div class="bar"><span class="who">{E(who)}</span><button class="copy" type="button">copiar</button></div>'
            f'<pre>{E(lines)}</pre></div>')


def ud(s):
    return f'<p class="rc-or">Se trabaja en: {s}</p>'


def note(t, warn=False):
    return f'<div class="note{" warn" if warn else ""}"><div>{t}</div></div>'


# ───────────────────────── gráficos ─────────────────────────
def g_amenaza():
    o = box(4, 6, 170, 62, "Amenaza", ["peligro posible", "(alguien o algo)"], "kA")
    o += box(215, 6, 170, 62, "Ataque", ["intento de explotar", "una debilidad"], "k1")
    o += box(426, 6, 170, 62, "Incidente", ["se rompe C, I o D", "(daño real)"], "kA")
    o += arrow(174, 37, 215, 37) + arrow(385, 37, 426, 37)
    o += txt(300, 94, "Malware = herramienta: software malicioso que usa el ataque", "s")
    o += txt(300, 126, "¿De dónde viene la amenaza?", "t")
    items = [("Externa", "hackers, bandas", "k1"), ("Interna", "empleados,", "k2"), ("Accidental", "error, mala config.", "k3"), ("Natural", "fuego, inundación", "k4")]
    for i, (a, b, c) in enumerate(items):
        x = 4 + i * 150
        sub = [b] if i != 1 else ["empleados,", "contratas"]
        o += box(x, 138, 140, 52, a, sub, c)
    return fig(svg(600, 200, o, "De la amenaza al incidente y origen de las amenazas"),
               "Amenaza → ataque → incidente. Una vulnerabilidad sin amenaza no hace daño; una amenaza sin vulnerabilidad, tampoco.")


def g_aaa():
    s = [("Identidad", ["¿quién dice", "ser? (usuario)"], "k1"), ("Autenticación", ["¿es verdad?", "(prueba)"], "k2"),
         ("Autorización", ["¿qué puede", "hacer?"], "k3"), ("Registro", ["¿qué hizo?", "(logs)"], "k4")]
    return fig(flow(s, 4, title="Cadena AAA: identidad, autenticación, autorización y registro"),
               "AAA: sin registro (accounting) no hay trazabilidad, y sin trazabilidad no hay investigación posible.")


def g_mfa():
    o = ""
    items = [("Algo que sabes", "contraseña, PIN", "k1", "🔑"), ("Algo que tienes", "app TOTP, FIDO2", "k3", "📱"), ("Algo que eres", "huella, rostro", "k4", "🖐")]
    for i, (a, b, c, ic) in enumerate(items):
        cx = 100 + i * 200
        o += f'<circle class="bx {c}" cx="{cx}" cy="62" r="52"/>'
        o += txt(cx, 56, a, "t") + txt(cx, 74, b, "s")
    o += txt(200, 66, "+", "t") .replace('class="t"', 'class="t big"') + txt(400, 66, "+", "t").replace('class="t"', 'class="t big"')
    return fig(svg(600, 124, o, "Los tres factores de autenticación"),
               "MFA = combinar al menos dos factores de categorías distintas. Dos contraseñas no son MFA.")


def g_red():
    o = box(210, 4, 180, 46, "Internet", ["bloqueado en modo ataque"], "k5", dash=True)
    o += box(190, 78, 220, 66, "siem · 172.21.10.10", ["gateway + Suricata (NIDS)", "Wazuh · TheHive"], "kD")
    o += f'<line class="ar dash" x1="300" y1="50" x2="300" y2="78"/>'
    o += txt(300, 66, "✕", "t").replace('class="t"', 'class="t x"')
    o += '<line class="ar" x1="40" y1="172" x2="560" y2="172" style="stroke-width:3"/>'
    o += txt(560, 164, "172.21.10.0/24", "s", "end")
    o += '<line class="ar" x1="300" y1="144" x2="300" y2="172"/>'
    hosts = [("kali · .100", "atacante / forense", "kA", 40), ("win10 · .20", "víctima + Sysmon", "k1", 230), ("srvweb · .30", "víctima LAMP", "k2", 420)]
    for t, sub, c, x in hosts:
        o += box(x, 200, 140, 52, t, [sub], c)
        o += f'<line class="ar" x1="{x + 70}" y1="172" x2="{x + 70}" y2="200"/>'
    return fig(svg(600, 262, o, "Segmento aislado del laboratorio con IDS"),
               "El laboratorio como ejemplo de segmentación: un único segmento aislado y un nodo (siem) que ve todo el tráfico lateral.")


def g_cripto():
    o = txt(300, 14, "Simétrica: una sola clave para cifrar y descifrar", "t")
    o += box(4, 26, 120, 50, "Texto claro", ["legible"], "k1") + box(240, 26, 120, 50, "Texto cifrado", ["ilegible"], "k4") + box(476, 26, 120, 50, "Texto claro", ["legible"], "k1")
    o += arrow(124, 51, 240, 51) + arrow(360, 51, 476, 51)
    o += txt(182, 44, "clave K", "s") + txt(418, 44, "la misma K", "s")
    o += txt(300, 122, "Asimétrica: par de claves (pública + privada)", "t")
    o += box(4, 134, 120, 50, "Texto claro", ["legible"], "k1") + box(240, 134, 120, 50, "Texto cifrado", ["ilegible"], "k4") + box(476, 134, 120, 50, "Texto claro", ["legible"], "k1")
    o += arrow(124, 159, 240, 159) + arrow(360, 159, 476, 159)
    o += txt(182, 152, "pública del", "s") + txt(182, 176, "destinatario", "s") + txt(418, 152, "privada del", "s") + txt(418, 176, "destinatario", "s")
    return fig(svg(600, 196, o, "Cifrado simétrico y asimétrico"),
               "Lo habitual es combinarlas: la asimétrica reparte una clave y la simétrica (más rápida) cifra los datos. Es lo que hace TLS.")


def g_cloud():
    cols = ["Local", "IaaS", "PaaS", "SaaS"]
    rows = ["Datos y accesos", "Aplicación", "SO y entorno", "Red y virtualización", "Hardware y CPD"]
    # 1 = cliente, 0 = proveedor
    M = [[1, 1, 1, 1], [1, 1, 1, 0], [1, 1, 0, 0], [1, 0, 0, 0], [1, 0, 0, 0]]
    x0, cw, ch, y0 = 150, 108, 36, 30
    o = ""
    for j, c in enumerate(cols):
        o += txt(x0 + j * cw + cw / 2 - 2, 20, c, "t")
    for i, r in enumerate(rows):
        o += txt(x0 - 8, y0 + i * ch + ch / 2 + 4, r, "s", "end")
        for j in range(4):
            cls = "kD" if M[i][j] else "kP"
            o += f'<rect class="bx {cls}" x="{x0 + j * cw}" y="{y0 + i * ch}" width="{cw - 4}" height="{ch - 4}" rx="6"/>'
            o += txt(x0 + j * cw + cw / 2 - 2, y0 + i * ch + ch / 2 + 2, "tú" if M[i][j] else "proveedor", "s")
    o += '<rect class="bx kD" x="586" y="40" width="10" height="10" rx="2"/>' if False else ""
    return fig(svg(600, 216, o, "Modelo de responsabilidad compartida según IaaS, PaaS y SaaS"),
               "Cuanto más «gestionado» es el servicio, menos tareas son tuyas, pero los datos y quién accede a ellos siempre lo son.")


def g_contenedor():
    s = [("Imagen", ["escaneo:", "Trivy, Scout"], "k1"), ("Registro", ["solo imágenes", "de confianza"], "k2"),
         ("Contenedor", ["runtime:", "Falco"], "k3"), ("Clúster", ["kube-bench,", "RBAC, red"], "k4")]
    return fig(flow(s, 4, title="Dónde se controla la seguridad de un contenedor"), "Cada etapa tiene su control: se revisa antes de ejecutar, y se vigila mientras se ejecuta.")


def g_devsecops():
    s = [("Plan", ["modelar", "amenazas"], "k1"), ("Código", ["secretos,", "SAST"], "k2"), ("Build", ["dependencias", "(SCA)"], "k3"),
         ("Test", ["DAST", "(ZAP)"], "k4"), ("Deploy", ["imagen e IaC", "revisadas"], "k5"), ("Operate", ["monitorizar,", "parchear"], "kD")]
    return fig(flow(s, 3, title="Controles de seguridad en cada etapa del ciclo DevSecOps"),
               "«Shift left»: cuanto antes se encuentra un fallo, más barato es corregirlo. Un secreto subido a Git cuesta minutos antes y días después.")


def g_vuln():
    s = [("Identificar", ["escanear,", "inventariar"], "k1"), ("Priorizar", ["riesgo real,", "no solo CVSS"], "k2"),
         ("Remediar", ["parche o", "mitigación"], "k3"), ("Validar", ["reescanear y", "comprobar"], "k4")]
    return fig(flow(s, 4, loop=True, title="Ciclo de gestión de vulnerabilidades"), "Es un ciclo, no una lista: al validar vuelven a aparecer hallazgos nuevos.")


def g_soc():
    s = [("Nivel 1", ["vigila alertas", "y hace triaje"], "k1"), ("Nivel 2", ["investiga y", "responde"], "k3"), ("Nivel 3", ["amenazas avanzadas", "y caza"], "kA")]
    return fig(flow(s, 3, title="Escalado de alertas en un SOC"),
               "Una alerta sube de nivel cuando el anterior no puede resolverla. En el laboratorio, el alumnado hace los tres papeles.")


def g_ir():
    s = [("1 Preparación", ["equipo, planes,", "herramientas"], "k1"), ("2 Detección", ["y análisis"], "k2"), ("3 Contención", ["limitar el daño"], "k3"),
         ("4 Erradicación", ["eliminar la causa"], "k4"), ("5 Recuperación", ["volver a operar"], "k5"), ("6 Lecciones", ["aprendidas"], "kD")]
    return fig(flow(s, 3, title="Ciclo de respuesta a incidentes en seis fases"),
               "Las lecciones aprendidas realimentan la preparación: por eso es un ciclo y no una línea.")


def g_cadena():
    s = [("Identificar", ["qué y dónde"], "k1"), ("Recopilar", ["de más a menos", "volátil"], "k2"), ("Preservar", ["hash + copia", "de trabajo"], "k3"),
         ("Analizar", ["sobre la copia"], "k4"), ("Documentar", ["cadena de", "custodia"], "k5")]
    return fig(flow(s, 5, W=620, gap=18, title="Manejo de la evidencia digital"),
               "Si falla la cadena de custodia, la prueba pierde valor aunque el análisis sea correcto.")


def g_rto():
    o = '<line class="ar" x1="20" y1="90" x2="580" y2="90" style="stroke-width:2.5"/>'
    o += '<line x1="300" y1="40" x2="300" y2="110" style="stroke:var(--attack);stroke-width:3"/>'
    o += txt(300, 30, "INCIDENTE", "t") + txt(300, 126, "ataque o fallo", "s")
    o += '<line x1="130" y1="62" x2="130" y2="118" style="stroke:var(--verde);stroke-width:2.5"/>' + txt(130, 136, "última copia buena", "s")
    o += '<line x1="470" y1="62" x2="470" y2="118" style="stroke:var(--verde);stroke-width:2.5"/>' + txt(470, 136, "servicio restablecido", "s")
    o += '<path class="ar" d="M300,66 H130" marker-end="url(#nar)"/>' + txt(210, 58, "RPO: datos perdidos", "t")
    o += '<path class="ar" d="M300,66 H470" marker-end="url(#nar)"/>' + txt(390, 58, "RTO: tiempo parado", "t")
    return fig(svg(600, 150, o, "RPO y RTO sobre una línea de tiempo"),
               "RPO mira hacia atrás (cuántos datos puedo perder); RTO mira hacia delante (cuánto puedo estar parado). Definen la frecuencia de copias y el plan de recuperación.")


def g_grc():
    o = box(4, 4, 190, 62, "Gobierno", ["políticas, roles,", "responsabilidades"], "k1")
    o += box(205, 4, 190, 62, "Riesgo", ["identificar, evaluar", "y reducir"], "kA")
    o += box(406, 4, 190, 62, "Cumplimiento", ["leyes, normas", "y estándares"], "k4")
    return svg(600, 72, o, "Los tres pilares de GRC")


def g_riesgo():
    s = [("Identificar", ["activos y", "amenazas"], "k1"), ("Evaluar", ["probabilidad", "× impacto"], "k2"), ("Priorizar", ["los mayores", "primero"], "k3"),
         ("Tratar", ["mitigar, transferir,", "aceptar, evitar"], "k4"), ("Monitorizar", ["indicadores", "y alertas"], "k5"), ("Revisar", ["y volver a", "empezar"], "kD")]
    return fig(flow(s, 3, title="Proceso de gestión de riesgos"), "Es el mismo ciclo PDCA de la auditoría de la UD1 aplicado al riesgo.")


# ───────────────────────── contenido ─────────────────────────
B = []


def bloque(id, h, d, html):
    B.append({"id": id, "h": h, "d": d, "html": html})


# 0 · mapa
mapa_rows = [
    ("<a href=\"#notas-amenazas\">1. Amenazas, ataques y malware</a>", "Amenaza ≠ ataque ≠ incidente; el malware es la herramienta.", "UD1"),
    ("<a href=\"#notas-iam\">2. Identidad y acceso</a>", "Quién eres, qué puedes hacer y qué hiciste. Mínimo privilegio y MFA.", "UD1, UD4"),
    ("<a href=\"#notas-red\">3. Seguridad de red</a>", "Segmentar, filtrar, detectar y cifrar el tráfico.", "UD2, UD4"),
    ("<a href=\"#notas-web\">4. Aplicaciones y web</a>", "Validar entradas, consultas parametrizadas, sesiones seguras.", "UD3, UD4"),
    ("<a href=\"#notas-cripto\">5. Criptografía</a>", "Cifrar, firmar y resumir: cada cosa resuelve un problema distinto.", "UD1, UD3"),
    ("<a href=\"#notas-cloud\">6. Nube</a>", "Responsabilidad compartida: los datos y los accesos son tuyos.", "Ampliación"),
    ("<a href=\"#notas-contenedores\">7. Contenedores y Kubernetes</a>", "Imágenes limpias, sin privilegios y vigiladas en ejecución.", "UD3, UD4"),
    ("<a href=\"#notas-devsecops\">8. DevSecOps</a>", "Seguridad en cada etapa del desarrollo, no al final.", "Ampliación"),
    ("<a href=\"#notas-deteccion\">9. Detección y análisis</a>", "Firmas, anomalías, comportamiento, IoC e inteligencia de amenazas.", "UD2"),
    ("<a href=\"#notas-soc\">10. SOC</a>", "Equipo + procesos + tecnología (SIEM, EDR, SOAR) vigilando 24/7.", "UD2"),
    ("<a href=\"#notas-ir\">11. Respuesta a incidentes</a>", "Preparar, detectar, contener, erradicar, recuperar y aprender.", "UD1–UD5"),
    ("<a href=\"#notas-forense\">12. Forense y recuperación</a>", "Evidencia con cadena de custodia; RTO, RPO y copias.", "UD3, UD4"),
    ("<a href=\"#notas-grc\">13. Gobierno, riesgo y cumplimiento</a>", "Políticas, riesgos y normas (ENS, ISO 27001, RGPD, NIS2).", "UD1, UD5"),
    ("<a href=\"#notas-herramientas\">14. Herramientas y comandos</a>", "Qué herramienta resuelve qué pregunta, y solo con permiso.", "Todas"),
]
bloque("mapa", "Mapa de un vistazo: 14 temas, una idea cada uno",
       "Resumen de una página y qué unidad del módulo trabaja cada tema.",
       "<p>Estas notas condensan los <b>fundamentos</b> que sostienen todo el módulo, para repasar antes de una práctica o un examen. "
       "Cada tema tiene su idea central, un gráfico y, cuando procede, un matiz o una conexión con el laboratorio. "
       "Si solo te quedas con una frase: <b>se protege por capas, se detecta pronto y se responde con un plan</b>.</p>"
       + tbl(["Tema", "Idea para recordar", "Dónde se trabaja"], mapa_rows)
       + note("<b>Cómo usar estas notas:</b> lee primero el gráfico, después la tabla, y comprueba con el repaso del final. "
              "Las siglas desconocidas están en el <a href=\"#notas-glosario\">glosario</a>. Para las capas de defensa mira también la sección «Defensa en profundidad» de la UD1."))

# 1 · amenazas
bloque("amenazas", "1. Amenazas, ataques y malware", "Qué es cada cosa, tipos de malware, ingeniería social, técnicas y amenazas avanzadas.",
       ud("UD1 (conceptos, ingeniería social), UD2 (detectarlo), UD3 (analizar malware)")
       + g_amenaza()
       + "<h4>Tipos de malware y cómo se nota</h4>"
       + tbl(["Tipo", "Qué hace", "Señal típica al detectarlo"], [
           ["<b>Virus</b>", "Se adjunta a ficheros y se propaga al ejecutarlos.", "Ejecutables cuyo hash cambia (monitorización de integridad de ficheros)."],
           ["<b>Gusano</b>", "Se propaga solo por la red.", "Tráfico lateral anómalo (p. ej. SMB, puerto 445) en el IDS."],
           ["<b>Troyano</b>", "Se disfraza de programa legítimo.", "Proceso desconocido con conexiones salientes periódicas."],
           ["<b>Ransomware</b>", "Cifra los datos y exige un pago.", "Renombrado masivo de ficheros, nota de rescate, borrado de copias."],
           ["<b>Spyware</b>", "Espía la actividad y roba información.", "Captura de teclado o pantalla, envíos a destinos raros."],
           ["<b>Adware</b>", "Muestra anuncios y rastrea el comportamiento.", "Extensiones nuevas del navegador, ventanas emergentes."],
           ["<b>Rootkit</b>", "Oculta su presencia en el sistema.", "Diferencias entre lo que el sistema dice y lo que se ve desde fuera."],
           ["<b>Sin fichero (fileless)</b>", "Vive en memoria y abusa de herramientas del sistema (PowerShell, WMI).", "Líneas de comando raras en la telemetría de Sysmon; no deja fichero que analizar."],
       ])
       + "<h4>Ingeniería social: atacar a la persona</h4>"
       + tbl(["Técnica", "En una frase", "Defensa principal"], [
           ["<b>Phishing</b>", "Mensajes falsos masivos para robar datos.", "Formación y botón de «reportar»."],
           ["<b>Spear phishing</b>", "El mismo ataque, dirigido a una persona concreta.", "Verificar por otro canal."],
           ["<b>Pretexting</b>", "Una historia inventada para ganar confianza.", "Procedimientos de identificación."],
           ["<b>Baiting</b>", "Un cebo atractivo (descarga gratis, USB abandonado).", "Bloqueo de USB y software autorizado."],
           ["<b>Tailgating</b>", "Entrar detrás de alguien a una zona restringida.", "Control de acceso físico y cultura de preguntar."],
       ])
       + "<h4>Técnicas de ataque habituales</h4>"
       + tbl(["Técnica", "Qué consigue", "Cómo se frena"], [
           ["<b>Hombre en el medio (MITM)</b>", "Intercepta y puede alterar una comunicación.", "Cifrado (TLS), certificados válidos, VPN."],
           ["<b>DoS / DDoS</b>", "Satura el servicio hasta dejarlo inaccesible.", "Limitar tasa, filtrado, servicios anti-DDoS."],
           ["<b>Suplantación (spoofing)</b>", "Falsea identidad: IP, correo, web.", "SPF/DKIM/DMARC, validación, filtrado."],
           ["<b>Secuestro de sesión</b>", "Roba una sesión válida para entrar sin contraseña.", "Cookies Secure/HttpOnly/SameSite, caducidad corta."],
           ["<b>Escalada de privilegios</b>", "Pasa de usuario normal a administrador.", "Mínimo privilegio, parches, auditoría de sudo."],
       ])
       + "<h4>Amenazas avanzadas</h4><ul>"
       "<li><b>Día cero (zero-day):</b> fallo que el fabricante aún no conoce o no ha parcheado. Se mitiga con defensa en capas, no con un parche.</li>"
       "<li><b>APT:</b> ataque sofisticado, sigiloso y de larga duración, a menudo de grupos con muchos recursos.</li>"
       "<li><b>Amenaza interna:</b> alguien con acceso legítimo que lo usa mal, por malicia o por descuido.</li></ul>"
       + note("<b>Matiz:</b> «ataque» e «incidente» no son sinónimos. Un ataque bloqueado por el cortafuegos es un evento; solo es incidente si compromete confidencialidad, integridad o disponibilidad."))

# 2 · IAM
bloque("iam", "2. Identidad y acceso (IAM)", "Identidad, autenticación, autorización, MFA, modelos de control de acceso y mínimo privilegio.",
       ud("UD1 (normativa del puesto, MFA con TOTP, gestor de contraseñas), UD4 (bastionado)")
       + "<p>La seguridad de identidad y acceso asegura que <b>las personas correctas accedan a los recursos correctos en el momento correcto</b>. "
         "IAM es el marco que gestiona esas identidades digitales y sus permisos.</p>"
       + g_aaa() + g_mfa()
       + "<h4>Modelos de control de acceso</h4>"
       + tbl(["Modelo", "Quién decide el acceso", "Ejemplo real"], [
           ["<b>DAC</b> (discrecional)", "El propietario del recurso.", "Permisos de ficheros en Linux (<span class=\"mono\">chmod</span>)."],
           ["<b>MAC</b> (obligatorio)", "Reglas fijas del sistema, no modificables por el usuario.", "SELinux, AppArmor; entornos militares y gubernamentales."],
           ["<b>RBAC</b> (por roles)", "El rol de la persona (administrador, usuario, lector).", "Grupos de Windows, roles de Wazuh y TheHive."],
           ["<b>ABAC</b> (por atributos)", "Usuario + recurso + contexto (hora, ubicación, dispositivo).", "Acceso condicional: solo desde la red de la empresa y en horario laboral."],
       ])
       + "<h4>Mínimo privilegio</h4><ul><li>Dar solo el acceso necesario para la tarea, durante el tiempo necesario.</li>"
         "<li>Reduce el riesgo de mal uso y <b>limita el daño</b> si una cuenta se compromete.</li>"
         "<li>En la práctica: usuario normal + <span class=\"mono\">sudo</span> puntual, cuentas de servicio sin sesión interactiva y revisión periódica de permisos.</li></ul>"
       + note("<b>Matiz sobre el segundo factor:</b> no todos valen igual. Un SMS puede interceptarse; una app TOTP es mejor y una llave FIDO2 resiste el phishing. "
              "Vigila la «fatiga de MFA»: bombardear con avisos hasta que la víctima acepte uno.")
       + "<h4>Buenas prácticas</h4><ul><li>Contraseñas largas y únicas, con gestor de contraseñas.</li><li>MFA en cuentas importantes.</li>"
         "<li>Revisar y eliminar accesos que ya no se usan.</li><li>Gestión centralizada de identidades (Active Directory, Entra ID, Okta).</li></ul>")

# 3 · Red
bloque("red", "3. Seguridad de red", "Componentes, controles, ataques y protocolos seguros, con el laboratorio como ejemplo.",
       ud("UD2 (Suricata, tráfico lateral), UD4 (cortafuegos con nftables, segmentación)")
       + "<p>Proteger una red y sus datos frente al acceso no autorizado, los ataques y el mal uso. Se compone de tres ideas: <b>controlar quién entra, separar para contener y vigilar lo que pasa</b>.</p>"
       + g_red()
       + tbl(["Componente o control", "Qué hace", "En el laboratorio"], [
           ["<b>Cortafuegos</b>", "Permite o bloquea tráfico según reglas.", "nftables (UD4)."],
           ["<b>IDS</b> / <b>IPS</b>", "El IDS detecta y avisa; el IPS además bloquea (va «en línea»).", "Suricata en modo IDS sobre el segmento."],
           ["<b>VPN</b>", "Túnel cifrado sobre una red no confiable.", "Acceso remoto y teletrabajo (normativa del puesto)."],
           ["<b>Segmentación</b>", "Divide la red en partes pequeñas para que un fallo no se extienda.", "Segmento aislado 172.21.10.0/24."],
           ["<b>Monitorización y logs</b>", "Registrar la actividad para encontrar amenazas pronto.", "Wazuh + Suricata."],
       ])
       + "<h4>Protocolos importantes</h4>"
       + tbl(["Protocolo", "Para qué sirve", "Puerto habitual"], [
           ["<b>HTTPS</b>", "Web segura: HTTP dentro de TLS.", "443"],
           ["<b>TLS</b> (antes SSL)", "Cifra los datos en tránsito.", "—"],
           ["<b>SSH</b>", "Acceso remoto seguro a sistemas.", "22"],
           ["<b>IPsec</b>", "Protege la comunicación IP (base de muchas VPN).", "UDP 500/4500"],
       ])
       + note("<b>Matiz:</b> «SSL» está obsoleto; hoy se usa TLS 1.2 o 1.3. Y recuerda que un ataque de <b>suplantación de IP</b> o de <b>hombre en el medio</b> se frena sobre todo con cifrado y autenticación, no solo con el cortafuegos.")
       + "<h4>Buenas prácticas</h4><ul><li>Cortafuegos con reglas revisadas y política «denegar por defecto».</li><li>IDS/IPS y monitorización continua.</li>"
         "<li>VPN para acceso remoto y redes públicas.</li><li>Mínimo privilegio también en la red.</li><li>Dispositivos y software de red parcheados.</li></ul>")

# 4 · web
bloque("web", "4. Seguridad de aplicaciones y web", "Vulnerabilidades web habituales, desarrollo seguro y herramientas de prueba.",
       ud("UD3 (ataque al servidor web del laboratorio), UD4 (medidas correctoras)")
       + "<p><b>Seguridad de aplicaciones</b>: construir, probar y mantener las aplicaciones para protegerlas de amenazas. "
         "<b>Seguridad web</b>: las medidas que protegen sitios, aplicaciones web y datos de usuarios. La referencia de riesgos es el <b>OWASP Top 10</b>.</p>"
       + tbl(["Vulnerabilidad", "Qué ocurre", "Defensa de fondo"], [
           ["<b>Inyección SQL</b>", "Código SQL malicioso se cuela en una consulta para leer o modificar datos.", "Consultas parametrizadas, validar entradas, mínimo privilegio en la base de datos."],
           ["<b>XSS</b> (Cross-Site Scripting)", "Se inyectan scripts en una página para robar datos o sesiones.", "Codificar la salida, política CSP, cookies HttpOnly."],
           ["<b>CSRF</b>", "Engaña al navegador de la víctima para que haga una acción no deseada (cambiar la contraseña).", "Token anti-CSRF y cookies SameSite."],
       ])
       + "<h4>Desarrollo seguro</h4><ul><li>Validar y sanear todas las entradas del usuario.</li><li>Consultas parametrizadas.</li>"
         "<li>Autenticación y autorización correctas en el servidor.</li><li>Frameworks y librerías actualizados.</li><li>Seguir el ciclo de vida de desarrollo seguro (SDLC).</li></ul>"
       + tbl(["Herramienta", "Para qué", "Cuándo"], [
           ["<b>OWASP ZAP</b>", "Pruebas dinámicas de aplicaciones web (de código abierto).", "Laboratorio contra DVWA o Juice Shop."],
           ["<b>Burp Suite</b>", "Interceptar y probar tráfico web.", "Versión Community en el aula."],
           ["<b>Nmap</b>", "Descubrir puertos y servicios (no es un escáner web, pero es el primer paso).", "Antes de las pruebas web."],
           ["<b>Nikto</b>", "Revisa servidores web en busca de problemas comunes.", "Primera pasada sobre srvweb."],
       ])
       + note("<b>Solo sobre sistemas propios o autorizados.</b> En el módulo se practica contra DVWA y Juice Shop en el laboratorio aislado; probar estas técnicas contra sitios reales sin permiso es delito.", warn=True)
       + "<h4>Buenas prácticas</h4><ul><li>HTTPS siempre y autenticación fuerte (MFA).</li><li>Pruebas de seguridad periódicas (p. ej. VAPT).</li>"
         "<li>Corregir rápido y mantener los sistemas actualizados.</li><li>Seguir las guías del OWASP Top 10.</li></ul>")

# 5 · cripto
bloque("cripto", "5. Criptografía: fundamentos", "Objetivos, simétrica frente a asimétrica, algoritmos y usos reales.",
       ud("UD1 (contraseñas y cifrado de disco), UD3 (hash de evidencias)")
       + "<p>La criptografía convierte la información en una forma ilegible para que solo la lea quien está autorizado. Sirve a los pilares de la seguridad así:</p>"
       + tbl(["Objetivo", "Se consigue con", "Idea"], [
           ["<b>Confidencialidad</b>", "Cifrado", "Mantener los datos privados."],
           ["<b>Integridad</b>", "Funciones hash", "Comprobar que nada ha cambiado."],
           ["<b>Autenticación</b>", "Certificados, firma", "Verificar la identidad."],
           ["<b>No repudio</b>", "Firma digital", "Quien firma no puede negarlo."],
       ])
       + g_cripto()
       + tbl(["Algoritmo", "Tipo", "Uso y valoración"], [
           ["<b>AES</b>", "Simétrico", "Estándar para cifrar datos. Usar AES-256 o AES-128 en modo seguro (GCM)."],
           ["<b>RSA</b> / curvas elípticas", "Asimétrico", "Intercambio de claves y firmas."],
           ["<b>SHA-256</b> / SHA-3", "Hash", "Integridad y huella de evidencias."],
           ["<b>MD5</b>, <b>SHA-1</b>", "Hash", "Obsoletos: se pueden fabricar colisiones. No usar para seguridad."],
           ["<b>Argon2</b>, <b>bcrypt</b>", "Hash de contraseñas", "Lentos a propósito. Una contraseña no se guarda con un hash rápido."],
       ])
       + note("<b>Un hash no es cifrado:</b> no se puede «descifrar», solo comparar. Por eso sirve para comprobar integridad y para guardar contraseñas.")
       + "<h4>Usos reales</h4><ul><li><b>HTTPS (TLS):</b> protege la comunicación en la web.</li><li><b>Correo cifrado:</b> contenido privado.</li>"
         "<li><b>Banca y pagos:</b> protege transacciones y datos.</li><li><b>Mensajería segura:</b> cifrado extremo a extremo (Signal, WhatsApp).</li></ul>"
       + code("terminal · huella y cifrado simétrico con OpenSSL (sobre ficheros de práctica)",
              "sha256sum evidencia.dd                      # huella de integridad\nopenssl enc -aes-256-cbc -pbkdf2 -in nota.txt -out nota.enc   # cifrar con contraseña\nopenssl enc -d -aes-256-cbc -pbkdf2 -in nota.enc -out nota2.txt   # descifrar"))

# 6 · cloud
bloque("cloud", "6. Seguridad en la nube", "Responsabilidad compartida, riesgos habituales y controles esenciales.",
       ud("Ampliación (Seguridad en la nube, en Recursos)")
       + "<p>Protege datos, aplicaciones e infraestructura alojados en la nube (AWS, Microsoft Azure, Google Cloud) frente a accesos no autorizados, ciberataques y <b>errores de configuración</b>.</p>"
       + g_cloud()
       + tbl(["Riesgo", "Qué es", "Control principal"], [
           ["<b>Mala configuración</b>", "Ajustes erróneos que exponen recursos (un almacenamiento público).", "CSPM: revisión automática de la configuración."],
           ["<b>Fuga de datos</b>", "Información sensible expuesta o robada.", "Cifrado en reposo y en tránsito."],
           ["<b>Secuestro de cuenta</b>", "El atacante toma el control de una cuenta cloud.", "IAM con mínimo privilegio y MFA."],
           ["<b>API inseguras</b>", "Protección débil de las interfaces.", "Autenticación, límites de tasa y registro."],
       ])
       + note("<b>Matiz:</b> los incidentes en la nube se deben con mucha frecuencia a configuración y credenciales, no a fallos del proveedor. De ahí que la responsabilidad del cliente sea la que más se descuida.")
       + "<h4>Buenas prácticas</h4><ul><li>Mínimo privilegio y MFA.</li><li>Revisar permisos regularmente.</li><li>Registro, alertas y escaneo de vulnerabilidades.</li><li>Configuraciones seguras y copias de seguridad.</li></ul>")

# 7 · contenedores
bloque("contenedores", "7. Seguridad de contenedores y Kubernetes", "Riesgos, controles y herramientas para Docker y Kubernetes.",
       ud("UD3 y UD4: el servidor web del laboratorio ejecuta OWASP Juice Shop en un contenedor")
       + "<p>Protege aplicaciones empaquetadas en contenedores (Docker) y los clústeres que las orquestan (Kubernetes) frente a vulnerabilidades, ataques y accesos no autorizados.</p>"
       + g_contenedor()
       + tbl(["Riesgo", "Ejemplo", "Control"], [
           ["<b>Imágenes vulnerables</b>", "Imagen con software desactualizado.", "Escaneo de imágenes (Trivy, Docker Scout)."],
           ["<b>Privilegios excesivos</b>", "Contenedor ejecutándose como root.", "Usuario sin privilegios, quitar capacidades."],
           ["<b>Secretos expuestos</b>", "Contraseñas o tokens en la imagen o en variables.", "Gestor de secretos (los de Kubernetes, un vault)."],
           ["<b>Mala configuración</b>", "Ajustes débiles que exponen la aplicación.", "kube-bench (CIS Benchmark), revisión de manifiestos."],
       ])
       + "<h4>Componentes clave de Kubernetes</h4><ul><li><b>RBAC:</b> controla el acceso a los recursos del clúster.</li><li><b>Namespaces:</b> organizan y aíslan recursos.</li>"
         "<li><b>Network Policies:</b> restringen la comunicación entre pods.</li><li><b>Admission controllers:</b> hacen cumplir políticas de seguridad al crear recursos.</li></ul>"
       + tbl(["Herramienta", "Función"], [["<b>Trivy</b>", "Escanea imágenes y dependencias."], ["<b>Falco</b>", "Detecta actividad sospechosa en ejecución."],
                                          ["<b>kube-bench</b>", "Comprueba la configuración de Kubernetes contra CIS."], ["<b>Docker Scout</b>", "Analiza vulnerabilidades y propone correcciones."]])
       + code("terminal · revisar la imagen del laboratorio antes de arrancarla", "trivy image bkimminich/juice-shop     # vulnerabilidades conocidas de la imagen\ndocker run -d --read-only --cap-drop ALL --security-opt no-new-privileges <imagen>\n# ejemplo de endurecimiento: comprueba que la aplicación sigue arrancando así"))

# 8 · devsecops
bloque("devsecops", "8. DevSecOps", "Seguridad integrada en el ciclo de desarrollo: pruebas, riesgos y herramientas.",
       ud("Ampliación (Vulnerabilidades web y desarrollo seguro, en Recursos)")
       + "<p>DevSecOps integra la seguridad en <b>cada etapa</b> del ciclo de vida del software. Objetivo: encontrar y corregir problemas pronto, en lugar de esperar al despliegue.</p>"
       + g_devsecops()
       + tbl(["Método", "Qué analiza", "Encuentra"], [
           ["<b>SAST</b>", "El código fuente, sin ejecutarlo.", "Patrones inseguros, inyecciones."],
           ["<b>DAST</b>", "La aplicación en ejecución.", "Fallos visibles desde fuera (XSS, cabeceras)."],
           ["<b>SCA</b>", "Las dependencias de terceros.", "Librerías con vulnerabilidades conocidas."],
           ["<b>Escaneo de secretos</b>", "El repositorio y su historial.", "Contraseñas, tokens y claves subidas por error."],
       ])
       + "<h4>Riesgos comunes</h4><ul><li><b>Dependencias inseguras:</b> librerías y paquetes vulnerables (ataque a la cadena de suministro).</li>"
         "<li><b>Secretos expuestos:</b> credenciales dentro del código.</li><li><b>Pipeline mal configurado:</b> ajustes débiles de CI/CD.</li><li><b>Permisos excesivos</b> en sistemas y recursos.</li></ul>"
       + tbl(["Herramienta", "Función"], [["<b>SonarQube</b>", "Calidad y seguridad estática del código."], ["<b>OWASP ZAP</b>", "Pruebas dinámicas de seguridad web."],
                                          ["<b>Trivy</b>", "Imágenes y dependencias."], ["<b>GitHub Actions</b>", "Automatiza las comprobaciones en cada cambio."]])
       + note("<b>Regla práctica:</b> si un secreto llega a un repositorio, se considera comprometido aunque se borre después; hay que <b>revocarlo y rotarlo</b>, porque el historial de Git lo conserva."))

# 9 · detección
bloque("deteccion", "9. Detección y análisis de amenazas", "Técnicas de detección, indicadores de compromiso, inteligencia de amenazas y gestión de vulnerabilidades.",
       ud("UD2 (detección y clasificación con Wazuh, Suricata y Sysmon)")
       + "<p>Es el proceso de identificar, investigar y entender actividades sospechosas que pueden amenazar sistemas, redes o datos. Objetivo: <b>detectar pronto y evitar incidentes</b>.</p>"
       + tbl(["Técnica", "Cómo detecta", "En el laboratorio"], [
           ["<b>Por firmas</b>", "Compara con patrones de amenazas conocidas.", "Reglas de Suricata y de Wazuh."],
           ["<b>Por anomalías</b>", "Busca comportamiento fuera de lo habitual.", "Picos de tráfico o de intentos de acceso."],
           ["<b>Por comportamiento</b>", "Vigila acciones sospechosas, aunque no haya firma.", "Sysmon: procesos, líneas de comando."],
           ["<b>Caza de amenazas</b>", "Busca proactivamente amenazas ocultas.", "Consultas sobre los logs del SIEM."],
       ])
       + "<h4>Indicadores de compromiso (IoC)</h4><p>Pistas digitales que sugieren que un sistema ha podido ser comprometido.</p>"
       + tbl(["IoC", "Qué señala"], [["<b>Dirección IP</b>", "Conexiones de red sospechosas."], ["<b>Hash de fichero</b>", "Ficheros maliciosos conocidos."],
                                     ["<b>Dominio / URL</b>", "Sitios potencialmente maliciosos."], ["<b>Cambios en el registro</b>", "Modificaciones inesperadas del sistema."]])
       + note("<b>Matiz:</b> los IoC (hash, IP) son fáciles de cambiar para el atacante. Los <b>indicadores de comportamiento</b> (las técnicas MITRE ATT&amp;CK) son más difíciles de esquivar y, por tanto, más valiosos para detectar.")
       + "<h4>Inteligencia de amenazas (Threat Intelligence)</h4>"
       + tbl(["Nivel", "Contenido", "Quién lo usa"], [["<b>Estratégica</b>", "Tendencias y riesgos de alto nivel.", "Dirección"], ["<b>Táctica</b>", "Técnicas y comportamientos del atacante.", "Responsables técnicos"],
                                                   ["<b>Operativa</b>", "Detalles de campañas o ataques concretos.", "Equipo de respuesta"], ["<b>Técnica</b>", "IP, dominios y hashes maliciosos.", "SIEM y analistas"]])
       + "<h4>Gestión de vulnerabilidades</h4>" + g_vuln()
       + tbl(["Herramienta", "Función"], [["<b>Splunk</b>", "Análisis de logs de seguridad."], ["<b>Wireshark</b>", "Análisis de paquetes."],
                                          ["<b>Nessus</b> / <b>OpenVAS</b>", "Escaneo de vulnerabilidades (Nessus es comercial; OpenVAS/Greenbone es libre)."], ["<b>VirusTotal</b>", "Reputación de ficheros, URL y dominios."]]))

# 10 · SOC
bloque("soc", "10. Centro de operaciones de seguridad (SOC)", "Funciones, niveles, tecnologías y alertas típicas.",
       ud("UD2 (el laboratorio es un SOC en pequeño)")
       + "<p>Un SOC es un equipo que <b>monitoriza, detecta, investiga y responde</b> continuamente a las amenazas. Objetivo: proteger sistemas, redes y datos de los incidentes. Sus funciones: monitorización 24/7, detección, respuesta a incidentes e inteligencia de amenazas.</p>"
       + g_soc()
       + tbl(["Tecnología", "Para qué", "En el laboratorio"], [
           ["<b>SIEM</b>", "Recoge y analiza logs de seguridad.", "Wazuh (también hace de XDR básico)."],
           ["<b>SOAR</b>", "Automatiza flujos de respuesta.", "TheHive para casos; automatización con Cortex o Shuffle."],
           ["<b>EDR</b>", "Detecta amenazas en equipos finales.", "Agente de Wazuh + Sysmon en win10."],
           ["<b>XDR</b>", "Correlaciona amenazas entre varias capas.", "Wazuh con Suricata y los agentes."],
       ])
       + "<h4>Alertas típicas</h4>"
       + tbl(["Alerta", "Qué indica", "Primera pregunta del analista"], [
           ["<b>Malware</b>", "Software sospechoso o malicioso.", "¿Qué proceso y desde dónde se ejecutó?"],
           ["<b>Fuerza bruta</b>", "Muchos inicios de sesión fallidos.", "¿Hubo después uno exitoso?"],
           ["<b>Acceso no autorizado</b>", "Inicio de sesión o acceso sospechoso.", "¿Es un usuario y horario habituales?"],
           ["<b>Escalada de privilegios</b>", "Aumento inesperado de permisos.", "¿Quién concedió el cambio y cuándo?"],
       ])
       + note("<b>Dos medidas que verás citadas:</b> <b>MTTD</b> (tiempo medio de detección) y <b>MTTR</b> (tiempo medio de respuesta). Un SOC mejora cuando ambas bajan; demasiadas falsas alarmas («fatiga de alertas») las empeoran.")
       + "<h4>Buenas prácticas</h4><ul><li>Registro y monitorización centralizados.</li><li>Priorizar las alertas por gravedad.</li><li>Mantener actualizadas las reglas de detección.</li>"
         "<li>Automatizar las tareas repetitivas.</li><li>Seguir procedimientos de respuesta documentados.</li></ul>")

# 11 · IR
bloque("ir", "11. Respuesta a incidentes", "El ciclo de vida, incidentes habituales, contención, erradicación, recuperación y buenas prácticas.",
       ud("Todo el módulo: UD1 preparación, UD2 detección, UD3 análisis y contención, UD4 erradicación y recuperación, UD5 notificación y lecciones")
       + "<p>La respuesta a incidentes (IR) es un proceso estructurado para <b>detectar, contener, investigar y recuperarse</b> de incidentes de ciberseguridad. Objetivo: minimizar el daño, restaurar la operación y evitar que se repita.</p>"
       + g_ir()
       + note("<b>Matiz sobre las fases:</b> aquí se muestran seis, que es la versión más didáctica. La guía NIST SP 800-61 (Rev. 2) las agrupa en <b>cuatro</b>: preparación, detección y análisis, "
              "<i>contención, erradicación y recuperación</i>, y actividad posterior. Es el mismo ciclo contado con otro nivel de detalle.")
       + tbl(["Incidente", "Qué es", "Primera medida"], [
           ["<b>Malware / ransomware</b>", "Software malicioso infecta o cifra sistemas.", "Aislar el equipo de la red (sin apagarlo)."],
           ["<b>Fuga de datos</b>", "Información sensible expuesta o robada.", "Determinar qué datos y a quién afectan; valorar la notificación."],
           ["<b>Phishing</b>", "Se engaña al usuario para que revele información.", "Cambiar credenciales, revocar sesiones, retirar el mensaje."],
           ["<b>DDoS</b>", "Exceso de tráfico que interrumpe los servicios.", "Filtrar el origen, contactar con el proveedor."],
       ])
       + tbl(["Fase", "Qué se hace", "Ejemplo"], [
           ["<b>Detección</b>", "Vigilar alertas del SIEM y EDR; analizar actividad y registros sospechosos.", "Alerta de Wazuh por fuerza bruta en srvweb."],
           ["<b>Contención</b>", "Aislar los sistemas afectados, bloquear IP maliciosas, deshabilitar cuentas comprometidas.", "Bloquear la IP del atacante en nftables."],
           ["<b>Erradicación</b>", "Eliminar malware y ficheros maliciosos, corregir la vulnerabilidad explotada, cerrar accesos no autorizados.", "Parchear y rotar credenciales."],
           ["<b>Recuperación</b>", "Restaurar desde copias limpias, validar el funcionamiento y vigilar si reaparece.", "Restaurar srvweb y monitorizar 72 h."],
           ["<b>Lecciones aprendidas</b>", "Documentar qué pasó, qué falló y qué se cambia.", "Informe y mejora del playbook."],
       ])
       + note("<b>Preservar antes de limpiar:</b> aislar es mejor que apagar, porque apagar destruye la memoria (RAM) y con ella parte de la evidencia. Primero se captura, luego se erradica.", warn=True)
       + "<h4>Buenas prácticas</h4><ul><li>Plan de respuesta documentado.</li><li>Roles y responsabilidades claros.</li><li>Conservar la evidencia digital.</li><li>Simulacros periódicos.</li><li>Documentar las lecciones tras cada incidente.</li></ul>")

# 12 · forense
bloque("forense", "12. Análisis forense y recuperación", "Tipos de forense, manejo de la evidencia, RTO/RPO, continuidad y recuperación.",
       ud("UD3 (análisis y evidencias), UD4 (recuperación y ciberresiliencia)")
       + "<p>La <b>informática forense</b> identifica, recopila, preserva y analiza evidencias digitales para entender qué pasó y cuál fue la causa.</p>"
       + tbl(["Tipo", "Qué examina"], [["<b>Forense de disco</b>", "Datos almacenados en dispositivos."], ["<b>Forense de memoria</b>", "Datos en RAM (procesos, conexiones, claves)."],
                                      ["<b>Forense de red</b>", "Tráfico y actividad de red (capturas PCAP)."], ["<b>Forense en la nube</b>", "Datos y evidencias alojados en la nube."]])
       + g_cadena()
       + note("<b>Orden de volatilidad:</b> se recoge primero lo que antes desaparece: <b>memoria → conexiones y procesos → disco → registros externos</b>. Lo volátil no espera.")
       + code("terminal · copia de la evidencia y su huella (siempre se trabaja sobre la copia)",
              "sudo dd if=/dev/sdb of=imagen.dd bs=4M conv=noerror,sync status=progress\nsha256sum imagen.dd > imagen.dd.sha256   # huella para la cadena de custodia\nsha256sum -c imagen.dd.sha256              # comprobar que no ha cambiado")
       + "<h4>Recuperación ante desastres (DR)</h4><p>Restaurar sistemas, aplicaciones y datos tras un ciberataque, fallo o desastre.</p>"
       + g_rto()
       + tbl(["", "Continuidad de negocio (BC)", "Recuperación ante desastres (DR)"], [
           ["<b>Objetivo</b>", "Mantener funcionando las operaciones esenciales.", "Restaurar los sistemas de TI afectados."],
           ["<b>Enfoque</b>", "Las funciones del negocio en conjunto.", "La tecnología y los datos."],
           ["<b>Se apoya en</b>", "Planes de continuidad y soluciones alternativas.", "Planes de recuperación y copias de seguridad."],
       ])
       + note("<b>Regla 3-2-1 de copias:</b> tres copias, en dos soportes distintos, una de ellas fuera de línea o en otro lugar. Una copia que nunca se ha restaurado es una copia que no se sabe si funciona: prueba la restauración.")
       + "<h4>Buenas prácticas</h4><ul><li>Preservar la evidencia original y la cadena de custodia.</li><li>Registrar las actividades y hallazgos de la investigación.</li>"
         "<li>Usar copias verificadas y seguras.</li><li>Probar los planes de recuperación con regularidad.</li><li>Vigilar los sistemas restaurados por si reaparece la amenaza.</li></ul>")

# 13 · GRC
bloque("grc", "13. Gobierno, riesgo y cumplimiento (GRC)", "Los tres pilares, el proceso de riesgos, marcos normativos y tipos de controles.",
       ud("UD1 (ENS, ISO 27001, CIS), UD5 (notificación y cumplimiento)")
       + "<p>GRC ayuda a las organizaciones a gestionar responsabilidades de ciberseguridad, reducir riesgos y cumplir requisitos legales y normativos. Objetivo: una organización <b>segura, responsable y conforme</b>.</p>"
       + g_grc() + "<h4>Proceso de gestión de riesgos</h4>" + g_riesgo()
       + note("<b>Riesgo = probabilidad × impacto.</b> Se trata de cuatro formas: <b>mitigar</b> (poner controles), <b>transferir</b> (un seguro o un proveedor), <b>aceptar</b> (con conocimiento y por escrito) o <b>evitar</b> (dejar de hacer la actividad).")
       + "<h4>Marcos y normas</h4>"
       + tbl(["Marco", "Para qué sirve", "Alcance"], [
           ["<b>ISO/IEC 27001</b>", "Sistema de gestión de seguridad de la información (SGSI).", "Internacional, certificable."],
           ["<b>NIST CSF</b> (2.0)", "Guía de gestión de riesgos de ciberseguridad.", "Internacional, voluntario."],
           ["<b>ENS</b> (RD 311/2022)", "Esquema Nacional de Seguridad.", "España, obligatorio en el sector público."],
           ["<b>RGPD</b> (GDPR)", "Protección de datos personales.", "Unión Europea."],
           ["<b>NIS2</b>", "Seguridad de redes y sistemas de sectores esenciales.", "Unión Europea."],
           ["<b>SOC 2</b>", "Informe de auditoría sobre controles de un proveedor de servicios.", "Estados Unidos; frecuente al contratar nube."],
       ])
       + "<h4>Tipos de controles</h4><p>Se clasifican por <b>naturaleza</b> (qué son) y por <b>función</b> (para qué sirven). Un mismo control tiene las dos etiquetas.</p>"
       + tbl(["Naturaleza", "Ejemplos"], [["<b>Administrativo</b>", "Políticas, formación y procedimientos."], ["<b>Técnico</b>", "Cortafuegos, cifrado, MFA, IDS."], ["<b>Físico</b>", "CCTV, tarjetas de acceso, cerraduras."]])
       + tbl(["Función", "Para qué sirve", "Ejemplo"], [["<b>Preventivo</b>", "Evita que ocurra el incidente.", "MFA, parches."], ["<b>Detectivo</b>", "Identifica actividad sospechosa.", "SIEM, CCTV."], ["<b>Correctivo</b>", "Arregla el problema y restaura la operación.", "Restaurar desde copia."]])
       + "<h4>Buenas prácticas</h4><ul><li>Mantener actualizadas las políticas de seguridad.</li><li>Evaluar riesgos con regularidad.</li><li>Cumplir los requisitos normativos aplicables.</li>"
         "<li>Formación y concienciación.</li><li>Auditorías y revisión de controles.</li><li>Plan de respuesta a incidentes vigente.</li></ul>")

# 14 · herramientas
bloque("herramientas", "14. Herramientas y comandos esenciales", "Qué herramienta responde a qué pregunta y los comandos de red equivalentes en Windows y Linux.",
       ud("Todo el módulo; el laboratorio usa la mayoría")
       + "<p>Las herramientas ayudan a monitorizar redes, detectar vulnerabilidades, investigar amenazas y proteger sistemas. Objetivo: <b>identificar debilidades y mejorar la protección</b>.</p>"
       + tbl(["Herramienta", "Responde a la pregunta…", "Coste", "En MP5021"], [
           ["<b>Nmap</b>", "¿Qué máquinas, puertos y servicios hay?", "Libre", "Reconocimiento del laboratorio."],
           ["<b>Wireshark</b> / tshark", "¿Qué circula por la red?", "Libre", "UD2, UD3: capturas PCAP."],
           ["<b>Burp Suite</b>, <b>OWASP ZAP</b>", "¿Qué fallos tiene esta aplicación web?", "ZAP libre; Burp con versión Community", "Pruebas contra srvweb."],
           ["<b>Metasploit</b>", "¿Se puede explotar este fallo (con autorización)?", "Libre", "Pruebas autorizadas en el laboratorio."],
           ["<b>Nessus</b> / <b>OpenVAS</b>", "¿Qué vulnerabilidades conocidas tiene?", "Nessus comercial; OpenVAS libre", "UD1, auditoría."],
           ["<b>Trivy</b>, <b>Nikto</b>", "¿Y esta imagen o este servidor web?", "Libres", "Contenedores y servidores web."],
           ["<b>Splunk</b>", "¿Qué dicen los logs?", "Comercial (versión gratuita limitada)", "UD2, alternativa al SIEM."],
           ["<b>Wazuh</b>", "¿Qué alertas de seguridad hay?", "Libre", "SIEM/XDR principal del módulo."],
           ["<b>Suricata</b>", "¿Hay tráfico de ataque en la red?", "Libre", "NIDS del segmento."],
           ["<b>VirusTotal</b>", "¿Este hash, URL o dominio es conocido como malicioso?", "Gratis con límites", "Solo hashes; nunca subir muestras con datos sensibles."],
       ])
       + "<h4>Comandos de red: Windows y su equivalente en Linux</h4>"
       + tbl(["Para…", "Windows", "Linux (Debian)"], [
           ["Probar conectividad", "<span class=\"mono\">ping</span>", "<span class=\"mono\">ping</span>"],
           ["Ver la configuración IP", "<span class=\"mono\">ipconfig</span>", "<span class=\"mono\">ip addr</span>"],
           ["Consultar DNS", "<span class=\"mono\">nslookup</span>", "<span class=\"mono\">dig</span> (o <span class=\"mono\">nslookup</span>)"],
           ["Ver conexiones y puertos", "<span class=\"mono\">netstat -ano</span>", "<span class=\"mono\">ss -tulpn</span>"],
       ])
       + code("kali · reconocimiento básico del laboratorio (red aislada, con autorización)",
              "ping -c2 172.21.10.30            # ¿responde srvweb?\nnmap -sV 172.21.10.30           # puertos abiertos y versión de cada servicio\nss -tulpn                       # (en la víctima) qué escucha en cada puerto")
       + note("<b>Regla de oro:</b> usar las herramientas de escaneo y ataque <b>solo en sistemas autorizados</b>. Mantener actualizadas las herramientas y sus firmas, revisar los hallazgos antes de actuar, proteger los registros y credenciales y documentar las vulnerabilidades y su corrección.", warn=True))

# 15 · glosario
gl = [("AAA", "Autenticación, autorización y registro", "IAM"), ("ABAC", "Control de acceso por atributos", "IAM"), ("APT", "Amenaza persistente avanzada", "Amenazas"),
      ("BC / DR", "Continuidad de negocio / Recuperación ante desastres", "Forense"), ("CSPM", "Gestión de la postura de seguridad en la nube", "Nube"),
      ("CSRF", "Falsificación de petición entre sitios", "Web"), ("DAC", "Control de acceso discrecional", "IAM"), ("DAST", "Pruebas dinámicas de seguridad de aplicaciones", "DevSecOps"),
      ("DDoS", "Denegación de servicio distribuida", "Amenazas"), ("EDR", "Detección y respuesta en el endpoint", "SOC"), ("ENS", "Esquema Nacional de Seguridad", "GRC"),
      ("GRC", "Gobierno, riesgo y cumplimiento", "GRC"), ("IAM", "Gestión de identidades y accesos", "IAM"), ("IDS / IPS", "Sistema de detección / prevención de intrusiones", "Red"),
      ("IoC", "Indicador de compromiso", "Detección"), ("MFA", "Autenticación multifactor", "IAM"), ("MITM", "Hombre en el medio", "Amenazas"),
      ("MTTD / MTTR", "Tiempo medio de detección / de respuesta", "SOC"), ("NIS2", "Directiva europea de seguridad de redes y sistemas", "GRC"),
      ("OWASP", "Proyecto abierto de seguridad de aplicaciones web", "Web"), ("RBAC", "Control de acceso basado en roles", "IAM"), ("RGPD", "Reglamento General de Protección de Datos", "GRC"),
      ("RPO", "Objetivo de punto de recuperación (datos que se pueden perder)", "Forense"), ("RTO", "Objetivo de tiempo de recuperación", "Forense"),
      ("SAST", "Análisis estático de seguridad del código", "DevSecOps"), ("SCA", "Análisis de composición de software (dependencias)", "DevSecOps"),
      ("SDLC", "Ciclo de vida de desarrollo de software", "Web"), ("SIEM", "Gestión de información y eventos de seguridad", "SOC"), ("SOAR", "Orquestación y automatización de la respuesta", "SOC"),
      ("SOC", "Centro de operaciones de seguridad", "SOC"), ("TLS", "Seguridad de la capa de transporte", "Red"), ("VAPT", "Evaluación de vulnerabilidades y pruebas de penetración", "Web"),
      ("XDR", "Detección y respuesta extendida", "SOC"), ("XSS", "Secuencias de comandos entre sitios", "Web"), ("Zero-day", "Vulnerabilidad desconocida por el fabricante", "Amenazas")]
bloque("glosario", "Glosario de siglas", "Las 35 siglas que más aparecen, con su significado.",
       tbl(["Sigla", "Significado", "Tema"], [[f"<b>{a}</b>", b, c] for a, b, c in gl]))

# 16 · repaso
qa = [("¿Qué diferencia hay entre amenaza, ataque e incidente?", "La amenaza es el peligro potencial; el ataque, el intento de explotar una debilidad; el incidente, cuando se compromete confidencialidad, integridad o disponibilidad."),
      ("¿Por qué dos contraseñas no son autenticación multifactor?", "Porque ambas son el mismo factor («algo que sabes»). MFA exige categorías distintas: saber, tener, ser."),
      ("¿Qué diferencia hay entre un IDS y un IPS?", "El IDS detecta y avisa; el IPS, además, bloquea el tráfico porque está en línea."),
      ("¿Cuál es la defensa de fondo contra la inyección SQL?", "Consultas parametrizadas, junto con validación de entradas y mínimo privilegio en la base de datos."),
      ("¿Un hash es cifrado?", "No. No se puede revertir; sirve para comprobar integridad y guardar contraseñas (con Argon2 o bcrypt, no con un hash rápido)."),
      ("En la nube, ¿qué es siempre responsabilidad del cliente?", "Los datos y la gestión de identidades y accesos, sea cual sea el modelo (IaaS, PaaS o SaaS)."),
      ("¿Qué es «shift left» en DevSecOps?", "Mover las comprobaciones de seguridad a las primeras etapas del desarrollo, donde corregir es más barato."),
      ("¿Por qué los IoC de comportamiento valen más que un hash?", "Porque el atacante cambia un hash o una IP con facilidad, pero le cuesta cambiar su forma de operar."),
      ("¿Por qué conviene aislar un equipo infectado en lugar de apagarlo?", "Porque apagar destruye la memoria volátil y con ella parte de la evidencia."),
      ("¿Qué miden el RTO y el RPO?", "El RTO, cuánto tiempo puede estar caído un servicio; el RPO, cuántos datos se pueden perder, medidos en tiempo."),
      ("¿Qué significa «riesgo = probabilidad × impacto» y cómo se trata?", "Se mide lo probable y lo grave de un suceso; se trata mitigando, transfiriendo, aceptando o evitando."),
      ("¿Cuándo se pueden usar nmap o Burp?", "Solo sobre sistemas propios o con autorización expresa, como el laboratorio aislado.")]
bloque("repaso", "Repaso rápido: 12 preguntas",
       "Autoevaluación: piensa la respuesta antes de abrirla.",
       "<p>Responde en voz alta y despliega la respuesta para comprobar.</p>"
       + "".join(f"<details class=\"nqa\"><summary>{i + 1}. {q}</summary><p>{a}</p></details>" for i, (q, a) in enumerate(qa)))

# ───────────────────────── salida ─────────────────────────
N = {
    "actualizado": "2026-12-02",
    "intro": "Apuntes de <b>fundamentos de ciberseguridad</b> condensados en 14 temas, con gráficos propios, tablas de repaso y su conexión con el laboratorio y las unidades del módulo.",
    "origen": "Basado en una colección de apuntes visuales de Instagram («Complete Cybersecurity Notes», frontlinesmedia); reorganizado, ampliado y con matices y gráficos propios.",
    "bloques": B,
}
(ROOT / "notas.json").write_text(json.dumps(N, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"notas.json: {len(B)} bloques, {sum(len(b['html']) for b in B)//1024} KB")
for a in AVISOS:
    print("AVISO", a)
