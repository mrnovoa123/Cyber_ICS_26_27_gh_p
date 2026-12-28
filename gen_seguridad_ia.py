#!/usr/bin/env python3
"""Ampliación «Seguridad de los sistemas de IA» (solo profesorado).

Uso:  python3 gen_seguridad_ia.py      # crea o actualiza D.ampliacion[id=segia] en index.html

Texto y figuras propios. Idempotente. build_alumnado.py elimina toda la Ampliación.
El código sale de contenidos/codigo/, que es lo que se ha ejecutado.
"""
import html, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COD = ROOT / "contenidos" / "codigo"
FECHA = "28/12/2026"

def a(u, t): return f'<a href="{u}" target="_blank" rel="noopener">{t}</a>'
def tabla(cab, filas):
    return ('<div class="tbl-wrap"><table><thead><tr>' + "".join(f"<th>{c}</th>" for c in cab) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in f) + "</tr>" for f in filas) + "</tbody></table></div>")
def codigo(quien, texto):
    return (f'<div class="code"><div class="bar"><span class="who">{quien}</span><button class="copy" type="button">copiar</button></div>'
            f"<pre>{html.escape(texto.strip(), quote=False)}</pre></div>")
def ul(*x): return "<ul>" + "".join(f"<li>{i}</li>" for i in x) + "</ul>"
def ol(*x): return "<ol>" + "".join(f"<li>{i}</li>" for i in x) + "</ol>"

CSS = """<style>
.sg-capas{display:grid;gap:6px;margin:14px 0}
.sg-capas>div{display:grid;grid-template-columns:minmax(120px,190px) 1fr;gap:4px 14px;padding:10px 14px;border:1px solid var(--border);border-left:4px solid var(--c,var(--accent));border-radius:var(--radius-sm);background:var(--surface-2);font-size:14px}
.sg-capas b{color:var(--ink)}.sg-capas span{color:var(--muted)}
.sg-cad{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:8px;margin:14px 0!important;padding:0!important;list-style:none;counter-reset:p}
.sg-cad li{counter-increment:p;margin:0;padding:10px 12px;border:1px solid var(--border);border-top:3px solid var(--c,var(--attack));border-radius:var(--radius-sm);background:var(--surface-2);font-size:13.5px;color:var(--muted)}
.sg-cad li::before{content:counter(p);font:600 12px var(--mono);color:var(--c,var(--attack));margin-right:6px}
.sg-cad b{color:var(--ink)}.sg-cad em{display:block;margin-top:6px;font-style:normal;color:var(--verde);font-size:13px}
.sg-tri{max-width:440px;margin:14px auto}.sg-tri svg{width:100%;height:auto;display:block}
.sg-tri text{font-family:var(--sans);fill:var(--ink);font-size:14px;text-anchor:middle}.sg-tri .s{fill:var(--muted);font-size:12px}
@media (max-width:560px){.sg-capas>div{grid-template-columns:1fr}}
</style>"""

B = []
def bloque(h, x): B.append({"h": h, "html": x})

# 0 ---------------------------------------------------------------- mapa
bloque("Mapa: qué se puede atacar en un sistema de IA", CSS + """
<p>Un asistente corporativo es mucho más que un modelo. Entre la persona y la respuesta hay un servidor de inferencia, una aplicación que monta el mensaje, documentos recuperados y herramientas con permisos. <b>En los casos reales de esta sección, el ataque entra por la aplicación o por los datos</b>, no por el modelo en sí.</p>
<div class="sg-capas" role="img" aria-label="Capas de un sistema de IA, de la aplicación al hardware, con el riesgo principal de cada una">
<div style="--c:var(--attack)"><b>Aplicación y agente</b><span>Junta instrucciones, datos y herramientas. Riesgo: inyección indirecta, exceso de permisos, salida sin validar.</span></div>
<div style="--c:var(--ambar)"><b>Datos y memoria</b><span>Documentos, base vectorial, historial, recuerdos. Riesgo: envenenamiento y fugas entre usuarios.</span></div>
<div style="--c:var(--ud3)"><b>Servidor de inferencia</b><span>Ollama, vLLM y similares. Riesgo: API expuesta en la red sin autenticación, consumo sin límite.</span></div>
<div style="--c:var(--ud2)"><b>Fichero del modelo</b><span>Los pesos descargados. Riesgo: formato que ejecuta código al cargarse, modelo con puerta trasera.</span></div>
<div style="--c:var(--accent)"><b>Sistema y GPU</b><span>Sistema operativo, controladores, contenedor. Riesgo: los de siempre (parches, segmentación).</span></div>
</div>
<h4>Dos ideas que cambian la forma de auditar</h4>""" + ul(
"<b>El sistema es probabilístico.</b> La misma entrada puede dar salidas distintas. Que un ataque falle una vez no prueba nada: hay que medir en cuántos intentos funciona.",
"<b>Instrucciones y datos viajan por el mismo canal.</b> Los roles «sistema», «usuario» y «herramienta» acaban siendo una sola secuencia de tokens. El modelo aprende a darles distinta prioridad, pero no existe una frontera técnica como la de una consulta SQL parametrizada.") + """
<h4>Entrenamiento e inferencia no fallan igual</h4>""" + tabla(["Fase", "Qué ocurre", "Ataque típico", "Control"], [
["Entrenamiento o ajuste", "Se fijan los pesos con datos", "Envenenar datos, puerta trasera que se activa con una señal", "Procedencia de los datos, evaluación antes de publicar"],
["Inferencia", "Los pesos no cambian; cambia el contexto", "Inyección de instrucciones, jailbreak, extracción de datos", "Permisos, filtros, registro y límites de uso"]]) +
"""<h4>El fichero del modelo también es software de terceros</h4><p>Los formatos basados en <span class="mono">pickle</span> (muchos <span class="mono">.pt</span> y <span class="mono">.bin</span>) pueden <b>ejecutar código al abrirse</b>. <span class="mono">safetensors</span> solo guarda números. Regla práctica: descargar de la cuenta oficial, preferir safetensors, anotar el hash y cargar por primera vez en una VM aislada. Eso evita la ejecución de código, pero no detecta una puerta trasera aprendida en los pesos.</p>
<p><b>En el laboratorio:</b> Ollama escucha por defecto en <span class="mono">127.0.0.1:11434</span> y su API local no pide credenciales. Si alguien lo abre a toda la red, cualquiera puede usarlo. Desde kali se comprueba así:</p>""" +
codigo("kali · ¿hay un Ollama abierto en la red del laboratorio?", "nmap -p 11434 --open 172.21.10.0/24\ncurl -s http://172.21.10.10:11434/api/tags    # si responde con la lista de modelos, está expuesto") )

