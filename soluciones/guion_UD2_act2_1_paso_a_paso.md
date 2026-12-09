---
title: "Actividad 2.1 · Cartografiando as ameazas — resolución paso a paso (profesorado)"
modulo: "MP5021 Incidentes de Ciberseguridade · UD2 · CA2.1"
duracion: "9 sesiones"
tareas: "Tarea 2.1 (Otras taxonomías) · Tarea 2.2 (Taxonomía para la organización)"
entorno: "Sin laboratorio: trabajo documental en el aula. Navegador (MITRE ATT&CK Navigator) y draw.io."
---

# Actividad 2.1 · Cartografiando as ameazas

**Qué se hace, en una frase:** el alumnado aprende a **clasificar** incidentes con la taxonomía oficial,
la **compara** con otras, construye **la suya** para TecnoMariña y lo resume todo en un **mural** con los
ataques del laboratorio mapeados en MITRE ATT&CK.

**Programación (CA2.1):** «Introdución á taxonomía dos incidentes. O alumnado clasifica diferentes tipos de
incidentes (malware, phishing, DDoS, insiders, etc.), analiza casos reais e crea un mural colaborativo cos tipos
de ameazas máis frecuentes». Productos: *mural ou mapa conceptual das ameazas* y *resumo escrito das
características de cada tipo de incidente*.

| Fase | Qué se hace | Sesiones | Producto |
|---|---|---|---|
| 0 | Preparación del docente | — | Casos impresos, plantillas |
| 1 | Taxonomía propia **sin IA** (borrador) | 1 | Borrador v0 |
| 2 | Conocer la taxonomía oficial y clasificar casos | 2 | Hoja de clasificación |
| 3 | Comparar con otras taxonomías | 2 | **Tarea 2.1** |
| 4 | Taxonomía de TecnoMariña a dos niveles | 2 | **Tarea 2.2** |
| 5 | Mural de amenazas + capas de ATT&CK Navigator | 1 | Mural |
| 6 | Crítica con IA y cierre | 1 | Tabla de objeciones + versión final |

> **Orden fijo de la capa de IA: producir → contrastar → decidir.** La taxonomía propia se hace primero sin
> IA (fase 1) y se entrega también esa versión. Si la IA va antes, el alumnado *reconoce* categorías en lugar
> de *clasificar*, que es justo lo que se evalúa.

---

# FASE 0 · Preparación del docente

## Paso 0.1 · Comprobar la versión de las referencias

1. Abrir la **Guía Nacional de Notificación y Gestión de Ciberincidentes** en la web de INCIBE-CERT o de
   CCN-CERT y anotar la edición. Los nombres de los tipos pueden cambiar ligeramente entre ediciones.
2. Abrir <https://attack.mitre.org> y anotar la versión de ATT&CK (en 2026, **v19**: 15 tácticas Enterprise;
   *Defense Evasion* se dividió en **Stealth (TA0005)** y **Defense Impairment (TA0112)**).
3. Abrir <https://mitre-attack.github.io/attack-navigator/> y comprobar que carga la misma versión.

**Debes tener:** edición de la guía y versión de ATT&CK anotadas en la pizarra o en el aula virtual. Cualquier
entrega se corrige contra esas versiones.

## Paso 0.2 · Preparar la tarjeta de casos

Imprimir o publicar los **12 casos** del paso 2.3 (sin la solución). Conviene que sean de TecnoMariña y del
laboratorio: el alumnado los reconocerá en la 2.2 y la 2.5.

## Paso 0.3 · Preparar las plantillas

- Tabla de comparación (Tarea 2.1, paso 3.3).
- Plantilla de taxonomía a dos niveles (Tarea 2.2, paso 4.2).
- Plantilla del mural en draw.io (paso 5.4): crear un diagrama vacío con tres zonas: *Taxonomía*,
  *Mapa ATT&CK* e *Impacto C/I/D*.

---

# FASE 1 · Taxonomía propia sin IA (borrador v0)

## Paso 1.1 · Lluvia de incidentes (15 min)

Por parejas, cada una escribe en pósits (o en una hoja compartida) **todos los incidentes** que se le ocurran
que podrían pasarle a TecnoMariña (30 empleados, da servicio a un ayuntamiento). Mínimo 15.

**Pista si se atascan:** pensar en las personas (engaño, error, mala fe), en los equipos (virus, robo, avería),
en la red (ataques, caídas) y en el edificio (acceso, fuego, corte de luz).

## Paso 1.2 · Agrupar (20 min)

