---
title: "Actividad 2.4 · Do caos á orde — resolución paso a paso (profesorado)"
modulo: "MP5021 Incidentes de Ciberseguridade · UD2 · CA2.5 (clasificación, valoración, documentación y seguimiento)"
duracion: "10 sesiones"
entorno: "labcyber · siem 172.21.10.10 (Wazuh + TheHive) · alertas generadas en la actividad 2.2"
---

# Actividad 2.4 · Do caos á orde

**Qué se hace, en una frase:** el alumnado convierte **alertas sueltas** y un **relato desordenado** en
**incidentes registrados**: los agrupa, los clasifica con la taxonomía de la 2.1, decide su criticidad, los da de
alta en TheHive (o en una hoja de registro) y hace el seguimiento inicial.

**Programación:** «Prácticas de clasificación, valoración e documentación de incidentes. Creación de rexistros
estandarizados e seguimento inicial de casos simulados». Productos: *rexistro estandarizado de incidentes* e
*informe de seguimento inicial con propostas de acción*.
(En el PDF de la programación esta actividad aparece con el CA2.4; por su texto le corresponde el **CA2.5**.)

| Fase | Qué se hace | Sesiones | Producto |
|---|---|---|---|
| 0 | Comprobar TheHive y tener alertas | 1 | — |
| 1 | Del relato desordenado a la ficha | 2 | Ficha del caso «correo de Rosa» |
| 2 | Exportar y leer las alertas de la 2.2 | 1 | `alertas_2_2.tsv` |
| 3 | Agrupar alertas en incidentes y clasificarlos | 2 | Tabla de incidentes |
| 4 | Valorar la criticidad | 1 | Criticidad justificada |
| 5 | Dar de alta los casos en TheHive | 2 | Casos con tareas y observables |
| 6 | Seguimiento inicial | 1 | **Informe de seguimiento** |
| 7 | Ampliación: Wazuh → TheHive automático | — | Alerta en TheHive |

> **Con poca RAM:** TheHive se sustituye por una **hoja de registro** con las mismas columnas (paso 1.3). El CA
> se cubre igual; la fase 5 se hace en la hoja.

---

# FASE 0 · Comprobaciones previas

## Paso 0.1 · ¿Hay alertas con las que trabajar?

```bash
# siem
sudo grep -c '"level":' /var/ossec/logs/alerts/alerts.json
sudo jq -r 'select(.rule.level>=5) | .rule.id' /var/ossec/logs/alerts/alerts.json | sort | uniq -c | sort -rn | head
```

**Debes ver:** reglas de la 2.2 (5710, 5763, 5715, 40112, 31103, 86601…). Si el fichero se ha rotado o está vacío,
repetir 2–3 ataques de la 2.2 (A2, A3 y A4 bastan) **anotando la hora**.

## Paso 0.2 · ¿Funciona TheHive?

```bash
# siem
curl -s -o /dev/null -w '%{http_code}\n' http://172.21.10.10:9000/
sudo docker ps --format '{{.Names}}\t{{.Status}}' 2>/dev/null | grep -i -E 'thehive|cassandra|elastic'
```

**Debes ver:** `200` y los contenedores `Up`. Si no, ver el apartado «TheHive: despliegue…» de la web, o pasar a
la hoja de registro.

Desde el equipo del aula hace falta un reenvío de puertos NAT para la interfaz web (p. ej. 9000 anfitrión → 9000
siem), igual que el 8443 del panel de Wazuh.

## Paso 0.3 · Cuenta de analista

En TheHive, como administrador: organización **TecnoMariña** → usuario `analista1` con perfil *analyst* →
*Set password* y *Create API key* (para la fase 5.3).

---

# FASE 1 · Del relato desordenado a la ficha

Un incidente casi nunca llega limpio: llega como un correo confuso de un usuario. Este es el punto de partida.

## Paso 1.1 · Repartir el relato