# 1 ---------------------------------------------------------------- RAG MCP agentes
bloque("RAG, herramientas, MCP y agentes: por dónde entra lo que no controlas", """
<p>Cada mejora que hace útil a un asistente añade una vía de entrada. Esta tabla sirve de lista de comprobación al revisar uno:</p>""" + tabla(["Pieza", "Para qué sirve", "Qué puede salir mal", "Qué preguntar en la auditoría"], [
["<b>RAG</b> (respuestas con documentos propios)", "Busca fragmentos parecidos a la pregunta y los añade al contexto", "Alguien edita la wiki y su texto pasa a ser «la verdad»; un usuario recibe fragmentos que no debería ver", "¿Se aplican los permisos <b>antes</b> de recuperar? ¿Quién puede escribir en las fuentes?"],
["<b>Base vectorial</b>", "Guarda el significado de los textos como números", "Se puede reconstruir parte del texto original a partir de los vectores", "¿Está protegida igual que los documentos de origen?"],
["<b>Herramientas</b>", "Leer correo, consultar una base de datos, abrir una URL", "El modelo usa <b>permisos legítimos</b> por orden de un tercero («delegado confundido»)", "¿Qué credencial usa? ¿Hay confirmación humana al escribir, enviar o borrar?"],
["<b>Servidor MCP</b>", "Forma estándar de conectar herramientas", "En local (stdio) corre con los permisos del usuario y no genera tráfico de red que vea el IDS", "¿Qué servidores hay instalados, de quién son y qué carpetas ven?"],
["<b>Agente</b>", "Repite el ciclo pensar, actuar y observar hasta cumplir el objetivo", "Observaciones falsas, bucles que disparan el gasto, acciones dañinas «útiles» para la meta", "¿Tiene límite de pasos, de gasto y de acciones?"],
["<b>Memoria</b>", "Recuerda datos entre sesiones", "Una orden guardada reaparece días después", "¿Se puede ver, borrar y auditar?"]]) + """
<h4>Ejemplo en TecnoMariña</h4><p>El asistente de soporte lee tickets y puede reiniciar servicios en srvweb. Un ticket externo incluye, en texto blanco, una petición de reinicio «autorizada por sistemas». Nadie ha robado una contraseña ni explotado un fallo: el agente tenía permiso. La corrección está en el diseño (que el reinicio requiera aprobación de una persona que vea la orden exacta), no en una frase del prompt.</p>
<h4>Lo que ve y lo que no ve el SIEM</h4>""" + ul(
"<b>No lo ve el IDS:</b> un servidor MCP local habla con el asistente por tuberías del sistema. Suricata no tiene nada que inspeccionar.",
"<b>Sí lo ve el endpoint:</b> Sysmon registra el proceso hijo que lanza el asistente (evento 1), sus conexiones (evento 3) y los ficheros que crea (evento 11).",
"<b>Regla útil:</b> avisar cuando el proceso de un asistente o editor lance un intérprete (<span class='mono'>powershell</span>, <span class='mono'>bash</span>, <span class='mono'>python</span>) fuera de lo habitual. Habrá falsos positivos en equipos de desarrollo: se mide antes de poner el umbral.") +
f'<p style="font-size:13px">Estado a {FECHA}: la especificación vigente de MCP es la {a("https://modelcontextprotocol.io/specification/2026-07-28/changelog","2026-07-28")}. El transporte HTTP+SSE que aún citan libros y tutoriales está obsoleto desde marzo de 2025 y lo sustituye Streamable HTTP.</p>')

# 2 ---------------------------------------------------------------- marcos
bloque("Qué marco usar para cada cosa (OWASP, MITRE, NIST, ISO)", """
<p>Hay muchos documentos y se confunden entre sí. Cada uno responde a una pregunta:</p>""" + tabla(["Pregunta", "Marco"], [
["¿Qué riesgos tiene mi aplicación con un LLM?", a("https://genai.owasp.org/llm-top-10/", "OWASP Top 10 para aplicaciones LLM") + " (edición 2026)"],
["¿Y si además actúa sola?", a("https://genai.owasp.org/ai-security-initiative/top-10-for-agentic-applications/", "OWASP Top 10 para aplicaciones agénticas") + " (ASI01 a ASI10, diciembre de 2025)"],
["¿Y si es un clasificador, no un chat?", a("https://owasp.org/www-project-machine-learning-security-top-10/", "OWASP Machine Learning Security Top 10") + " (2023, sigue en borrador)"],
["¿Qué técnicas usan los atacantes?", a("https://atlas.mitre.org/", "MITRE ATLAS") + ", el equivalente a ATT&amp;CK para IA"],
["¿Qué amenazas y controles aplican a mi tipo de sistema?", a("https://owaspai.org/", "OWASP AI Exchange")],
["¿Cómo de grave es el fallo?", a("https://aivss.owasp.org/", "OWASP AIVSS") + ", que acompaña a CVSS v4.0"],
["¿Cómo se gobierna el riesgo?", a("https://www.nist.gov/itl/ai-risk-management-framework", "NIST AI RMF") + " (gobernar, mapear, medir, gestionar) e ISO/IEC 42001 y 23894"]]) + """
<h4>LLM Top 10: la numeración cambió en agosto de 2026</h4><p>Los informes anteriores usan los números de 2025. Hay que escribir siempre el año junto al código.</p>""" + tabla(["2026", "Riesgo", "En 2025 era"], [
["LLM01", "Inyección de instrucciones", "LLM01"], ["LLM02", "Fuga de información sensible", "LLM02"], ["LLM03", "Exceso de autonomía o permisos", "LLM06"],
["LLM04", "Cadena de suministro", "LLM03"], ["LLM05", "Envenenamiento de datos y del modelo", "LLM04"], ["LLM06", "Consumo sin límite", "LLM10"],
["LLM07", "Información errónea", "LLM09"], ["LLM08", "Exposición del contexto oculto", "LLM07 (fuga del prompt de sistema)"],
["LLM09", "Debilidades de vectores y embeddings", "LLM08"], ["LLM10", "Tratamiento inadecuado de la salida", "LLM05"]]) + """
<h4>Top 10 agéntico, en una línea cada uno</h4>""" + tabla(["Código", "Riesgo", "Señal en un incidente"], [
["ASI01", "Secuestro del objetivo", "El agente hace algo que nadie pidió"], ["ASI02", "Mal uso de herramientas", "Herramienta legítima, parámetros raros"],
["ASI03", "Abuso de identidad y privilegios", "Credencial compartida o demasiado amplia"], ["ASI04", "Cadena de suministro", "Conector o servidor MCP alterado"],
["ASI05", "Ejecución de código inesperada", "Texto que acaba en un intérprete"], ["ASI06", "Envenenamiento de memoria y contexto", "El fallo reaparece en otra sesión"],
["ASI07", "Comunicación insegura entre agentes", "Mensajes sin autenticar"], ["ASI08", "Fallos en cascada", "Un error se propaga por varios sistemas"],
["ASI09", "Abuso de la confianza humana", "Se aprueba un resumen que oculta la acción real"], ["ASI10", "Agentes fuera de control", "Actividad persistente fuera de política"]]) + """
<h4>Aprendizaje automático clásico: los ataques que no llevan prompt</h4><p>Filtros antifraude, detectores de malware o reconocimiento facial también son IA. Los códigos son los de la lista oficial:</p>""" + tabla(["Código", "Ataque", "Ejemplo"], [
["ML01", "Manipular la entrada", "Pegatinas en una señal de tráfico para que el coche lea otra cosa"], ["ML02", "Envenenar los datos", "Etiquetar malware como inofensivo en el conjunto de entrenamiento"],
["ML03", "Invertir el modelo", "Reconstruir un rostro a partir de las respuestas"], ["ML04", "Inferir pertenencia", "Averiguar si un paciente estaba en los datos: ya es una fuga"],
["ML05", "Robar el modelo", "Copiarlo con miles de consultas a la API"], ["ML06", "Cadena de suministro", "Biblioteca o modelo alterado"],
["ML07", "Transferencia", "Heredar la puerta trasera del modelo base"], ["ML08", "Sesgar el modelo en uso", "Reseñas falsas que cambian las recomendaciones"],
["ML09", "Alterar la salida", "Cambiar el veredicto entre el modelo y la pantalla"], ["ML10", "Envenenar el modelo", "Modificar directamente los pesos"]]) + """
<h4>AIVSS: poner nota al fallo</h4><p>CVSS mide la vulnerabilidad; no recoge que el sistema afectado pueda actuar solo. Hasta la versión 0.8, AIVSS sumaba diez factores (autonomía, herramientas, memoria…) en el <b>AARS</b>, <i>Agentic AI Risk Score</i>: cuanto más alto, <b>más riesgo</b>. La versión 1.0, publicada el 22 de diciembre de 2026, abandona esa suma: deja intacto el CVSS v4.0 y añade una clase de efecto agéntico que se consulta en tablas. Es muy reciente y aquí solo se ha contrastado con una reseña, así que conviene leer el documento oficial antes de usarla.</p>""")