Agrupar los pósits en **5–8 montones** y poner nombre a cada montón. Esos nombres son las **categorías**; los
pósits de dentro, los **tipos**.

## Paso 1.3 · Guardar el borrador v0

Foto o copia de la agrupación con fecha. **Se entrega** con la Tarea 2.2 para ver la evolución.

**Evidencia:** borrador v0 con al menos 5 categorías y 15 incidentes.

---

# FASE 2 · La taxonomía oficial y la clasificación de casos

## Paso 2.1 · Explicar la taxonomía de referencia

La referencia en España es la de la **Guía Nacional de Notificación y Gestión de Ciberincidentes** (la usan
INCIBE-CERT y CCN-CERT; deriva de la *Reference Security Incident Taxonomy* de ENISA / eCSIRT.net). Tiene dos
niveles: **clasificación** y **tipo de incidente**.

| Clasificación | Tipos (resumen) |
|---|---|
| Contenido abusivo | Spam · delito de odio · contenido sexual o violento inadecuado |
| Contenido dañino | Sistema infectado · servidor C&C · distribución de malware · configuración de malware |
| Obtención de información | Escaneo de red · análisis de paquetes (*sniffing*) · ingeniería social |
| Intento de intrusión | Explotación de vulnerabilidad conocida · intento de acceso con credenciales · ataque desconocido |
| Intrusión | Compromiso de cuenta con privilegios · sin privilegios · compromiso de aplicaciones · robo |
| Disponibilidad | DoS · DDoS · mala configuración · sabotaje · interrupción |
| Compromiso de la información | Acceso no autorizado · modificación no autorizada · pérdida de datos |
| Fraude | Uso no autorizado de recursos · derechos de autor · suplantación · phishing |
| Vulnerable | Criptografía débil · amplificador DDoS · servicio expuesto · revelación de información · sistema vulnerable |
| Otros | Otros · APT · ciberterrorismo · daños a infraestructuras críticas |

## Paso 2.2 · Enseñar el método de clasificación (con un caso en la pizarra)

Para cada caso, en este orden:

1. **¿Qué ha pasado de verdad?** (hechos, no suposiciones).
2. **¿Tuvo éxito?** Si solo se intentó → *Intento de intrusión* u *Obtención de información*. Si entró →
   *Intrusión*.
3. **Clasificación principal**: la que describe el hecho central.
4. **Clasificación secundaria**: el impacto que añade (p. ej. *Disponibilidad* en un ransomware).
5. **Táctica y técnica ATT&CK** del paso del atacante.

Ejemplo resuelto en voz alta: «500 intentos SSH fallidos y un login correcto»:
1. Fuerza bruta + acceso. 2. Sí tuvo éxito. 3. **Intrusión → compromiso de cuenta sin privilegios**.
4. Antes del acceso era *Intento de intrusión → acceso con credenciales*. 5. T1110 Brute Force + T1078 Valid
Accounts.

## Paso 2.3 · Clasificar los 12 casos (por parejas, 40 min)

| # | Caso | Clasificación → tipo (principal) | Secundaria | ATT&CK |
|---|---|---|---|---|
| 1 | Correo que suplanta al banco y pide credenciales | Fraude → phishing | — | T1566 Phishing |
| 2 | `nmap -sS` desde una IP desconocida contra el servidor web | Obtención de información → escaneo | — | T1595 / T1046 |
| 3 | 500 intentos SSH fallidos en 2 minutos | Intento de intrusión → acceso con credenciales | — | T1110 |
| 4 | Login SSH correcto tras la fuerza bruta | Intrusión → compromiso de cuenta sin privilegios | — | T1078 |
| 5 | Ficheros del servidor cifrados con nota de rescate | Contenido dañino → sistema infectado | Disponibilidad | T1486 |
| 6 | Web caída por inundación SYN | Disponibilidad → DoS | — | T1498 |
| 7 | Portátil robado sin cifrar | Intrusión → robo | Compromiso de la información | — (físico) |
| 8 | Empleado que descarga el padrón municipal sin necesidad | Compromiso de la información → acceso no autorizado | — | T1005 / T1078 |
| 9 | Certificado caducado que deja la web sin servicio | Disponibilidad → mala configuración | — | — |
| 10 | Inyección SQL en el formulario de citas | Intento de intrusión → explotación de vulnerabilidad | Compromiso de la información si extrae datos | T1190 |
| 11 | Llamada de un falso técnico pidiendo la contraseña | Obtención de información → ingeniería social | Fraude | T1598 Phishing for Information |
| 12 | Servidor web con un Apache sin parchear expuesto | Vulnerable → sistema vulnerable | — | — |

