#!/usr/bin/env python3
"""Genera contenidos/prometheus_practica.html (sección de UD2) y la inserta en las webs.

Uso:  python3 gen_prometheus_practica.py
Reutiliza las funciones de dibujo de gen_notas.py (sin ejecutar su contenido).
"""
import subprocess
from html import escape as E
from pathlib import Path

ROOT = Path(__file__).resolve().parent
src = (ROOT / "gen_notas.py").read_text(encoding="utf-8")
ns = {"__file__": str(ROOT / "gen_notas.py")}
exec(compile(src.split("# ───────────────────────── contenido")[0], "gen_notas_utils", "exec"), ns)
flow, fig = ns["flow"], ns["fig"]

PRE = ('<pre style="background:var(--surface-2);border:1px solid var(--border);border-radius:8px;'
       'padding:10px 12px;overflow-x:auto;font-size:12.5px;line-height:1.45"><code>{}</code></pre>')


def pre(t):
    return PRE.format(E(t.strip("\n")))


def tbl(head, rows):
    h = "".join(f"<th>{x}</th>" for x in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tbl-wrap"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


def c(x):
    return f"<code>{E(x)}</code>"


def note(t, warn=False):
    return f'<div class="note {"warn" if warn else ""}"><div>{t}</div></div>'


pasos = [("¿Está caído?", ["up == 0", "en Prometheus"], "k3"), ("Leer el error", ["Status →", "Target health"], "k2"),
         ("Probar a mano", ["curl -I", "desde el siem"], "k1"), ("El servicio", ["systemctl y", "journalctl"], "k4"),
         ("Arreglar", ["y comprobar", "up == 1"], "k5")]
figura = fig(flow(pasos, 5, title="Orden para investigar un objetivo caído"),
             "Se va de fuera hacia dentro: primero lo que dice Prometheus, después la red y por último el servicio.")

H = []
H.append("<p>Las dos secciones anteriores montan Prometheus y Grafana y enseñan a investigar con ellos. Esta completa lo que suele "
         "fallar en la práctica: <b>por qué un objetivo aparece caído</b>, <b>cómo se leen las métricas sin equivocarse</b>, "
         "<b>qué panel merece la pena</b> y <b>cómo dejar la configuración reproducible</b>.</p>")

H.append("<h4>1) «Prometheus está en marcha» no es «el objetivo se está recogiendo»</h4>")
H.append("<p>Que la web de Prometheus (9090) abra solo dice que Prometheus funciona. Cada objetivo tiene su propia métrica "
         "<code>up</code>: vale <b>1</b> si la última recogida salió bien y <b>0</b> si falló. Hay tres fallos que se parecen y se arreglan distinto:</p>")
H.append(tbl(["Fallo", "Qué se ve", "Causa típica", "Arreglo"], [
    ["<b>Objetivo caído</b>", c("up == 0") + " y un error en <i>Target health</i>", "Servicio parado, puerto equivocado o cortafuegos", "Arrancar el servicio, corregir el puerto o abrirlo"],
    ["<b>Métrica ausente</b>", c("up == 1") + " pero la consulta no devuelve la serie", "El exportador no publica esa métrica", "Mirar " + c("/metrics") + " y usar el nombre correcto"],
    ["<b>Objetivo sin configurar</b>", "No aparece en <i>Targets</i>; " + c("absent(up{job=\"nodos\"})") + " da 1", "Falta en " + c("prometheus.yml") + " o no se recargó", "Añadirlo y reiniciar el contenedor"],
]))
H.append(figura)
H.append("<p>Práctica corta (solo en el laboratorio): parad el exportador de srvweb a propósito y seguid el orden de la figura.</p>")
H.append(pre("""# en srvweb
sudo systemctl stop prometheus-node-exporter

# en el siem, pasados 30 s:  consulta  up{job="nodos"}  →  0
curl -sI http://172.21.10.30:9100/metrics     # sin respuesta
docker compose logs prometheus --tail 20       # (en /opt/metricas)

# en srvweb
sudo systemctl status prometheus-node-exporter
sudo systemctl start prometheus-node-exporter  # y comprobar que up vuelve a 1"""))
H.append(tbl(["Mensaje en <i>Target health</i>", "Qué suele significar"], [
    [c("connection refused"), "La máquina responde pero <b>nadie escucha</b> en ese puerto: servicio parado o puerto mal escrito."],
    [c("context deadline exceeded"), "<b>No hay respuesta a tiempo</b>: cortafuegos que descarta, ruta rota o servicio bloqueado."],
    [c("server returned HTTP status 500"), "El exportador contesta, pero falla por dentro: mirar sus registros."],
]))
H.append(note("<b>Un objetivo caído también es una pista de seguridad.</b> Un exportador que se detiene justo antes de un ataque puede ser un intento de "
              "no dejar rastro. Conviene una alerta sobre " + c("up == 0") + " y revisar quién paró el servicio (" + c("journalctl -u prometheus-node-exporter") + ")."))

H.append("<h4>2) Leer las métricas sin equivocarse</h4>")
H.append(tbl(["Tipo", "Cómo se comporta", "Cómo se consulta", "Ejemplo"], [
    ["<b>Contador</b> (<i>counter</i>)", "Solo sube; vuelve a 0 al reiniciar el proceso o la máquina", c("rate()") + " o " + c("increase()"), c("node_cpu_seconds_total")],
    ["<b>Indicador</b> (<i>gauge</i>)", "Sube y baja: es el valor de ahora", "Se lee tal cual", c("node_memory_MemAvailable_bytes")],
    ["<b>Histograma</b>", "Cuenta peticiones por tramos de duración", c("histogram_quantile()") + " sobre " + c("rate(..._bucket)"), c("..._duration_seconds_bucket")],
]))
H.append("<p><b>Ejemplo con números inventados.</b> En la CPU de srvweb, el contador de tiempo inactivo (<i>idle</i>) marca 1000,0 s a las 10:00:00 y 1045,0 s "
         "a las 10:01:00. Ha crecido 45 s en 60 s: la CPU estuvo ociosa el 75 % del tiempo, así que <b>se usó el 25 %</b>. "
         "El valor suelto (1045) no significa nada; lo que importa es <b>cuánto crece</b>. Es lo que hace " + c("rate()") + ".</p>")
H.append(tbl(["Modo de CPU", "Qué mide", "Si sube mucho…"], [
    [c("user"), "Programas de usuarios (aplicaciones)", "Una aplicación o un minero consume CPU"],
    [c("system"), "El núcleo (E/S, red)", "Mucho tráfico o muchos accesos a disco"],
    [c("idle"), "CPU sin trabajo", "Es lo normal; si baja, se satura"],
    [c("iowait"), "Esperando disco o red", "El disco es el cuello de botella, aunque la CPU parezca libre"],
    [c("steal"), "Tiempo que otra máquina virtual ha tomado", "El anfitrión está sobrecargado"],
]))
H.append("<p><b>Memoria y disco: «libre» no es «disponible».</b> Linux usa la memoria sobrante como caché y la devuelve cuando hace falta, "
         "por eso se mira " + c("MemAvailable") + " y no " + c("MemFree") + ". Con el disco pasa algo parecido: " + c("node_filesystem_free_bytes") +
         " incluye el espacio reservado a root (en ext4 suele ser un 5 % por defecto) y " + c("node_filesystem_avail_bytes") +
         " es lo que pueden usar los usuarios y las aplicaciones. Un disco con 12 GB «libres» y 7 GB «disponibles» (de 100) está al 93 % para una aplicación, no al 88 %. "
         "Una máquina también puede ir mal con la <b>CPU baja</b>: memoria agotada, disco lleno o esperas de disco.</p>")
H.append(tbl(["Qué se quiere saber", "PromQL"], [
    ["Las 3 máquinas con más CPU", c("topk(3, 100 - avg by (instance) (rate(node_cpu_seconds_total{mode=\"idle\"}[5m])) * 100)")],
    ["Discos por encima del 85 %", c("100 * (1 - node_filesystem_avail_bytes{fstype!~\"tmpfs|overlay\"} / node_filesystem_size_bytes{fstype!~\"tmpfs|overlay\"}) > 85")],
    ["Solo las máquinas del rol víctima", c("up{rol=\"victima\"}")],
]))
H.append(tbl(["Selector", "Significa", "Ejemplo"], [
    [c("="), "Igual", c("up{job=\"nodos\"}")], [c("!="), "Distinto", c("node_cpu_seconds_total{mode!=\"idle\"}")],
    [c("=~"), "Coincide con la expresión regular (completa)", c("up{equipo=~\"srv.*\"}")], [c("!~"), "No coincide", c("up{equipo!~\"kali.*\"}")],
]))

H.append("<h4>3) Un panel que responde preguntas: «Salud de un servidor Linux»</h4>")
H.append("<p>Un panel bueno no enseña todo: contesta cinco preguntas operativas. Cada panel lleva su <b>unidad</b> (en Grafana, <i>Standard options → Unit</i>), un rango corto y una leyenda legible.</p>")
H.append(tbl(["Panel", "Consulta", "Unidad", "Tipo", "Pregunta que responde"], [
    ["CPU", c("100 - avg by (instance) (rate(node_cpu_seconds_total{mode=\"idle\"}[5m])) * 100"), "%", "Serie temporal", "¿Hay presión de CPU?"],
    ["Memoria disponible", c("node_memory_MemAvailable_bytes"), "bytes (IEC)", "Estadística", "¿Queda memoria utilizable?"],
    ["Disco /", c("100 * (1 - node_filesystem_avail_bytes{mountpoint=\"/\"} / node_filesystem_size_bytes{mountpoint=\"/\"})"), "%", "Indicador (<i>gauge</i>)", "¿Está cerca de llenarse?"],
    ["Red recibida", c("rate(node_network_receive_bytes_total{device!=\"lo\"}[5m])"), "bytes/s", "Serie temporal", "¿Hay tráfico inusual?"],
    ["Objetivos", c("up"), "0/1", "Línea de estado", "¿Se están recogiendo los datos?"],
]))
H.append("<p><b>Rango</b>: últimos 15 minutos o 1 hora para vigilar un incidente; rangos de días esconden lo que pasa ahora. "
         "<b>Leyenda</b>: etiquetas <code>instance</code> o <code>mountpoint</code> en vez de nombres automáticos largos. "
         "<b>Evitar</b>: paneles sin pregunta, bytes sin convertir, rangos larguísimos y paneles bonitos que no sirven para decidir.</p>")

H.append("<h4>4) Vigilar la aplicación, no solo el servidor</h4>")
H.append("<p>Un servidor sano no garantiza una aplicación sana: puede tener CPU y memoria de sobra y devolver errores 500 o tardar segundos. "
         "En el laboratorio, <b>OWASP Juice Shop</b> (contenedor de srvweb) publica métricas en el camino habitual " + c("/metrics") +
         ", así que se puede recoger como un objetivo más. El puerto es el que publique el contenedor (por defecto 3000): comprobadlo con " + c("docker ps") + " en srvweb.</p>")
H.append(pre("""# añadir a /opt/metricas/prometheus.yml (y reiniciar: docker compose restart prometheus)
  - job_name: "juice"
    static_configs:
      - targets: ["172.21.10.30:3000"]      # el puerto que publique el contenedor
        labels: {equipo: "srvweb", rol: "victima"}

# ¿qué métricas hay? (desde el siem)
curl -s http://172.21.10.30:3000/metrics | grep '^# HELP' | head -20"""))
H.append("<p>Las métricas de aplicación tienen nombres propios: <b>no se copian de una lámina</b>, se leen de <code>/metrics</code>. Se busca una de peticiones (contador) y otra de duración (histograma). Con ellas, tres preguntas:</p>")
H.append(tbl(["Pregunta", "Forma de la consulta (sustituid el nombre real)"], [
    ["¿Cuántas peticiones por segundo?", c("rate(<peticiones_total>[1m])")],
    ["¿Qué proporción falla (5xx)?", c("100 * sum(rate(<peticiones_total>{status=~\"5..\"}[1m])) / sum(rate(<peticiones_total>[1m]))")],
    ["¿Qué tarda el 95 % de las peticiones?", c("histogram_quantile(0.95, sum(rate(<duracion_bucket>[1m])) by (le))")],
]))
H.append("<p><b>Media y cola.</b> Imaginad 100 peticiones: 90 tardan 50 ms y 10 tardan 2 000 ms. La media sale en <b>245 ms</b> y parece aceptable, "
         "pero el percentil 95 es de <b>2 000 ms</b>: una de cada diez personas espera dos segundos. Por eso se vigila p95 o p99. "
         "(Con histogramas el percentil es una estimación entre los tramos definidos.)</p>")
H.append(pre("""# SOLO en labcyber, desde kali y contra srvweb: tráfico de prueba controlado
sudo apt install apache2-utils               # si falta
ab -n 2000 -c 10 http://172.21.10.30:3000/   # 2000 peticiones, 10 a la vez
# mientras tanto, en Grafana: tasa de peticiones, % de errores y p95 (rango 15 min)"""))
H.append("<p>Rellenad una tabla <b>antes / durante / después</b> con peticiones por segundo, errores, media y p95, y una conclusión de dos líneas. "
         "Si el SIEM no dijo nada y Grafana sí, escribid qué ha visto cada herramienta (idea de la sección anterior).</p>")

H.append("<h4>5) Configuración reproducible: paneles como código</h4>")
H.append("<p>Un panel hecho a mano se pierde si se reconstruye la máquina, no se puede revisar y es distinto en cada instalación. "
         "Grafana carga datos y paneles desde ficheros, y esos ficheros se guardan en Git. El <i>compose</i> de la sección anterior ya monta "
         "<code>./grafana/provisioning</code>; solo falta el proveedor de paneles y el JSON del panel.</p>")
H.append(pre("""/opt/metricas/
  compose.yaml
  prometheus.yml
  grafana/provisioning/
    datasources/prometheus.yml        # ya creado (url: http://prometheus:9090)
    dashboards/
      proveedor.yml                   # dónde están los paneles
      salud-linux.json                # el panel exportado"""))
H.append(pre("""# grafana/provisioning/dashboards/proveedor.yml
apiVersion: 1
providers:
  - name: "Salud Linux"
    orgId: 1
    folder: "Infraestructura"
    type: file
    disableDeletion: false
    allowUiUpdates: false             # el panel solo cambia editando el fichero
    updateIntervalSeconds: 30
    options:
      path: /etc/grafana/provisioning/dashboards"""))
H.append("<p>Para obtener el JSON, se construye el panel en la interfaz y se usa la opción de <i>exportar como JSON</i> del panel (el nombre exacto del menú cambia entre versiones). "
         "Se guarda como <code>salud-linux.json</code> y se reinicia Grafana. Con <code>allowUiUpdates: false</code> la interfaz no guarda cambios de ese panel: se edita el fichero.</p>")
H.append(pre("""# prueba de reproducibilidad (SOLO en el laboratorio, tras exportar el panel)
cd /opt/metricas
docker compose down -v      # ¡borra los volúmenes: métricas y datos de Grafana!
docker compose up -d
# Grafana (:3000): ¿existe el origen de datos Prometheus? ¿está cargado «Salud Linux»?"""))
H.append(note("<b>Cuidado con <code>down -v</code>:</b> destruye los datos guardados. Es una prueba de laboratorio; en un sistema real se hace copia antes.", warn=True))

H.append("<h4>6) Seguridad de lo que se acaba de montar</h4>")
H.append("<ul><li><b>El cortafuegos no protege lo que Docker publica.</b> Docker añade sus propias reglas y el tráfico a un puerto publicado se desvía antes de llegar a las reglas de <code>ufw</code>; "
         "una regla «permitir desde 127.0.0.1» tampoco restringe nada. Por eso el <i>compose</i> ata cada puerto a una IP concreta (<code>\"172.21.10.10:9090:9090\"</code>), "
         "no a todas las interfaces.</li>"
         "<li><b>Contraseña de Grafana</b> cambiada desde el principio (variable de entorno), no <code>admin/admin</code>.</li>"
         "<li><b>El archivo <code>.yml</code> no lleva la clave</b>: va en <code>.env</code>, fuera de Git.</li>"
         "<li>El <i>compose</i> actual no necesita la línea <code>version:</code>: Docker Compose la ignora y avisa de que está obsoleta.</li></ul>")

H.append("<h4>Ejercicio: mini-informe de salud</h4>")
H.append("<ol><li>Parad el exportador de srvweb, anotad cuánto tarda en aparecer <code>up == 0</code> y el mensaje de <i>Target health</i>. Restauradlo.</li>"
         "<li>Con las consultas de la sección 2, anotad CPU, memoria disponible y disco de srvweb en reposo.</li>"
         "<li>Lanzad el tráfico de prueba de la sección 4 y completad la tabla antes/durante/después.</li>"
         "<li>Exportad vuestro panel y comprobad con <code>down -v</code> / <code>up -d</code> que reaparece solo.</li>"
         "<li>Escribid 5 líneas: qué se vio en Grafana, qué vio el SIEM y qué control añadiríais (alerta, regla, límite).</li></ol>")
H.append("<p>Dónde ampliar: <a href=\"https://grafana.com/docs/grafana/latest/administration/provisioning/\" target=\"_blank\" rel=\"noopener\">Provision Grafana</a>, "
         "<a href=\"https://docs.docker.com/engine/network/packet-filtering-firewalls/\" target=\"_blank\" rel=\"noopener\">Docker y cortafuegos</a> y la "
         "<a href=\"https://pwning.owasp-juice.shop/companion-guide/latest/part4/monitoring.html\" target=\"_blank\" rel=\"noopener\">guía de monitorización de Juice Shop</a>.</p>")

html = "".join(H)
out = ROOT / "contenidos" / "prometheus_practica.html"
out.parent.mkdir(exist_ok=True)
out.write_text(html, encoding="utf-8")
print(f"{out}: {len(html)//1024} KB")
TITULO = "Ampliación · Prometheus y Grafana en la práctica: objetivos, contadores y paneles que responden preguntas"
TRAS = "Ampliación · Investigar con métricas e IA: método evidencia-primero"
for idx in [ROOT / "index.html", ROOT.parent / "ciber_cdm_ic_apuntes" / "index.html"]:
    subprocess.run(["python3", str(ROOT / "insertar_seccion.py"), str(idx), "ud2", TITULO, str(out), TRAS], check=True)
print("avisos de dibujo:", ns["AVISOS"])