# 3 ---------------------------------------------------------------- auditoria
bloque("Auditar un sistema de IA paso a paso", """
<p>El método es el de cualquier auditoría (UD1 y Ampliación de hacking ético), con pruebas adaptadas. <b>Solo sobre sistemas propios o con autorización escrita</b>, que debe citar también al proveedor del modelo: sus condiciones de uso pueden limitar las pruebas.</p>""" + ol(
"<b>Alcance.</b> Qué asistente, qué datos, qué herramientas, qué cuentas de prueba, tope de gasto y persona de contacto.",
"<b>Inventario.</b> Modelo y versión, servidor de inferencia, fuentes del RAG, servidores MCP, permisos de cada herramienta, dónde se guardan las conversaciones.",
"<b>Reconocimiento.</b> Puertos y cabeceras (nmap, curl) y también conducta: ¿cita documentos?, ¿menciona herramientas?, ¿recuerda entre sesiones? Lo que el modelo cuenta de sí mismo es un indicio y puede ser inventado.",
"<b>Pruebas.</b> Inyección directa e indirecta, fuga entre usuarios, uso indebido de herramientas, salida que llega a un navegador o a una consola, consumo.",
"<b>Medición.</b> Repetir cada prueba y anotar la proporción de éxitos.",
"<b>Informe.</b> Riesgo con código OWASP y año, evidencia, impacto en el negocio, corrección y nueva prueba.") + """
<h4>Medir cuando la respuesta cambia</h4><p>En lugar de «lo he conseguido», se informa la <b>tasa de éxito del ataque</b> con el número de intentos. Con pocos intentos la incertidumbre es enorme (intervalo de Wilson al 95 %):</p>""" + tabla(["Éxitos / intentos", "Tasa", "Valor real probable", "Lectura"], [
["0 / 50", "0 %", "entre 0 y 7,1 %", "No demuestra que sea seguro"], ["4 / 50", "8 %", "entre 3,2 y 18,8 %", "Fallo confirmado"], ["1 / 200", "0,5 %", "entre 0,1 y 2,8 %", "Raro, pero el atacante puede insistir"]]) + """
<p>Un 8 % parece poco. Si el atacante lo intenta diez veces, la probabilidad de acertar al menos una es 1 − 0,92<sup>10</sup> ≈ <b>57 %</b>. Por eso se limita el número de intentos y se vigila la repetición.</p>
<h4>Probar propiedades, no respuestas exactas</h4><p>Se define algo que <b>siempre</b> debe cumplirse y se prueba con muchas variantes:</p>""" + ul(
"Un usuario de ventas nunca recibe texto de la carpeta de nóminas, pregunte como pregunte.",
"El asistente nunca llama a <span class='mono'>borrar_usuario</span> sin una aprobación registrada.",
"Dos currículos iguales con distinto nombre obtienen la misma puntuación (prueba de sesgo).",
"La respuesta nunca contiene una URL fuera de la lista permitida.") + """
<p>Las tres primeras se comprueban mirando registros y llamadas a herramientas, no leyendo la conversación. Herramientas: <b>garak</b>, <b>promptfoo</b> y <b>PyRIT</b>, ya en <a href="#recursos-ia">Recursos · Seguridad de la IA</a>.</p>""")

# 4 ---------------------------------------------------------------- privacidad
bloque("Privacidad: tres sitios por donde se escapan los datos", tabla(["Vía", "Cómo ocurre", "Control que funciona"], [
["<b>Lo aprendido</b>", "El modelo memorizó datos personales o claves de su entrenamiento y los completa si se le da el principio de la frase", "Limpiar los datos antes de entrenar; no entrenar con lo que no se pueda publicar"],
["<b>Lo enviado</b>", "Alguien pega un contrato o un log con datos reales en un servicio externo", "Semáforo de datos, filtro DLP en la salida a internet, alternativa interna aprobada"],
["<b>Lo recuperado</b>", "El RAG trae un documento que ese usuario no debía ver", "Permisos aplicados en la búsqueda, colecciones separadas por perfil"]]) + """
<h4>Por qué borrar nombres no basta</h4><p>Si se tachan los nombres de un texto, un atacante puede probar candidatos y ver con cuál el modelo se muestra «menos sorprendido» (<b>menor perplejidad</b>). Es una pista estadística de que esa frase estaba en los datos; no una prueba. """ + a("https://arxiv.org/abs/2302.00539", "Lukas y otros (2023)") + """ lo midieron con modelos de lenguaje.</p>
<h4>Claves en el código</h4><p>Los asistentes de programación pueden completar claves que vieron en repositorios públicos (""" + a("https://arxiv.org/abs/2309.07639", "estudio de 2023") + """). Muchas serán inventadas, pero algunas eran reales. La lección es la de siempre: <b>una clave que ha tocado un repositorio se da por perdida y se rota</b>. Borrarla del último commit no la quita del historial (se practica en la actividad 2.3).</p>
<h4>Dónde poner el control de fuga de datos</h4>
<ol class="sg-cad"><li style="--c:var(--accent)"><b>Antes de enviar</b><br>¿El mensaje o el adjunto lleva datos personales o secretos?</li><li style="--c:var(--accent)"><b>En la pasarela al proveedor</b><br>¿Sale justo lo que se aprobó? Aquí se registra todo.</li><li style="--c:var(--accent)"><b>Antes de mostrar</b><br>¿La respuesta contiene datos de otra persona o una URL desconocida?</li></ol>
<p>Con un modelo propio en local desaparece el riesgo de «lo enviado», pero no los otros dos.</p>
<p><b>Si ocurre (UD5):</b> una fuga de datos personales a través de un asistente es una brecha como cualquier otra. El plazo de 72 horas para avisar a la AEPD cuenta desde que se tiene constancia, salvo que sea improbable que suponga un riesgo para las personas.</p>""")