**Puntos de discusión que deben salir:**
- Un incidente puede tocar **varias categorías**: se clasifica por la principal y se anota la secundaria.
- El 3 y el 4 son **el mismo ataque en dos momentos**: la clasificación cambia cuando hay éxito.
- El 9 no lo provoca un atacante y **sí es un incidente** (afecta a la disponibilidad).
- El 12 no es un ataque: es una **situación vulnerable** que se notifica igualmente.

**Evidencia:** hoja con los 12 casos clasificados y justificados en una línea cada uno.

## Paso 2.4 · Resumen escrito por tipo (producto de la programación)

Cada pareja redacta, para las **6 categorías más frecuentes**, una ficha corta: qué es, cómo se reconoce, un
ejemplo y qué dimensión C/I/D afecta. Se reutiliza en el mural.

---

# FASE 3 · Tarea 2.1 · Otras taxonomías

**Enunciado:** buscar otras taxonomías o catálogos de incidentes y compararlos con la de referencia.

## Paso 3.1 · Elegir al menos dos taxonomías

| Taxonomía | Quién | Qué la caracteriza |
|---|---|---|
| RSIT (eCSIRT.net mkVI) | ENISA / comunidad CSIRT | Origen de la Guía Nacional; casi idénticas |
| VERIS | Verizon (base del DBIR) | Clasifica por **acciones** (hacking, malware, social, misuse, physical, error, environmental) y actores, activos y atributos (modelo A4) |
| NIST SP 800-61 | NIST | Gestión de incidentes; la rev. 2 clasificaba por **vector de ataque**; la rev. 3 (2025) se alinea con el CSF 2.0 |
| MITRE ATT&CK (v19) | MITRE | No clasifica incidentes sino **técnicas del atacante** (táctica → técnica → subtécnica) |
| CCN-STIC 817 | CCN-CERT | Gestión de ciberincidentes en el ENS; misma clasificación que la Guía Nacional y añade peligrosidad e impacto |

## Paso 3.2 · Leer cada una buscando cuatro cosas

Para cada taxonomía, anotar: **qué clasifica** (el incidente, la acción o la técnica), **cuántos niveles** tiene,
**para qué se usa** y **qué deja fuera** (errores humanos, desastres, seguridad física…).

## Paso 3.3 · Rellenar la tabla de comparación

| Criterio | Guía Nacional | VERIS | ATT&CK |
|---|---|---|---|
| Unidad que clasifica | El incidente | La acción del incidente | La técnica del atacante |
| Niveles | 2 | Varios (acción → variedad) | Táctica → técnica → subtécnica |
| ¿Incluye errores humanos y desastres? | Parcial («Otros», mala configuración) | Sí (error, environmental) | No |
| ¿Incluye seguridad física? | Robo | Physical | No |
| ¿Sirve para notificar a un CSIRT español? | Sí (obligatoria) | No | No |
| Uso típico | Notificación y estadísticas | Estadística y análisis de brechas | Detección, *threat hunting*, mapeo de defensas |

## Paso 3.4 · El caso que encaja mal

Cada pareja busca **un incidente que encaje mal** en una taxonomía y bien en otra, y lo explica.

Ejemplo modelo: un error de configuración que deja expuesta una base de datos. En VERIS es *error* (cómodo);
en la Guía Nacional queda entre *Vulnerable* y *Compromiso de la información* (hay que decidir); en ATT&CK no
aparece porque no hay atacante.

## Paso 3.5 · Entregar la Tarea 2.1 (PDF)

Estructura: taxonomías elegidas con su fuente · tabla comparativa · caso que encaja mal · conclusión (para qué
usaría cada una TecnoMariña).

---

# FASE 4 · Tarea 2.2 · Taxonomía para TecnoMariña

**Enunciado:** por parejas, taxonomía adaptada a los incidentes posibles de TecnoMariña, a dos niveles
(categoría → tipo), con un ejemplo de cada tipo.

## Paso 4.1 · Partir del borrador v0

Revisar el borrador de la fase 1 con lo aprendido: fusionar categorías que se solapan, separar las que
mezclan cosas, añadir lo que faltaba (normalmente: seguridad física, error humano y factor interno).

## Paso 4.2 · Rellenar la plantilla

| Categoría (nivel 1) | Tipo (nivel 2) | Ejemplo en TecnoMariña | Equivale en la Guía Nacional a… | C/I/D |
|---|---|---|---|---|

Reglas: **dos niveles reales**, **un ejemplo plausible por tipo**, y **la equivalencia oficial** en cada fila
(hará falta para notificar en la UD5).

