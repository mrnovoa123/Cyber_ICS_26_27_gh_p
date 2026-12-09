---
title: "Actividad 2.3 · Detectives con OSINT — resolución paso a paso (profesorado)"
modulo: "MP5021 Incidentes de Ciberseguridade · UD2 · CA2.4 (OSINT)"
duracion: "10 sesiones"
entorno: "Equipos del aula con Internet (por el proxy del centro) + kali con un adaptador NAT temporal. Ampliación en labcyber."
alcance: "Solo la identidad ficticia sembrada por el docente. Nada sobre personas ni empresas reales (RGPD)."
---

# Actividad 2.3 · Detectives con OSINT

**Qué se hace, en una frase:** el alumnado investiga en fuentes abiertas la huella de **TecnoMariña S.L.**
(ficticia) y de una empleada ficticia, **Lucía Pena**, correlaciona lo que encuentra y entrega un informe que
separa lo **probado** de lo **supuesto**. En la ampliación, la credencial filtrada se usa como alerta temprana en
Wazuh.

**Programación:** «Taller práctico de investigación en fontes abertas (OSINT). O alumnado aprende a rastrexar
información en buscadores, redes sociais e rexistros públicos. Realízase unha investigación guiada sobre un caso
ficticio». Productos: *informe de investigación OSINT* y *lista de fontes utilizadas e análise dos datos*.
(En el PDF de la programación esta actividad aparece con el CA2.3; por su texto le corresponde el **CA2.4**.)

| Fase | Qué se hace | Sesiones | Producto |
|---|---|---|---|
| 0 | El docente siembra la identidad ficticia | Antes del curso | Microsite, PDF, repo |
| 1 | Alcance firmado y preparación del equipo | 1 | Hoja de alcance |
| 2 | Plan de investigación (con IA) | 1 | Plan por fases |
| 3 | Dominio, web y buscadores | 2 | Hallazgos H1… |
| 4 | Documentos y metadatos | 1 | Hallazgos |
| 5 | Repositorios y filtraciones | 1 | Hallazgos |
| 6 | Correlación (SpiderFoot, Maltego) | 2 | Grafo |
| 7 | Informe | 1 | **Informe OSINT** |
| 8 | Ampliación: la filtración como alerta en Wazuh | 1 | Capturas |

> **Alcance, antes de nada.** Objetivo único: lo sembrado por el docente (dominio, perfiles, documentos).
> Prohibido: personas reales, empresas reales, iniciar sesión con credenciales encontradas fuera del
> laboratorio, interactuar con perfiles (seguir, escribir). Si alguien se sale del alcance: se para, se borra lo
> recopilado y se comenta en clase.

---

# FASE 0 · Preparación del docente (una vez por curso)

El OSINT necesita algo que encontrar. Todo queda bajo vuestro control y con nombres inventados.

## Paso 0.1 · Crear el microsite de TecnoMariña

1. Crear en GitHub una cuenta **solo para el curso** (no la personal) y un repositorio público
   `tecnomarina-lab.github.io` (el nombre debe coincidir con la cuenta para que GitHub Pages lo publique en la raíz).
2. Subir estas páginas:

   | Página | Contenido sembrado |
   |---|---|
   | `index.html` | Presentación de la empresa, «damos servicio al Concello» |
   | `equipo.html` | 4–5 personas con nombre, cargo y correo `nombre.apellido@tecnomarina.local` (Lucía Pena, responsable de administración) |
   | `sobre-lucia.html` | Perfil «personal» de Lucía: aficiones (vela en Marín), su perra *Marina*, año de nacimiento → pistas de contraseña |
   | `robots.txt` | `Disallow: /intranet-antigua/` |
   | `intranet-antigua/index.html` | Organigrama antiguo (desactualizado a propósito: pone a Lucía como «responsable de TI») |
   | `docs/memoria-2026.pdf` | PDF con metadatos controlados (paso 0.2) |

3. *Settings → Pages → Deploy from a branch → main*.

**Debes ver:** el sitio en `https://tecnomarina-lab.github.io` a los pocos minutos.

> Los buscadores pueden tardar **semanas** en indexar un sitio nuevo, o no indexarlo nunca. Publicadlo con
> antelación y, si los *dorks* no devuelven nada, es un hallazgo más («no indexado») y se sigue navegando directamente.

## Paso 0.2 · Preparar el PDF con metadatos

```bash
# en cualquier Linux con exiftool (kali lo trae)
exiftool -Author="lpena" -Creator="Microsoft Word" -Title="Memoria TecnoMariña 2026" memoria-2026.pdf
exiftool memoria-2026.pdf | grep -Ei 'author|creator|title|create date'
```

**Debes ver:** `Author : lpena`, `Creator : Microsoft Word` y el título.