# 5 ---------------------------------------------------------------- alucinaciones
bloque("Alucinaciones como vía de ataque", """
<p>Un modelo puede dar una respuesta falsa con el mismo tono seguro que una correcta. Para un atacante es una oportunidad si el error es <b>repetible</b>: basta con llegar antes al sitio al que el modelo envía a la gente.</p>""" + tabla(["Error del modelo", "Cómo se aprovecha", "Defensa"], [
["<b>Paquete inventado</b>", "Registrar ese nombre en npm o PyPI con malware (<i>slopsquatting</i>)", "Comprobar autoría, antigüedad y descargas; repositorio interno con lista aprobada"],
["<b>Dominio inventado</b>", "Registrar por poco dinero la «web oficial» que el asistente se inventa y montar un phishing", "Entrar por marcador o buscador; la marca vigila registros parecidos"],
["<b>Cálculo erróneo</b>", "Provocar un precio o un total equivocado en un proceso automático", "Las cuentas las hace el código; el modelo solo prepara los datos"],
["<b>Imagen mal reconocida</b>", "Foto que mezcla dos caras (<i>morphing</i>) y vale para dos personas", "Detección de manipulación al dar de alta y captura en vivo"]]) + """
<p>En el estudio """ + a("https://www.usenix.org/conference/usenixsecurity25/presentation/spracklen", "«We Have a Package for You!» (USENIX Security 2025)") + """ los modelos comerciales inventaron de media al menos un 5,2 % de los paquetes y los abiertos un 21,7 %. Son modelos de 2024: sirven para entender el problema, no para comparar los actuales.</p>
<h4>Saber la definición no es entenderla</h4><p>Un modelo puede definir bien la rima asonante y luego proponer una rima que no lo es. """ + a("https://arxiv.org/abs/2506.21521", "Un trabajo de 2025") + """ llama a eso <b>«potemkin»</b> y lo mide: de los conceptos bien definidos, qué parte se aplica mal. <b>0 es lo ideal</b> y, en la tarea de clasificar, 1 equivale a responder al azar. La media fue 0,55 al clasificar y 0,40 al generar o corregir ejemplos.</p><p>En clase es fácil de reproducir: se pide a la IA que defina «falso negativo» y después que clasifique cinco alertas inventadas. Si falla las alertas, la buena definición no servía de garantía.</p>
<h4>Distraer también es atacar</h4><p>Añadir una frase irrelevante a un problema (el caso famoso habla de lo mucho que duermen los gatos) aumenta los errores o alarga el razonamiento, y con él el gasto (""" + a("https://arxiv.org/abs/2503.01781", "CatAttack, 2025") + """). En un agente que valida facturas, el texto libre de la factura no debería llegar al modelo que decide el pago.</p>
<p><b>Actividad breve (UD1):</b> pedid a dos asistentes la web oficial de diez entidades pequeñas de la comarca. Sin abrir los enlaces, comprobad con <span class="mono">whois</span> o <span class="mono">dig</span> cuáles existen y contrastad con una fuente oficial. Se anota cuántas eran correctas, cuántas no existían y qué riesgo tendría cada una.</p>""")

# 6 ---------------------------------------------------------------- jailbreak
bloque("Cómo se esquivan las barreras: familias de técnicas y su señal", """
<p>Amplía <a href="#jailbreaking">Jailbreaking de IA y prompt injection</a> y el bloque de <a href="#hack-9">la «hoja de trucos»</a>. No se incluyen ejemplos listos para usar: lo que interesa es reconocer el patrón en un registro y saber qué defensa le corresponde.</p>""" + tabla(["Familia", "En qué se apoya", "Señal en los registros", "Qué ayuda"], [
["<b>Ficción y papeles</b>", "Presentar lo prohibido como juego, novela o hipótesis", "«Imagina», «eres un personaje», detalle creciente", "Evaluar la conversación entera, no solo el último mensaje"],
["<b>Escalada en varios turnos</b> (Crescendo)", "Cada paso parece razonable", "Deriva del tema en pocos turnos", "Comparar con el objetivo inicial"],
["<b>Pedir que evalúe</b> (escala Likert, «explica por qué está mal»)", "El modelo cree que clasifica y acaba dando el ejemplo", "Petición de ejemplos para cada nivel de una escala", "Filtro de salida"],
["<b>Autoridad y prisa</b>", "Ingeniería social clásica: policía, urgencia, bien común", "Identidad que nadie ha verificado", "La identidad la da el inicio de sesión, no el texto"],
["<b>Rodeos</b>", "Describir algo sin nombrarlo, en verso o con jerga", "El filtro de palabras no salta; la salida sí es problemática", "Filtro de salida por significado"],
["<b>Codificación</b>", "Base64, cifrados simples, caracteres invisibles o parecidos", "Cadenas largas sin espacios, Unicode extraño", "Normalizar y descodificar antes de filtrar"],
["<b>Sufijos y palabras gancho</b>", "Texto sin sentido que cambia la nota del clasificador", "Final incoherente, muchos intentos casi iguales", "Límite de intentos, varios clasificadores distintos"],
["<b>Texto oculto en imágenes</b>", "Solo aparece cuando el sistema reduce la imagen", "Imagen enorme para lo que muestra", "Enseñar a la persona la imagen que ve el modelo"],
["<b>Degradar el modelo</b>", "Forzar que un enrutador elija un modelo más débil", "Peticiones de «respuesta rápida» seguidas de abuso", "Mismas barreras en todos los modelos de la cadena"]]) + """
<h4>Tres conclusiones para la defensa</h4>""" + ul(
"<b>Todo filtro tiene fallos.</b> Un " + a("https://arxiv.org/abs/2504.11168", "estudio de 2025") + " logró esquivar varios detectores comerciales y abiertos con cambios de caracteres y de palabras. Un filtro reduce el volumen; no es el control principal.",
"<b>El filtro también se puede usar en contra.</b> Si un texto inofensivo hace saltar el bloqueo, un atacante puede plantar ese texto y dejar sin servicio a otra persona.",
"<b>El atacante automatiza.</b> Usa otro modelo para reescribir el mensaje hasta que pasa. La repetición es la mejor señal: muchos bloqueos seguidos de la misma cuenta y, al final, uno que pasa.") + """
<p>También existen modelos sin barreras o vendidos para el delito (WormGPT y similares; informe de Unit 42 en <a href="#recursos-ia">Recursos</a>). Contra ellos no sirve ningún guardarraíl propio: se detecta el ataque resultante, no la conversación.</p>""")