## Paso 4.3 · Comprobar la cobertura mínima

Marcar que aparecen al menos: contenido malicioso · intrusión / acceso · disponibilidad · compromiso de la
información · fraude · obtención de información. Y además: seguridad física y factor interno.

## Paso 4.4 · Solución modelo (resumida)

| Categoría | Tipo | Ejemplo en TecnoMariña | Guía Nacional |
|---|---|---|---|
| **Fraude e ingeniería social** | Phishing de credenciales | «Verifica tu acceso al portal del ayuntamiento» | Fraude → phishing |
| | Fraude del CEO / factura falsa | Cambio urgente de la cuenta bancaria de un proveedor | Fraude → suplantación |
| **Malware** | Ransomware | Cifrado del servidor de ficheros compartidos | Contenido dañino → sistema infectado |
| | Robo de información (*stealer*) | Contraseñas del navegador del comercial exfiltradas | Contenido dañino → sistema infectado |
| **Acceso no autorizado** | Fuerza bruta / credenciales robadas | Intentos SSH masivos contra srvweb | Intento de intrusión / Intrusión |
| | Abuso de privilegios interno | Descarga del padrón municipal sin necesidad | Compromiso de la información → acceso no autorizado |
| **Ataque a aplicaciones web** | Inyección (SQLi, XSS) | SQLi en el formulario de citas | Intento de intrusión → explotación |
| | Defacement | Página de inicio modificada | Intrusión → compromiso de aplicaciones |
| **Disponibilidad** | DoS / saturación | Inundación SYN contra la web de citas | Disponibilidad → DoS |
| | Fallo o mala configuración | Certificado caducado | Disponibilidad → mala configuración |
| **Fuga o pérdida de datos** | Exfiltración | Base de datos enviada a un servidor externo | Compromiso de la información |
| | Pérdida o robo de soporte | Pendrive con datos de vecinos extraviado | Compromiso de la información → pérdida |
| **Reconocimiento** | Escaneo de red | `nmap` desde una IP desconocida | Obtención de información → escaneo |
| | OSINT sobre la plantilla | Recopilación de correos y cargos en redes | Obtención de información → ingeniería social |
| **Seguridad física** | Acceso físico no autorizado | Entrada al CPD con una tarjeta ajena | Intrusión / Otros |
| | Daño o sabotaje | Corte del suministro eléctrico del rack | Disponibilidad → sabotaje |

**Evidencia:** PDF con borrador v0, taxonomía final y equivalencias.

---

# FASE 5 · Mural de amenazas y ATT&CK Navigator

## Paso 5.1 · Crear la capa de ataques del laboratorio

1. Abrir <https://mitre-attack.github.io/attack-navigator/>.
2. **Create New Layer → Enterprise** (versión v19 o posterior: si aparecen 14 tácticas con *Defense Evasion*,
   la capa es antigua).
3. Pulsar la lupa (*search & multiselect*), buscar la técnica por ID, marcarla y pulsar **select**.
4. Con la técnica seleccionada, icono del cubo de pintura (*background color*) → rojo; icono *scoring* → 1.
5. Repetir con cada técnica:

   | Ataque del laboratorio (2.2 y 2.5) | Técnica |
   |---|---|
   | `nmap -sS` | T1595 Active Scanning / T1046 Network Service Discovery |
   | `hydra` contra SSH | T1110.001 Password Guessing |
   | Login con la credencial obtenida | T1078 Valid Accounts |
   | SQLi en DVWA | T1190 Exploit Public-Facing Application |
   | PowerShell codificado (2.5) | T1059.001 PowerShell |
   | Phishing (2.5) | T1566 Phishing |
   | Exfiltración por HTTP (2.5) | T1048 Exfiltration Over Alternative Protocol |
   | `hping3` (ráfaga ICMP) | T1498 Network Denial of Service |

6. Renombrar la capa (pestaña, *layer name*): `TecnoMariña · ataques del laboratorio`.

**Debes ver:** 8 técnicas en rojo repartidas por *Reconnaissance*, *Initial Access*, *Execution*, *Credential
Access*, *Discovery*, *Exfiltration* e *Impact*.

## Paso 5.2 · Capa de cobertura (ampliación, enlaza con la 2.2)

Nueva capa con lo que el laboratorio **detecta**: verde = Wazuh/Suricata alertan, amarillo = queda en el log
sin alerta, gris = sin visibilidad.