> **De:** Rosa Varela (administración)  
> **Asunto:** URGENTE no puedo trabajar
>
> Hola, desde esta mañana (o ayer por la tarde, no estoy segura) el ordenador va lentísimo y me salen ventanas raras. Ayer abrí un correo de "Soporte" que decía que tenía que revisar las nóminas, y le di a un enlace, pero no pasó nada. Bueno, creo que me pidió la contraseña y la puse. Esta mañana Xoán me dijo que le había llegado un correo mío que yo no mandé. Ah, y el antivirus ayer saltó una vez pero le di a cerrar. Mi equipo es el de la entrada, el que tiene la pegatina del Concello. No sé si es importante pero también me cambiaron la impresora el lunes. Por favor arregladlo ya que tengo que enviar las facturas hoy.

## Paso 1.2 · Separar hechos, suposiciones y ruido

Por parejas, subrayar con tres colores:

| Tipo | Ejemplos del relato |
|---|---|
| **Hecho comprobable** | Abrió un correo de «Soporte» sobre nóminas · siguió el enlace · Xoán recibió un correo de Rosa que ella no envió · el antivirus avisó ayer |
| **Dato dudoso** (hay que confirmarlo) | Hora de inicio («esta mañana o ayer») · «creo que puso la contraseña» · el equipo «de la entrada» (falta el nombre del equipo) |
| **Ruido** | La impresora del lunes · la urgencia de las facturas (afecta a la prioridad, no al análisis) |

## Paso 1.3 · Rellenar la ficha estandarizada

| Campo | Valor | De dónde sale |
|---|---|---|
| ID | `INC-2026-010` | Correlativo |
| Fecha/hora de notificación (UTC) | Hora del correo de Rosa | Cabecera del correo |
| Fecha/hora de inicio | **Pendiente de confirmar** (ayer tarde – hoy mañana) | Relato; confirmar con el registro del antivirus y del correo |
| Notificado por | Rosa Varela (administración) | Relato |
| Activo afectado | Equipo de administración de la entrada (**nombre pendiente**) · cuenta de correo de Rosa | Relato |
| Clasificación / tipo | **Fraude → phishing** (principal) · **Intrusión → compromiso de cuenta** (secundaria: su cuenta envía correos) | Taxonomía 2.1 |
| Descripción | Phishing sobre nóminas; probable robo de credenciales; la cuenta envía correos no autorizados; aviso del antivirus ignorado | Hechos del paso 1.2 |
| Impacto · urgencia · **criticidad** | Medio-alto · Alta · **Alta** | Matriz (fase 4) |
| Estado | Abierto | — |
| Responsable | Técnico de sistemas | — |
| Próximos pasos | Bloquear la cuenta y cambiar la contraseña · cerrar sesiones · revisar reglas de reenvío del buzón · aislar el equipo · revisar el registro del antivirus · avisar a quien recibió el correo | — |
| Evidencias | Correo original de phishing (con cabeceras), correo enviado a Xoán, registro del antivirus | Pedir a Rosa y a Xoán |

**Regla de oro:** cada campo apunta a su fuente. Lo que no tiene respaldo se escribe **«pendiente de
confirmar»**, nunca se inventa.

## Paso 1.4 · Control con IA (opcional)

Se le pasa el relato a la IA y se le pide la ficha. Se compara con la propia: la IA tiende a **rellenar** la hora
de inicio o el nombre del equipo **inventándolos**. Cada campo inventado que se detecte se anota: es la lección de
la capa IA de esta actividad.

---

# FASE 2 · Exportar y leer las alertas de la 2.2

## Paso 2.1 · Exportar a tabla (siem)

```bash
sudo jq -r 'select(.rule.level>=5) | [.timestamp, .agent.name, .rule.id, .rule.level, .rule.description, (.data.srcip // .data.src_ip // "-")] | @tsv' \
  /var/ossec/logs/alerts/alerts.json > ~/alertas_2_2.tsv
wc -l ~/alertas_2_2.tsv
column -t -s $'\t' ~/alertas_2_2.tsv | less -S
```