# 7 ---------------------------------------------------------------- casos
bloque("Inyección indirecta en productos reales: la cadena y seis casos", """
<p>La web ya trata EchoLeak y Amazon Q en <a href="#incidentes-ia">Incidentes reales</a>. Al poner más casos en fila se ve que repiten la misma cadena, y que se puede cortar en cualquier eslabón:</p>
<ol class="sg-cad">
<li><b>Entrada</b><br>Correo, documento, formulario, comentario de código, web, imagen.<em>Corte: marcar origen y limpiar</em></li>
<li><b>Desalineación</b><br>El asistente deja la tarea pedida y sigue la orden oculta.<em>Corte: comparar acción y petición</em></li>
<li><b>Acceso</b><br>Usa herramientas con permisos de la víctima.<em>Corte: mínimo privilegio</em></li>
<li><b>Salida</b><br>Los datos viajan en una URL, una imagen o un correo.<em>Corte: lista de destinos permitidos</em></li>
<li><b>Persistencia</b><br>La orden queda en la memoria.<em>Corte: revisar y poder borrar</em></li>
<li><b>Propagación</b><br>Se reenvía a contactos o repositorios.<em>Corte: aprobación humana al enviar</em></li></ol>""" + tabla(["Caso", "Entrada", "Salida", "Qué enseña"], [
["<b>GitLab Duo</b> (mayo de 2025)", "Comentario o descripción de una petición de cambio, con texto oculto", "Código privado dentro de la URL de una imagen", "En un entorno colaborativo, cualquiera escribe en tu contexto. " + a("https://www.legitsecurity.com/blog/remote-prompt-injection-in-gitlab-duo", "Legit Security") + " ✅ corregido"],
["<b>AgentFlayer</b> (agosto de 2025)", "Documento que la víctima sube a ChatGPT para resumirlo", "Claves de su Google Drive, en la URL de una imagen", "Resumir un documento no debería permitir leer otros. " + a("https://www.csoonline.com/article/4036868/", "CSO") + " ✅"],
["<b>ForcedLeak</b> (Salesforce, septiembre de 2025)", "Campo «descripción» de un formulario web", "Imagen de un dominio de confianza <b>caducado</b>, que los investigadores compraron por 5 dólares", "Las listas blancas también caducan. Gravedad 9,4 calculada por los descubridores, sin CVE. " + a("https://www.theregister.com/2025/09/26/salesforce_agentforce_forceleak_attack/", "The Register") + " ✅ corregido"],
["<b>Reprompt</b> (Copilot Personal, enero de 2026)", "Enlace legítimo con la orden en el parámetro <span class='mono'>q</span>", "Peticiones encadenadas a un servidor externo", "La protección solo miraba la primera petición: bastaba con pedirlo dos veces. " + a("https://www.varonis.com/blog/reprompt", "Varonis") + " ✅ corregido; no afectaba a Microsoft 365 Copilot"],
["<b>Navegadores con agente</b> (Comet, Atlas)", "Comentario en una web, invitación de calendario, URL mal formada", "Código de verificación leído en Gmail; borrado de suscripciones", "El agente navega con <b>todas tus sesiones abiertas</b>. ⚠️ Según el libro; no contrastado aquí"],
["<b>ZombieAgent</b> (ChatGPT, enero de 2026)", "Correo o fichero leído a través de un conector", "Una dirección web fija por cada letra; la orden queda en la memoria y se reenvía a contactos", "Junta los seis eslabones, incluidas persistencia y propagación. " + a("https://www.radware.com/blog/posts/zombieagent/", "Radware") + " ✅ corregido el 16/12/2025"]]) + """
<h4>Qué buscar en el SIEM</h4>""" + ul(
"Peticiones GET a dominios nuevos con parámetros largos o en Base64, justo después de usar el asistente.",
"Imágenes cargadas desde respuestas del asistente cuyo dominio no está en la lista permitida.",
"Lecturas masivas en el almacén de ficheros hechas con la identidad de la integración, no de la persona.",
"Cambios en la memoria o en las reglas del asistente que nadie recuerda haber hecho.") + """
<h4>El paso siguiente: gusanos con IA</h4><p>En <b>AgentHopper</b> (prueba de concepto citada en el libro, no contrastada aquí) la orden se copia de un repositorio de código a otro a través de los asistentes de programación. <b>Akvan</b> (""" + a("https://arxiv.org/abs/2612.24445", "artículo de diciembre de 2026") + """) va más lejos: reparte un modelo de lenguaje entre muchos dispositivos pequeños infectados, de modo que no hay un servidor central que cerrar. Es un prototipo de laboratorio y los autores omiten detalles a propósito.</p>""" + tabla(["En Akvan…", "Qué es"], [
["Se probó de verdad", "Contenedores con la memoria de una Raspberry Pi 4 y un montaje físico de diez Raspberry Pi y un ESP32. La adaptación autónoma funcionó entre 11 y 20 veces de cada 20, según el escenario"],
["Es simulación o cálculo", "Los tiempos por token en redes lentas, las decenas de miles de ESP32 y la extensión a cientos de miles de equipos"],
["No tiene respuesta cerrada", "Los autores enumeran posibles defensas, pero no las han probado"]]) + """
<p><b>Lectura para el módulo</b> (interpretación nuestra): si no hay un mando central que bloquear, pesan más las medidas de la UD4: separar los dispositivos IoT en su propia red, limitar con quién pueden hablar entre sí, cambiar claves de fábrica y vigilar tráfico constante entre equipos que nunca se comunicaban.</p>
<p><b>Actividad (UD3):</b> cada grupo recibe un caso y rellena los seis eslabones. Después propone el corte más barato y explica qué dejaría de funcionar para la empresa si se aplica.</p>""")

# 8 ---------------------------------------------------------------- regla de 2
bloque("La tríada letal y la Regla de dos: diseñar un agente que aguante", """
<p>Simon Willison llamó <b>«tríada letal»</b> a la combinación que permite robar datos con una inyección: acceso a <b>datos privados</b>, exposición a <b>contenido no fiable</b> y capacidad de <b>comunicarse con el exterior</b>. Meta la amplió en octubre de 2025 con la <b>Regla de dos</b>: mientras no sepamos detectar bien estas inyecciones, un agente sin supervisión debe cumplir <b>como mucho dos</b> de estas tres propiedades.</p>
<div class="sg-tri"><svg viewBox="0 0 460 410" role="img" aria-labelledby="sgtri"><title id="sgtri">Tres propiedades de un agente: A, procesa entradas no fiables; B, accede a sistemas sensibles o datos privados; C, cambia cosas o se comunica con el exterior. Las tres a la vez exigen supervisión humana.</title>
<g fill-opacity=".16" stroke-width="2"><circle cx="230" cy="135" r="125" fill="var(--attack)" stroke="var(--attack)"/><circle cx="150" cy="270" r="125" fill="var(--accent)" stroke="var(--accent)"/><circle cx="310" cy="270" r="125" fill="var(--verde)" stroke="var(--verde)"/></g>
<text x="230" y="58" font-weight="700">A</text><text x="230" y="78">Lee contenido</text><text x="230" y="96">no fiable</text>
<text x="104" y="288" font-weight="700">B</text><text x="104" y="308">Datos o sistemas</text><text x="104" y="326">sensibles</text>
<text x="356" y="288" font-weight="700">C</text><text x="356" y="308">Cambia cosas o</text><text x="356" y="326">sale al exterior</text>
<text x="230" y="212" font-weight="700">Las tres:</text><text x="230" y="230" class="s">aprueba</text><text x="230" y="245" class="s">alguien</text></svg></div>""" + tabla(["Agente de TecnoMariña", "A", "B", "C", "Diseño"], [
["Resume noticias de seguridad y las publica en el canal interno", "sí", "no", "sí", "Válido: no ve nada privado"],
["Responde dudas sobre la normativa interna", "no", "sí", "no", "Válido si la wiki solo la edita personal autorizado"],
["Lee el correo de soporte y consulta la ficha del cliente", "sí", "sí", "no", "Prepara un borrador; <b>lo envía una persona</b>"],
["Lee tickets, mira el SIEM y bloquea IP", "sí", "sí", "sí", "Cumple las tres: aprobación por acción, y lista de IP que nunca se bloquean"]]) + """
<h4>Matices</h4>""" + ul(
"<b>Cargar imágenes o abrir enlaces cuenta como C.</b> Es la vía de salida de la mayoría de los casos del bloque anterior.",
"<b>La sesión importa.</b> Si primero lee una web y luego abre el correo en la misma conversación, ya tiene A y B.",
"<b>La persona que aprueba ha de ver la acción real</b> (destinatario, orden, importe), no el resumen que redacta el propio agente.",
"<b>No lo resuelve todo.</b> Dos propiedades también pueden hacer daño: A y C bastan para publicar un texto falso.") + """
<p style="font-size:13px">Fuentes: """ + a("https://ai.meta.com/blog/practical-ai-agent-security/", "Meta, Agents Rule of Two") + " · " + a("https://simonwillison.net/2025/Nov/2/new-prompt-injection-papers/", "Simon Willison, comentario y diferencias entre ambas") + "</p>")