## Paso 0.3 · Dejar la credencial en el historial del repo

```bash
git clone https://github.com/<cuenta-del-curso>/tecnomarina-lab.github.io && cd tecnomarina-lab.github.io
printf '<?php\n$db_user="lpena";\n$db_pass="Marina2026!";\n' > config.php
git add config.php && git commit -m "config inicial"
git rm config.php && git commit -m "quitar config"     # el secreto sigue en el historial
git push
```

## Paso 0.4 · Crear la usuaria en srvweb (para la ampliación)

```bash
# srvweb (docente)
sudo useradd -m -s /bin/bash lpena && echo 'lpena:Marina2026!' | sudo chpasswd
```

---

# FASE 1 · Alcance y preparación del equipo

## Paso 1.1 · Firmar el alcance

Cada pareja copia y firma (nombre y fecha) en la primera página del informe:

> Objetivo autorizado: tecnomarina-lab.github.io, sus páginas, documentos y el repositorio público asociado, y la persona ficticia Lucía Pena. Técnicas: solo pasivas (consultar, descargar lo público). Prohibido: personas o empresas reales, autenticarse con credenciales encontradas fuera de labcyber, interactuar con perfiles. Cualquier hallazgo fuera del alcance se descarta y se comunica al docente.

## Paso 1.2 · Dar salida a Internet a kali (solo durante esta actividad)

kali vive en la red aislada `labcyber`. Para el OSINT necesita Internet:

1. Apagar kali → *Configuración → Red → Adaptador 2* → **NAT** (nunca puente, por la normativa del centro).
2. Arrancar kali y comprobar:

   ```bash
   ip -4 addr          # una IP 10.0.x.x en la interfaz NAT
   export http_proxy=http://192.168.0.11:3128 https_proxy=http://192.168.0.11:3128   # proxy del centro
   curl -sI https://tecnomarina-lab.github.io | head -1
   ```

**Debes ver:** `HTTP/2 200`. Si no hay respuesta, revisa el proxy. Alternativa: hacer las fases 3–5 desde el
navegador del equipo del aula y usar kali solo para `exiftool` y `git`.

**Al acabar la actividad:** quitar el adaptador NAT de kali.

## Paso 1.3 · Carpeta de trabajo y registro de evidencias

```bash
mkdir -p ~/osint/{web,docs,repo,capturas} && cd ~/osint
echo "hora_utc;fase;fuente;accion;resultado" > registro.csv
```

Cada consulta relevante se apunta en `registro.csv` con la hora UTC (`date -u +%FT%TZ`). Es lo que da valor al
informe: **un hallazgo sin fuente ni hora no cuenta**.

---

# FASE 2 · Plan de investigación

## Paso 2.1 · Pedir el plan a la IA (sin datos reales)

```text
Soy analista y tengo autorización para una investigación OSINT pasiva sobre una empresa
ficticia (dominio tecnomarina-lab.github.io) y una empleada ficticia. Propón un plan por fases:
qué buscar, en qué fuente, en qué orden y qué hallazgo justifica pasar a la fase siguiente.
Solo técnicas pasivas.
```

## Paso 2.2 · Ajustar el plan

Revisar el plan de la IA y tachar lo que no cumple el alcance (p. ej. «escaneo de puertos» no es pasivo).
Plan esperado: dominio y subdominios → personas y cargos → correos y patrón → documentos y metadatos →
repositorios y filtraciones → correlación → conclusiones con nivel de confianza.

**Evidencia:** plan original de la IA + plan ajustado con lo tachado y por qué.

---

# FASE 3 · Dominio, web y buscadores

## Paso 3.1 · DNS y registro del dominio

```bash
dig +short tecnomarina-lab.github.io
whois github.io | head -20
```

**Debes ver:** IP de GitHub Pages y un *whois* de GitHub, no de TecnoMariña. **Hallazgo de límite:** en un
servicio de alojamiento compartido el *whois* no identifica al propietario. Se anota como tal.

## Paso 3.2 · Ficheros que los administradores olvidan

```bash
curl -s https://tecnomarina-lab.github.io/robots.txt
curl -s https://tecnomarina-lab.github.io/sitemap.xml | head
curl -s https://tecnomarina-lab.github.io/intranet-antigua/ | sed 's/<[^>]*>//g' | grep -v '^\s*$' | head -30
```

**Debes ver:** `Disallow: /intranet-antigua/` y, al seguirlo, el organigrama antiguo. Lección: `robots.txt` no
protege nada; **anuncia** lo que se quería esconder.

## Paso 3.3 · Recorrer la web y guardar copia

```bash
cd ~/osint/web
wget -r -l2 -k -p -e robots=off https://tecnomarina-lab.github.io/
```