| Técnica | Color orientativo | Por qué |
|---|---|---|
| T1595 / T1046 | Verde (con la regla 1000100 de la 2.2) | Suricata con regla de escaneo |
| T1110.001 | Verde | Wazuh 5710/5712/5763 |
| T1078 | **Amarillo** | Solo 5715 (nivel 3), salvo la regla propia 100200/100210 |
| T1190 | Verde | Wazuh 31103/31105 y firmas web |
| T1059.001 | Verde | Sysmon EID 1 en Wazuh |
| T1048 | **Gris** | Hasta añadir la regla de Suricata 1000030 (2.5) |
| T1498 | Verde (con la regla 1000102 de la 2.2) | Sin esa regla, gris |

Lección: **las técnicas en amarillo y gris son las reglas que faltan**.

## Paso 5.3 · Exportar

*Layer controls* → icono de descarga → **SVG** (para el mural) y **JSON** (para poder volver a abrirla).

## Paso 5.4 · Montar el mural en draw.io

1. <https://app.diagrams.net> → plantilla del paso 0.3.
2. Zona *Taxonomía*: las categorías de la Tarea 2.2 como cajas, con sus tipos dentro.
3. Zona *Mapa ATT&CK*: insertar el SVG exportado.
4. Zona *Impacto*: cada categoría con una etiqueta **C**, **I** o **D** (puede tener varias).
5. Flechas de cada ataque del laboratorio a su categoría y a su técnica.

**Evidencia:** mural exportado a PDF o PNG.

---

# FASE 6 · Crítica con IA y cierre

## Paso 6.1 · Pedir la crítica, no la solución

Prompt orientativo (se pega la taxonomía final, sin datos reales):

```text
Actúa como analista de un CSIRT. Esta es la taxonomía de incidentes que hemos diseñado para una
empresa ficticia de 30 empleados que da servicio a un ayuntamiento. No la reescribas.
Señala: (1) categorías que se solapan, (2) tipos de incidente que faltan, (3) un incidente
realista que no encajaría en ninguna categoría. Justifica cada punto en una línea.
```

## Paso 6.2 · Decidir objeción por objeción

| # | Objeción de la IA | ¿Aceptada? | Motivo |
|---|---|---|---|

Se entrega la tabla junto a la versión **anterior** y la **final**. Se valora rechazar objeciones con
argumentos, no aceptarlas todas.

## Paso 6.3 · Puesta en común (15 min)

Cada pareja enseña su mural y su caso que encaja mal. El docente cierra con la idea: **la taxonomía sirve para
decidir rápido y notificar igual**; ATT&CK sirve para saber **qué detectar**.

---

# Lista de cotejo (CA2.1 · LC 20 %)

| Ítem | Sí / No |
|---|---|
| Entrega el borrador v0 hecho sin IA | |
| Clasifica los 12 casos con clasificación principal y secundaria justificadas | |
| Distingue intento de intrusión e intrusión por el éxito | |
| Tarea 2.1: ≥ 2 taxonomías comparadas por criterios (unidad, niveles, ámbito, uso) | |
| Tarea 2.1: caso que encaja mal, bien explicado | |
| Tarea 2.2: dos niveles reales y ejemplo plausible por tipo | |
| Tarea 2.2: cobertura mínima + seguridad física + factor interno | |
| Tarea 2.2: equivalencia con la Guía Nacional en cada fila | |
| Mural con impacto C/I/D y capa ATT&CK de los ataques del laboratorio | |
| Usa ATT&CK v19 (o indica la versión si usa otra) | |
| Tabla de objeciones de la IA con decisiones razonadas | |

# Problemas frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| Aparece T1562 *Impair Defenses* | Material anterior a ATT&CK v19 | Usar T1685 *Disable or Modify Tools*, o indicar la versión |
| El Navigator muestra 14 tácticas | Capa de una versión antigua | *Create New Layer* eligiendo la versión v19 |
| Taxonomía como lista plana | No han separado categoría y tipo | Pedir 5–8 categorías con 2–3 tipos cada una |
| Todo cabe en «Otros» | Categorías demasiado estrechas | Revisar con los 12 casos: cada caso debe tener sitio |
| Copian la Guía Nacional tal cual | No han adaptado a TecnoMariña | Exigir el ejemplo propio y la columna de equivalencia |
| Clasifican el ransomware solo como «Disponibilidad» | Confunden hecho e impacto | Principal: contenido dañino; secundaria: disponibilidad |

# Referencias

- [MITRE ATT&CK](https://attack.mitre.org)
- [MITRE ATT&CK Navigator](https://mitre-attack.github.io/attack-navigator/)
- [VERIS Community](https://verisframework.org)
- [draw.io / diagrams.net](https://app.diagrams.net)