Si hay demasiadas, acotar a la ventana de los ataques: añadir `and .timestamp >= "2026-12-10T09:00"` dentro del
`select(...)`, con la fecha y hora de la sesión.

## Paso 2.2 · Resumen de un vistazo

```bash
cut -f3,5 ~/alertas_2_2.tsv | sort | uniq -c | sort -rn | head -20     # qué reglas
cut -f6 ~/alertas_2_2.tsv | sort | uniq -c | sort -rn                  # desde qué IP
```

**Debes ver:** casi todo desde 172.21.10.100 (kali) y algo desde 172.21.10.10 (administración legítima).

## Paso 2.3 · Lo mismo desde el panel

*Threat Hunting* → **Events** → rango de la sesión → filtro `rule.level >= 5` → **Export formatted** (CSV).

> **Semáforo de datos:** si se pasan alertas a una IA en la nube, solo las del laboratorio (IP privadas,
> nombres ficticios).

---

# FASE 3 · De alertas a incidentes

## Paso 3.1 · El criterio de agrupación

Varias alertas son **un mismo incidente** si comparten **origen, destino y ventana temporal**, y forman parte del
mismo objetivo del atacante. Un incidente por alerta es el error típico.

## Paso 3.2 · Ordenar por origen y tiempo

```bash
sort -t$'\t' -k6,6 -k1,1 ~/alertas_2_2.tsv | column -t -s $'\t' | less -S
```

Recorrer la lista y marcar dónde **cambia el objetivo** (de escanear a probar contraseñas, de SSH a la web…).

## Paso 3.3 · Tabla de incidentes (solución orientativa)

| Incidente | Alertas que agrupa | Clasificación (Guía Nacional) |
|---|---|---|
| INC-1 · Reconocimiento | Firmas `ET SCAN` y/o sid **1000100** (regla propia de la 2.2) | Obtención de información → escaneo |
| INC-2 · Compromiso de cuenta SSH | 5710, 5760 ×n, 5763, **5715**, **40112** | **Intrusión** → compromiso de cuenta sin privilegios (sin el 5715 sería *Intento de intrusión*) |
| INC-3 · Ataque web contra DVWA | 31101, 31151, 31103, 31105 y sid 1000101 | Intento de intrusión → explotación de vulnerabilidad |
| INC-4 · Ráfaga ICMP | sid **1000102** | Disponibilidad → DoS (intento) |
| *No es incidente* | 5715, 5402, 5902 desde 172.21.10.10 | Actividad de administración autorizada (se documenta como descartada) |

(Si el laboratorio tiene las reglas del aprovisionamiento, aparecerán también los sid 1000001 y 1000002 en INC-4 e INC-2.)

**Evidencia:** tabla con los IDs de alerta de cada incidente y la regla de agrupación aplicada.

---

# FASE 4 · Valorar la criticidad

## Paso 4.1 · La matriz

**Criticidad = impacto × urgencia**, decidida y firmada por el alumnado (la IA solo puede proponer):

| Impacto \ Urgencia | Baja | Media | Alta |
|---|---|---|---|
| **Alto** | Media | Alta | **Crítica** |
| **Medio** | Baja | Media | Alta |
| **Bajo** | Baja | Baja | Media |

- **Impacto:** qué activo y qué dimensión (C/I/D). Datos del ayuntamiento = alto.
- **Urgencia:** ¿sigue activo?, ¿puede extenderse? Un acceso correcto tras fuerza bruta = alta.

## Paso 4.2 · Justificar cada incidente en una línea

| Incidente | Impacto | Urgencia | Criticidad | Justificación |
|---|---|---|---|---|
| INC-1 | Bajo | Media | Baja | Solo reconocimiento, sin acceso |
| INC-2 | Alto | Alta | **Crítica** | Acceso real a un servidor con servicio al ayuntamiento |
| INC-3 | Medio | Media | Media | Intentos rechazados (códigos 4xx); comprobar si alguno devolvió 200 |
| INC-4 | Bajo | Baja | Baja | Volumen pequeño, servicio no afectado |
| Caso de Rosa | Medio-alto | Alta | Alta | Cuenta comprometida que ya envía correos |