Abrir `equipo.html`: anotar nombres, cargos y el **patrón de correo** (`nombre.apellido@tecnomarina.local`).

## Paso 3.4 · Buscadores (*dorks*)

```text
site:tecnomarina-lab.github.io
site:tecnomarina-lab.github.io filetype:pdf
"tecnomarina" "@tecnomarina"
"Lucía Pena" "TecnoMariña"
```

Si no hay resultados: anotar «no indexado» y la fecha. No es un fallo de la práctica.

## Paso 3.5 · theHarvester (automatizar lo anterior)

```bash
theHarvester -d tecnomarina-lab.github.io -b duckduckgo,crtsh,bing -l 200
```

Depende de fuentes externas que cambian: si una no responde, anotarlo y seguir. En un subdominio de
`github.io` casi no saldrá nada (el certificado es comodín de GitHub): **también es un resultado**.

**Evidencia de la fase:** H1 (patrón de correo), H2 (personas y cargos), H3 (página olvidada), con captura y hora.

---

# FASE 4 · Documentos y metadatos

## Paso 4.1 · Descargar los documentos públicos

```bash
cd ~/osint/docs
wget -r -l2 -nd -A pdf,docx,xlsx https://tecnomarina-lab.github.io/
ls -l
```

## Paso 4.2 · Leer los metadatos

```bash
exiftool * | grep -Ei 'file name|author|creator|producer|last modified by|create date'
```

**Debes ver:** `Author : lpena`. Se cruza con `equipo.html`: **lpena = Lucía Pena**, y además revela el formato
de los usuarios internos (inicial + apellido).

## Paso 4.3 · Calcular el hash del documento (custodia)

```bash
sha256sum * | tee ~/osint/docs/HASHES.txt
```

---

# FASE 5 · Repositorios y filtraciones

## Paso 5.1 · Clonar el repositorio público

```bash
cd ~/osint/repo
git clone https://github.com/<cuenta-del-curso>/tecnomarina-lab.github.io && cd tecnomarina-lab.github.io
git log --oneline | head
```

## Paso 5.2 · Buscar secretos en el historial

```bash
git log -p | grep -nEi 'pass(word)?|user|secret|token|db_' | head
git log --all --oneline -- config.php            # commits que tocaron config.php
git show <commit-de-config-inicial>:config.php
```

**Debes ver:** `$db_user="lpena"; $db_pass="Marina2026!";`. Lección: **borrar en un commit nuevo no borra el
historial**. La medida correcta es rotar la credencial **y** reescribir el historial.

## Paso 5.3 · No probar la credencial

La credencial se anota como hallazgo **no comprobado**. Probarla fuera del laboratorio sería acceso no autorizado.
Solo se prueba en la fase 8, contra srvweb.

---

# FASE 6 · Correlación

## Paso 6.1 · SpiderFoot (pasivo)

```bash
spiderfoot -l 127.0.0.1:5001
```

Abrir `http://127.0.0.1:5001` en kali → **New Scan** → objetivo `tecnomarina-lab.github.io` → *Use case*:
**Passive** → *Run Scan Now*. Al terminar: *Browse* → *Export* → CSV.

## Paso 6.2 · Grafo (Maltego CE o draw.io)

Con Maltego CE (cuenta gratuita): entidades *Domain* → *Person* → *Email address* → *Document*. Lo que las
transformadas no encuentren, se enlaza a mano. Si no hay cuenta de Maltego, el mismo grafo en draw.io.

Grafo esperado:

```text
tecnomarina-lab.github.io ──► equipo.html ──► Lucía Pena ──► lucia.pena@tecnomarina.local
        │                                        ▲
        ├──► memoria-2026.pdf ── Author: lpena ──┘
        ├──► robots.txt ──► /intranet-antigua/ ──► «responsable de TI» (dato antiguo)
        └──► repo ──► config.php (historial) ──► lpena / Marina2026!
```

---

# FASE 7 · Informe OSINT (entregable)

## Paso 7.1 · Estructura

1. **Alcance y autorización** (firmado, paso 1.1).
2. **Metodología**: plan ajustado y herramientas.
3. **Hallazgos**, cada uno con fuente, fecha y hora, evidencia y **nivel de confianza**:

   | # | Hallazgo | Fuente | Evidencia | Confianza |
   |---|---|---|---|---|
   | H1 | Patrón de correo `nombre.apellido@tecnomarina.local` | `equipo.html` | captura | Alta (varios ejemplos) |
   | H2 | Usuario interno `lpena` | Metadatos del PDF | `exiftool` + hash | Alta |
   | H3 | Credencial `lpena / Marina2026!` | Historial del repo | `git show` | Alta (existe); **no comprobada** |
   | H4 | «Lucía es la responsable de TI» | Intranet antigua | captura | **Media**: página antigua, contradice `equipo.html` |
   | H5 | Pistas de contraseña (perra *Marina*, vela) | `sobre-lucia.html` | captura | Media |