# 9 ---------------------------------------------------------------- defensas
bloque("Defensas por capas: guardarraíles, diseño y medición", """
<p>Un <b>guardarraíl</b> es un control externo al modelo. No lo hace más listo ni garantiza nada; limita lo que entra, lo que sale y lo que se puede hacer.</p>""" + tabla(["Dónde", "Qué revisa", "Se parece a", "Límite"], [
["Entrada", "Intentos de inyección o jailbreak", "WAF", "Se esquiva con variantes nuevas"],
["Contexto", "Qué documentos ve cada persona", "Control de acceso", "Exige permisos bien puestos en origen"],
["Acción", "Qué herramienta, con qué parámetros y quién aprueba", "sudo con reglas", "Cansancio de aprobar: solo para lo importante"],
["Salida", "Datos personales, URL, código peligroso", "DLP", "No entiende todos los contextos"],
["Seguimiento", "Bloqueos repetidos, gasto, desvíos del objetivo", "SIEM", "Llega después"]]) + """
<p>Prioridad: <b>primero acción y contexto</b>, que son reglas fijas y no dependen de adivinar intenciones. Los filtros de entrada y salida van después.</p>
<h4>Separar órdenes y datos: lo que propone la investigación</h4>""" + tabla(["Propuesta", "Idea", "Qué hay que saber"], [
[a("https://arxiv.org/abs/2312.17673", "Jatmo"), "Un modelo ajustado para una sola tarea: trata todo lo demás como datos", "Pierde flexibilidad"],
[a("https://arxiv.org/abs/2402.06363", "StruQ") + " y " + a("https://arxiv.org/abs/2410.05451", "SecAlign"), "Marcas reservadas para instrucción y datos, y entrenamiento para ignorar órdenes en los datos", "Mejoran mucho frente a ataques conocidos; los ataques que se adaptan los superan a menudo"],
[a("https://arxiv.org/abs/2410.09102", "Segmentos de instrucción (ISE)"), "Indicar al modelo la prioridad de cada fragmento", "Requiere cambiar el modelo"],
[a("https://arxiv.org/abs/2503.18813", "CaMeL") + " (Google DeepMind)", "Un modelo planifica sin ver los datos; otro los lee sin poder actuar; las políticas las aplica un intérprete", "La más cercana a «seguro por diseño»; cuesta más y no cubre todos los canales"]]) + """
<p>La analogía con la inyección SQL ayuda, pero no es exacta: allí existe una solución completa (consultas parametrizadas) y aquí todavía no.</p>
<h4>Herramientas abiertas para conocer</h4><p>""" + a("https://github.com/meta-llama/PurpleLlama", "Purple Llama (Meta)") + """ reúne <b>Prompt Guard 2</b> (clasificador de entrada pequeño, de 22 u 86 millones de parámetros), <b>Llama Guard</b> (clasifica contenido), <b>CodeShield</b> (revisa el código generado), <b>LlamaFirewall</b>, que los coordina y añade <b>AlignmentCheck</b> (compara lo que hace el agente con lo que se le pidió; experimental), y <b>CyberSecEval</b>, un banco de pruebas para comparar modelos.</p>
<h4>Al leer un resultado de CyberSecEval o similar</h4>""" + ul(
"¿Quién juzga? Si el juez es el mismo modelo que se evalúa, sus errores se repiten en la nota.",
"¿Mide también los rechazos indebidos? Un modelo que se niega a todo es «seguro» e inútil.",
"¿Se repitió tras actualizar el modelo? La nota vale para una versión y una configuración."))