**SLA orientativo** (tiempo hasta la contención): crítica 1 h · alta 4 h · media 24 h · baja 72 h.

Referencia oficial: la Guía Nacional define la **peligrosidad** por tipo de incidente y el **impacto** por
consecuencias. Se usará para notificar en la UD5.

---

# FASE 5 · Casos en TheHive

## Paso 5.1 · Crear el caso a mano (INC-2)

1. Entrar como `analista1` → **+ Create Case** → *Empty case*.
2. Rellenar:
   - **Title:** `INC-2: compromiso de cuenta SSH en srvweb`
   - **Severity:** *Critical* · **TLP:** *Amber* · **PAP:** *Amber*
   - **Tags:** `ssh`, `fuerza-bruta`, `T1110`, `T1078`
   - **Description:** hechos con los IDs de alerta (no suposiciones).
3. **Confirm**.

**Debes ver:** el caso en la lista con número y estado *New*.

## Paso 5.2 · Tareas y observables

Dentro del caso:

- Pestaña **Tasks → + Add task**: «Contener (bloquear IP)», «Erradicar (cambiar contraseña y cerrar sesiones)»,
  «Analizar `auth.log` y `last`», «Notificar al responsable». Asignar cada tarea a alguien.
- Pestaña **Observables → + Add observable**:
  - `ip` · `172.21.10.100` · marcar **IOC** · mensaje «Origen de la fuerza bruta».
  - `hostname` · `srvweb`.
  - `other` · usuario `empleado`.
- En cada tarea, **Add log** para anotar qué se hizo y cuándo (UTC).

## Paso 5.3 · El resto de casos por API (más rápido)

```bash
# siem · API key de analista1 (paso 0.3)
KEY='PEGAR_AQUI_LA_API_KEY'
TH=http://172.21.10.10:9000

# 1) crear el caso
curl -s -X POST $TH/api/v1/case -H "Authorization: Bearer $KEY" -H 'Content-Type: application/json' \
  -d '{"title":"INC-3: ataque web contra DVWA en srvweb",
       "description":"31103 (SQLi) y 31105 (XSS) desde 172.21.10.100; códigos HTTP a revisar",
       "severity":2, "tlp":2, "pap":2, "tags":["web","sqli","T1190"]}' | jq '{_id,number,title}'

# 2) con el _id devuelto, añadir observable y tarea
CASE='~PEGAR_ID'
curl -s -X POST $TH/api/v1/case/$CASE/observable -H "Authorization: Bearer $KEY" -H 'Content-Type: application/json' \
  -d '{"dataType":"ip","data":"172.21.10.100","ioc":true,"tlp":2,"message":"Origen del ataque web"}' | jq '.[0]._id'
curl -s -X POST $TH/api/v1/case/$CASE/task -H "Authorization: Bearer $KEY" -H 'Content-Type: application/json' \
  -d '{"title":"Revisar si alguna petición maliciosa devolvió 200"}' | jq '{_id,title}'
```

Valores: `severity` 1 baja · 2 media · 3 alta · 4 crítica. `tlp` 0 clear · 1 green · 2 amber · 3 red.

**Debes ver:** cada orden devuelve un `_id`. En la interfaz aparecen los casos con sus observables y tareas.

## Paso 5.4 · Sin TheHive

La hoja de registro del paso 1.3, con una fila por incidente y dos pestañas más: *Tareas* (incidente, tarea,
responsable, estado, fecha) y *Observables* (incidente, tipo, valor, IOC sí/no).

---

# FASE 6 · Seguimiento inicial (entregable)

## Paso 6.1 · Cronología de acciones por incidente

Ejemplo INC-2:

