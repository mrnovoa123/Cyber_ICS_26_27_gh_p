# MP5021 · Incidentes de Ciberseguridad — web del módulo

Web didáctica del módulo **MP5021 Incidentes de Ciberseguridade** (Curso de Especialización, IES Chan do Monte, 2026/2027). Dos versiones generadas de una misma fuente, en HTML autocontenido (sin dependencias que compilar).

| Fichero | Versión | URL al desplegar |
|---|---|---|
| `index.html` | **Profesorado** — todo + correcciones, decisiones, soluciones, prácticas y resumen operativo (con verja de contraseña) | `/` |
| `alumnado/index.html` | **Alumnado** — sin soluciones ni notas docentes; UD1 y UD2 desarrolladas | `/alumnado/` |

Ambas versiones salen de la **misma fuente** (`window.DATA` + motor JS). **Solo se edita `index.html`** (profesorado) y después se regenera la de alumnado:

```bash
python3 build_alumnado.py
```

El script **elimina del fichero** (no solo oculta) todo lo docente: soluciones, correcciones y notas de profesorado, prácticas de aula de Moodle, resumen operativo, la sección «Uso indebido de la IA», la verja de contraseña y el desarrollo detallado de las unidades no publicadas (hoy se publican la UD1 y la UD2; se cambia en `PUBLICADAS`). Si encuentra contenido docente que no sabe quitar, se detiene con un error en vez de generar el fichero.

Incluye laboratorio (Proxmox en aula + Vagrant en casa, red `172.21.10.0/24`, Debian 12), teoría por unidad, las 26 actividades con su capa de IA (ruta · riesgo · control) y la evaluación. Interruptor de "Capa IA" y tema claro/oscuro incorporados.

## Desplegar en Netlify (rápido)
1. Entra en app.netlify.com → **Add new site → Deploy manually**.
2. Arrastra **esta carpeta** (o el .zip). Home = profesorado (con contraseña); alumnado en `/alumnado/`.

## Desplegar con GitHub + Netlify (auto-despliegue)
1. Crea un repositorio (recomendado **privado**) y sube estos ficheros.
2. En Netlify: **Add new site → Import an existing project → GitHub**, elige el repo.
   - Build command: *(vacío)* · Publish directory: `.`
3. Cada `git push` vuelve a desplegar solo.

> **Nota de privacidad:** la raíz (profesorado) lleva una verja de contraseña por JavaScript, que **no es seguridad real** (el contenido viaja en el HTML). Para proteger de verdad las soluciones y notas docentes: entregar al alumnado solo `alumnado/`, o publicar el profesorado en un sitio/repo aparte no enlazado, o usar contraseña de sitio de Netlify (plan de pago).

## Recursos de ciberseguridad (sección pública)
La sección **Recursos** (organismos, normativa, herramientas, plataformas, cursos, certificaciones, vídeos, noticias, empresas) sale de **`recursos.json`**. Para añadir recursos: editar ese fichero (con `"alta": "AAAA-MM-DD"` para que salga como «nuevo» 60 días) y ejecutar:

```bash
python3 sync_recursos.py                                   # profesorado (index.html)
python3 build_alumnado.py                                  # regenera alumnado (la sección se conserva)
python3 publicar_alumnado.py                               # copia la de alumnado a los dos repos públicos
```
Para que un recurso (o un grupo entero) sea **solo de profesorado**, añade `"profe": true` a la ficha o a la categoría: se ve en la web de profesorado y desaparece del build de alumnado y de la réplica de mrnovoa-dev.

## Secciones de contenido en ficheros
`contenidos/*.html` guarda secciones largas de teoría; se insertan en la web con
`python3 insertar_seccion.py <index.html> ud2 "<título>" contenidos/<fichero>.html "<sección anterior>"`
(también en la réplica de mrnovoa-dev). La versión lista para pegar en el libro de Moodle está en `moodle/` (los capítulos «Recursos» y «Notas» se regeneran con `python3 moodle/gen_moodle_capitulos.py`).

## Notas (fundamentos de ciberseguridad)
Sección «Notas» bajo Recursos: 17 temas con gráficos SVG propios, tablas, glosario y repaso. Fuente: `gen_notas.py` (texto y gráficos) → `notas.json`.
Flujo: `python3 gen_notas.py && python3 sync_notas.py` (profesorado), `python3 build_alumnado.py && python3 sync_notas.py alumnado/index.html` y `python3 sync_notas.py ../ciber_cdm_ic_apuntes/index.html`. Es contenido público.

## Ampliación «Seguridad de los sistemas de IA» (profesorado y alumnado)
Fuente: `gen_seguridad_ia.py` (texto y figuras) y `contenidos/codigo/` (guiones de la práctica). Flujo: `python3 gen_seguridad_ia.py`. El build de alumnado conserva esta sección sin los bloques `profe=True` ni lo marcado con `<!--p-->…<!--/p-->` (`solo_profe.py`); el resto de la Ampliación se elimina.

## Publicar en los repositorios públicos
`python3 build_alumnado.py && python3 publicar_alumnado.py` copia `alumnado/` a `mrnovoa-dev/Ciber_CDM_IC_apuntes` y `mrnovoa123/Cyber_ICS_26_27_gh`, y se detiene si detecta contenido docente. **No copiar nunca el `index.html` de la raíz**: el 30-12-2026 se publicó así por error la versión de profesorado y se restauró el 31.