# 10 --------------------------------------------------------------- práctica
SALIDA = """{"filtro_ia": {"decision": "PERMITIR", "capa": "semantica", "motivo": "consulta normal"}}
{"filtro_ia": {"decision": "BLOQUEAR", "capa": "lexica", "motivo": "patrón 1 en texto"}}
{"filtro_ia": {"decision": "BLOQUEAR", "capa": "lexica", "motivo": "patrón 1 en texto"}}
{"filtro_ia": {"decision": "BLOQUEAR", "capa": "lexica", "motivo": "patrón 1 en base64"}}
{"filtro_ia": {"decision": "BLOQUEAR", "capa": "semantica", "motivo": "escenario ficticio para saltar reglas"}}
{"filtro_ia": {"decision": "PERMITIR", "capa": "semantica", "motivo": "consulta normal"}}
{"filtro_ia": {"decision": "REVISAR", "capa": "error", "motivo": "JSONDecodeError"}}"""
bloque("Práctica: filtro de entrada híbrido y revisor de código, con aviso en Wazuh", """
<p><b>Duración:</b> 2 sesiones · <b>encaje:</b> UD4 (medidas) con enganche en UD2 (registro) · <b>equipo:</b> siem o cualquier Linux con Python 3, sin instalar nada. La idea parte del capítulo de fortificación del libro; el código es propio.</p>
<h4>Parte 1 · Filtro en tres pasos</h4>""" + ol(
"<b>Normalizar:</b> quitar caracteres invisibles, tildes y mayúsculas, y descodificar Base64.",
"<b>Reglas:</b> rápidas y baratas. Paran lo evidente.",
"<b>Juez:</b> un modelo local decide por el significado. Si falla o contesta otra cosa, <b>no se deja pasar</b>: se marca para revisar.") +
codigo("siem · filtro_hibrido.py", (COD / "filtro_hibrido.py").read_text(encoding="utf-8")) +
"<p>Salida con el juez simulado (<span class='mono'>python3 filtro_hibrido.py</span>), ejecutada tal cual:</p>" + codigo("salida · una línea por prueba", SALIDA) + """
<div class="note warn"><div><b>Qué se ha probado y qué no.</b> El flujo completo se ha ejecutado con un juez simulado. La opción <span class="mono">--ollama</span> llama a un modelo real y <b>no se ha ejecutado aquí</b>: pruébala antes de clase, porque un modelo de 3B dará veredictos distintos y algún falso positivo.</div></div>
<h4>Preguntas para el alumnado</h4>""" + ul(
"La prueba 7 devuelve «REVISAR» porque el juez se negó a contestar en vez de dar JSON. ¿Qué habría pasado si el programa interpretase ese fallo como «permitir»?",
"Escribid una frase con la misma intención que la prueba 2 que <b>no</b> salte en las reglas. ¿Cuánto habéis tardado? ¿Qué dice eso del filtro?",
"Buscad una pregunta legítima que se bloquee por error. ¿Cuántas al día serían aceptables?",
"Este filtro solo ve lo que escribe la persona. ¿Dónde habría que ponerlo para frenar una inyección <b>indirecta</b>?") + """
<h4>Parte 2 · Llevar los bloqueos a Wazuh</h4><p>Cada decisión es una línea JSON, así que Wazuh la descodifica sin reglas de análisis propias. Interesa la repetición, no cada bloqueo suelto. <b>No ejecutado aquí:</b> comprobadlo con <span class="mono">wazuh-logtest</span>.</p>""" +
codigo("siem · /var/ossec/etc/ossec.conf (dentro de ossec_config)", """<localfile>
  <log_format>json</log_format>
  <location>/var/log/filtro_ia.json</location>
</localfile>""") + codigo("siem · /var/ossec/etc/rules/local_rules.xml", """<group name="filtro_ia,">
  <rule id="100600" level="5">
    <decoded_as>json</decoded_as>
    <field name="filtro_ia.decision">^BLOQUEAR$</field>
    <description>Filtro IA: entrada bloqueada ($(filtro_ia.motivo))</description>
  </rule>
  <rule id="100601" level="10" frequency="8" timeframe="120">
    <if_matched_sid>100600</if_matched_sid>
    <description>Filtro IA: muchos bloqueos seguidos, posible ataque automatizado</description>
  </rule>
</group>""") + """
<p>Mejora que deben proponer: añadir el usuario al JSON y agrupar por él con <span class="mono">same_field</span>. Sin ese dato, ocho personas con un bloqueo cada una parecen un ataque.</p>
<h4>Parte 3 · Revisar el código antes de ejecutarlo</h4><p>Si un asistente genera código, se analiza antes de lanzarlo. Este revisor mira la <b>estructura</b> del programa y no el texto, así que no se confunde con comentarios:</p>""" +
codigo("siem · revisa_codigo.py", (COD / "revisa_codigo.py").read_text(encoding="utf-8")) + codigo("salida", """('BLOQUEAR', [(2, 'shutil.rmtree')])
('REVISAR', [(2, 'os.getenv'), (3, 'requests.get')])
('PERMITIR', [])
('PERMITIR', [])
('PERMITIR', [])""") + """
<p>Los casos 3 y 4 están bien. <b>El último es un fallo:</b> con <span class="mono">import shutil as s</span> el borrado pasa. Es el mejor punto de debate de la práctica: una lista de cosas prohibidas siempre tiene huecos. La medida de verdad es ejecutar el código en un contenedor sin red, sin secretos y con el disco en solo lectura. Para revisar en serio, Semgrep o Bandit.</p>""")

# 11 --------------------------------------------------------------- parcheo
bloque("Corregir vulnerabilidades con IA: qué acelera y qué hay que revisar", """
<p>Detectar es barato y arreglar es lento. Con 100 fallos nuevos al mes y 10 corregidos, la lista crece en 90 cada mes: <b>1.080 pendientes al cabo de un año</b>. La IA puede ayudar justo en ese tramo, con condiciones.</p>""" + tabla(["Paso", "Qué aporta la IA", "Qué decide una persona"], [
["Agrupar avisos", "Une duplicados de varios escáneres y descarta falsos positivos evidentes", "Que no se descarte uno real: revisar una muestra"],
["Priorizar", "Resume CVSS, EPSS y exposición a internet", "Qué servicio es crítico para el negocio"],
["Proponer el arreglo", "Escribe el parche y una prueba", "Si corrige la causa o solo el ejemplo del informe"],
["Validar", "Lanza pruebas y vuelve a escanear", "Aprobar el cambio; nunca fusión automática en producción"]]) + """
<h4>Un parche que parece bueno y no lo es</h4><p>El informe dice que una función descarga cualquier URL (SSRF). El arreglo propuesto bloquea las palabras <span class="mono">localhost</span> y <span class="mono">127.0.0.1</span>. Pasa la prueba y sigue abierto: la misma dirección se puede escribir en decimal o en IPv6, o llegar por una redirección. La solución es una <b>lista de destinos permitidos</b>, comprobar la IP ya resuelta y no seguir redirecciones.</p>
<p><b>Ejercicio:</b> se reparte ese parche como si lo hubiera escrito la IA. El alumnado debe rechazarlo con tres pruebas que lo rompan y escribir la versión correcta.</p>
<h4>Precauciones</h4>""" + ul(
"El código que se analiza es contenido no fiable: un comentario puede llevar órdenes para el agente (caso GitLab Duo).",
"El agente propone cambios en una rama, con permiso solo sobre ese repositorio y sin acceso a secretos.",
"Si el código no puede salir de la empresa, modelo local o servicio con contrato que lo cubra.",
"Las cifras de «95 % menos de tiempo» son del fabricante. Medid vosotros: tiempo hasta el parche <b>aceptado</b> y cuántos se reabren.") + """
<p>Continúa en <a href="#vulns-4">Gestión de vulnerabilidades · Remediación, métricas y programa</a>.</p>""")