4. **Conclusiones que NO se sostienen** con la evidencia. Ejemplos: «Lucía es la administradora del servidor»
   (solo lo dice una página antigua), «la credencial funciona en el correo» (no se ha comprobado).
5. **Riesgos para TecnoMariña y medidas**:
   - Limpiar metadatos antes de publicar: `exiftool -all= *.pdf`.
   - Rotar la credencial y reescribir el historial (`git filter-repo`).
   - Retirar páginas olvidadas; no usar `robots.txt` para esconder.
   - Formación sobre exposición personal en redes (enlaza con la UD1).
6. **Lista de fuentes** completa (con `registro.csv` como anexo).

## Paso 7.2 · Revisión con la IA (opcional)

Pedirle a la IA que actúe de responsable que recibe el informe y señale **afirmaciones sin evidencia**. Lo que
señale se corrige o se baja de nivel de confianza. Nunca se le pasan datos reales.

---

# FASE 8 · Ampliación · La filtración como alerta temprana en Wazuh

La credencial se prueba **solo contra el laboratorio**, simulando lo que haría un atacante.

## Paso 8.1 · Volver al laboratorio

Quitar el adaptador NAT de kali (o desconectarlo) para que vuelva a estar solo en `labcyber`.

## Paso 8.2 · Comprobar que srvweb registra los SSH

```bash
# srvweb
ls -l /var/log/auth.log                                 # si no existe: rsyslog o journald (guion 2.2, paso 0.5)
sudo sshd -T | grep -i passwordauthentication           # debe ser yes durante la práctica
```

## Paso 8.3 · Acceder con la credencial filtrada

```bash
# kali
date -u +%FT%TZ
ssh lpena@172.21.10.30        # contraseña Marina2026!
exit
```

## Paso 8.4 · Buscar el rastro

```bash
# srvweb
sudo grep 'Accepted password for lpena' /var/log/auth.log | tail -2
# siem
sudo grep -A4 'lpena' /var/ossec/logs/alerts/alerts.log | grep -E 'Rule:|Src IP' | tail
```

Panel: `rule.id: 5715 and data.dstuser: "lpena"`.

**Debes ver:** una sola alerta **5715** (nivel 3), sin ninguna de fuerza bruta antes. Con la regla propia de la
2.2 (100200, acceso desde origen no autorizado) sube a nivel 10.

**Conclusión para el informe:** una filtración que nadie vigila termina en un acceso **válido** que no dispara
las alertas de fuerza bruta. Medidas: vigilar filtraciones de la propia organización, MFA, alerta por acceso
desde orígenes no habituales.

---

# Lista de cotejo (CA2.4 · TO 20 %)

| Ítem | Sí / No |
|---|---|
| Alcance firmado antes de empezar | |
| Plan de la IA revisado, con lo descartado y por qué | |
| `registro.csv` con hora UTC de cada consulta relevante | |
| Encuentra el patrón de correo, el usuario `lpena` y la página olvidada | |
| Encuentra la credencial en el historial y **no** la prueba fuera del laboratorio | |
| Cada hallazgo con fuente, evidencia y nivel de confianza | |
| Apartado de conclusiones que no se sostienen | |
| Medidas concretas para TecnoMariña | |
| Grafo de correlación legible | |
| Ninguna búsqueda sobre personas o empresas reales | |

# Problemas frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| kali no tiene Internet | Está solo en `labcyber` | Adaptador NAT temporal + proxy del centro (paso 1.2) |
| `curl` o `wget` se quedan colgados | Falta el proxy | `export http_proxy=… https_proxy=…` (paso 1.2) |
| Los *dorks* no devuelven nada | Sitio no indexado | Anotarlo como hallazgo y navegar directamente |
| theHarvester casi vacío | Subdominio de `github.io` con certificado comodín | Es un límite de la fuente: se anota |
| `exiftool` no muestra el autor | PDF regenerado sin metadatos | Revisar el paso 0.2 |
| `git log -p` no muestra el secreto | Se clonó con `--depth 1` | Clonar completo, sin `--depth` |
| El SSH de la fase 8 no aparece en Wazuh | srvweb sin `auth.log` | rsyslog o journald (guion 2.2) |
| Alguien busca a una persona real | Fuera del alcance | Parar, borrar lo recopilado, comentarlo en clase |

# Referencias

- [ExifTool](https://exiftool.org)
- [theHarvester](https://github.com/laramies/theHarvester)
- [SpiderFoot](https://github.com/smicallef/spiderfoot)
- [OSINT Framework](https://osintframework.com)