| Hora (UTC) | Acción | Quién |
|---|---|---|
| 10:12 | Detección (5763 + 40112) | Wazuh |
| 10:20 | Caso abierto en TheHive, criticidad crítica | Analista N1 |
| 10:35 | IP 172.21.10.100 bloqueada en srvweb | Sistemas |
| 10:50 | Contraseña de `empleado` cambiada; sesiones cerradas | Sistemas |
| Pendiente | Revisar `.bash_history` y `last -i` de `empleado` | Analista N2 |

Comandos de las acciones (en srvweb):

```bash
sudo nft add table inet filtro 2>/dev/null
sudo nft add chain inet filtro entrada '{ type filter hook input priority 0; }' 2>/dev/null
sudo nft add rule inet filtro entrada ip saddr 172.21.10.100 drop      # contener
sudo passwd empleado                                                   # erradicar
sudo pkill -KILL -u empleado                                           # cerrar sesiones
last -i empleado | head ; sudo cat /home/empleado/.bash_history        # analizar
```

**Al acabar:** quitar el bloqueo para no romper las siguientes prácticas (`sudo nft delete table inet filtro`).

## Paso 6.2 · Informe de seguimiento

Por incidente: estado, responsable, acciones hechas, próximos pasos con fecha y **SLA cumplido sí/no**. Cierre con
tres propuestas de acción para TecnoMariña (p. ej. MFA en SSH, alerta por acceso desde origen no autorizado,
formación en phishing).

---

# FASE 7 · Ampliación · Wazuh → TheHive automático

Integración `custom-w2thive` (script de la web) con dos bloques `<integration>`: nivel ≥ 10, o grupo `suricata`.

```bash
# siem
sudo tail -f /var/ossec/logs/integrations.log
# en kali: repetir el ataque A3 de la 2.2 (fuerza bruta que acierta)
```

**Debes ver:** la alerta en **Alerts** de TheHive → *Create case from alert*. Es la introducción al SOAR: la
herramienta abre el caso, pero **la criticidad la sigue decidiendo una persona**.

---

# Lista de cotejo (CA2.5 · TO 20 %)

| Ítem | Sí / No |
|---|---|
| Separa hechos, datos dudosos y ruido en el relato | |
| Ficha completa, con «pendiente de confirmar» donde no hay respaldo | |
| Exporta las alertas y resume por regla y por origen | |
| Agrupa alertas en incidentes con criterio (origen, destino, tiempo, objetivo) | |
| Descarta y documenta la actividad legítima | |
| Clasificación coherente con la taxonomía de la 2.1 | |
| Criticidad con impacto y urgencia justificados | |
| Casos con tareas, responsables y observables (o hoja equivalente) | |
| Seguimiento con cronología, próximos pasos y SLA | |
| Detecta campos inventados por la IA (si la usa) | |

# Problemas frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| `alerts.json` vacío o sin la 2.2 | Rotación diaria del fichero | Buscar en `/var/ossec/logs/alerts/AAAA/Mes/` o repetir 2–3 ataques |
| `jq: command not found` | No instalado | `sudo apt install -y jq` (con el proxy del centro) |
| TheHive no responde | Contenedores parados o poca RAM | `docker ps`; si no hay RAM, usar la hoja de registro |
| No se abre TheHive desde el equipo del aula | Falta el reenvío de puertos | Reenvío NAT 9000 → 9000 en la VM del siem |
| La API devuelve 401 | API key incorrecta o de otro usuario | Regenerarla en el perfil de `analista1` |
| Un caso por cada alerta | No se aplica el criterio de agrupación | Fase 3 |
| Criticidad «alta» en todo | No se distingue impacto de urgencia | Matriz y justificación en una línea (fase 4) |

# Referencias

- [TheHive · documentación](https://docs.strangebee.com)
- [Wazuh · integración con TheHive](https://wazuh.com/blog/using-wazuh-and-thehive-for-threat-protection-and-incident-response/)