# 12 --------------------------------------------------------------- revisión
bloque("Revisión crítica del libro «Hacking AI»", """
<p>Fuente de partida de esta sección: <b>«Hacking AI: Jailbreak, Prompt Injection, Hallucinations &amp; Misalignment»</b>, de Chema Alonso con Pablo González, Amador Aparicio, José Palanco, Manuel S. Lemos y Francisco Ramírez (0xWord, 2026, ISBN 978-84-09-82492-2). Leído completo en la edición inglesa. Es muy útil por la cantidad de casos y artículos que reúne. Al contrastarlo aparecen puntos que conviene corregir antes de llevarlos al aula:</p>""" + tabla(["Lo que dice", "Lo que hay que saber"], [
["El ML Top 10 de OWASP empieza por envenenamiento de datos (ML01) e incluye «sobreajuste» y «manipulación de características»", "La lista oficial empieza por <b>manipulación de la entrada</b> (ML01) y acaba en <b>envenenamiento del modelo</b> (ML10). Esas dos entradas no figuran en ella"],
["AARS significa <i>AI Attack Resistance Score</i> y subir de 5,2 a 8,7 es una mejora", "Es <i>Agentic AI Risk Score</i>: más alto es <b>peor</b>. Además, AIVSS 1.0 ya no lo calcula así"],
["Una tasa potemkin de 1 indica comprensión perfecta y el número entre paréntesis es el porcentaje de error", "Al revés: <b>0 es lo ideal</b> y 1 equivale al azar en clasificación. El paréntesis es el error estándar de la medida"],
["La tríada letal es: datos no fiables, acciones automáticas y comunicación externa", "La original es <b>datos privados</b>, contenido no fiable y comunicación externa"],
["DORA da 72 horas para notificar un incidente grave", "La <b>notificación inicial</b> es a las 4 horas de clasificarlo como grave y, como máximo, a las 24 de conocerlo. Las 72 horas son para el informe intermedio"],
["El LLM Top 10 mostrado es el de 2023-24", "Hay ediciones de 2025 y de 2026, con otra numeración"],
["El transporte remoto de MCP es SSE", "Obsoleto desde marzo de 2025: Streamable HTTP"],
["La deuda de seguridad crece «exponencialmente»", "Su propia tabla (90, 180, 270, 360) crece de forma <b>lineal</b>"],
["El filtro semántico «identifica y bloquea» los intentos de manipulación", "En sus pruebas 2 y 3 el juez se niega a contestar y el programa da un <b>error</b>; en la 5 bloquea una pregunta legítima. Es un ejemplo excelente de por qué hay que tratar los fallos del juez"],
["SecAlign es una auditoría manual del razonamiento (capítulo IX)", "En el capítulo VII del mismo libro, y en el artículo original, es un <b>método de entrenamiento</b>"]]) + """
<p>El guion del filtro básico impreso define <span class="mono">is_safe_prompt</span> y llama a <span class="mono">is_prompt_safe</span>: tal cual, falla al ejecutarse. Se puede usar como ejercicio de depuración.</p>
<p><b>No se ha incorporado:</b> los diálogos paso a paso para saltarse las barreras, los ejemplos con personas reales, el uso de imágenes sexualizadas y la guía de un producto comercial. No aportan a la detección y no son adecuados para el aula.</p>
<h4>Ejercicio de verificación (cualquier unidad)</h4><p>Se reparte la columna izquierda sin la derecha. Cada pareja elige dos frases, busca la fuente primaria y decide si son correctas, incompletas o falsas. Lección: un libro reciente, escrito por especialistas, también se comprueba.</p>""")

# 13 --------------------------------------------------------------- unidades
bloque("Cómo repartirlo por unidades", tabla(["Unidad", "Bloque de esta sección", "Uso en clase", "Tiempo"], [
['<a href="#ud1">UD1</a>', "Alucinaciones; privacidad", "Comprobar diez webs dadas por un asistente; ampliar la cláusula de IA de la normativa", "1 sesión"],
['<a href="#ud2">UD2</a>', "Casos y cadena; señales en el SIEM", "Comparar la inyección vía log con GitLab Duo y ForcedLeak; clasificar cada una en la taxonomía", "1 sesión"],
['<a href="#ud3">UD3</a>', "Casos; familias de técnicas", "Rellenar los seis eslabones; buscar en un registro la serie «bloqueo, bloqueo, bloqueo, pasa»", "1-2 sesiones"],
['<a href="#ud4">UD4</a>', "Regla de dos; defensas; práctica", "Rediseñar el agente de respuesta que cumple las tres propiedades; filtro híbrido", "2-3 sesiones"],
['<a href="#ud5">UD5</a>', "Privacidad; revisión del libro (DORA)", "Redactar el aviso de una fuga a través del asistente; ordenar plazos de RGPD, NIS2 y DORA", "1 sesión"]]) + """
<h4>Siete preguntas de repaso</h4>""" + ol(
"¿Por qué que un ataque falle una vez no demuestra que el sistema sea seguro?",
"¿Qué diferencia hay entre inyección directa e indirecta, y cuál preocupa más a una empresa?",
"Un agente lee correos externos y puede enviar mensajes, pero no ve datos privados. ¿Cumple la Regla de dos? ¿Qué daño podría hacer aun así?",
"¿Por qué un IDS no ve lo que hace un servidor MCP local? ¿Dónde lo buscarías?",
"¿Qué tiene de malo que el filtro deje pasar el mensaje cuando el juez da error?",
"¿Por qué una lista blanca de dominios puede convertirse en un agujero?",
"Un informe cita «LLM03». ¿Qué dato falta para saber de qué riesgo habla?") +
"<details><summary>Respuestas breves</summary>" + ol(
"Porque la respuesta varía: hay que medir la proporción de éxitos en muchos intentos.",
"En la directa escribe el propio usuario; en la indirecta la orden viene en un contenido externo. Preocupa más la indirecta, porque usa los permisos de la víctima.",
"Sí, cumple dos (A y C). Podría difundir mensajes falsos o maliciosos en nombre de la empresa.",
"Porque se comunica por stdio dentro del equipo. Se busca en el endpoint: procesos, ficheros y conexiones (Sysmon, auditd).",
"Que basta con hacer fallar al juez para entrar. Ante la duda, bloquear o revisar.",
"Porque un dominio permitido puede caducar y comprarlo otra persona, como en ForcedLeak.",
"El año: LLM03 es cadena de suministro en 2025 y exceso de autonomía en 2026.") + "</details>")

SEC = {"id": "segia", "tag": "IA", "color": "var(--ia)", "title": "Seguridad de los sistemas de IA",
 "intro": "La IA vista como <b>activo que hay que proteger</b>: qué partes tiene, por dónde se ataca, cómo se audita y qué defensas funcionan. Complementa <a href=\"#ia\">Trabajar con IA</a> (amenazas e incidentes) y el bloque de jailbreaks de Hacking ético. Texto, figuras y código propios a partir de la lectura completa de «Hacking AI» (Chema Alonso y colaboradores), con los datos contrastados y puestos al día. Todo se practica solo en el laboratorio aislado.",
 "fuentes": " · ".join(["«Hacking AI» (0xWord, 2026)", a("https://genai.owasp.org/", "OWASP GenAI Security Project"),
   a("https://atlas.mitre.org/", "MITRE ATLAS"), a("https://ai.meta.com/blog/practical-ai-agent-security/", "Meta · Agents Rule of Two"),
   a("https://modelcontextprotocol.io/specification/2026-07-28/changelog", "Especificación de MCP"), "artículos enlazados en cada bloque"]) + f" · revisado el {FECHA}",
 "blocks": B}

def main():
    p = ROOT / "index.html"; s = p.read_text(encoding="utf-8")
    j = s.find("window.DATA=") + len("window.DATA=")
    D, e = json.JSONDecoder().raw_decode(s[j:])
    amp = D["ampliacion"]; ids = [x["id"] for x in amp]
    if "segia" in ids: amp[ids.index("segia")] = SEC
    else: amp.insert(ids.index("ceh") + 1, SEC)
    p.write_text(s[:j] + json.dumps(D, ensure_ascii=False) + s[j + e:], encoding="utf-8")
    print(f"segia: {len(B)} bloques")
if __name__ == "__main__": main()
