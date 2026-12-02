#!/usr/bin/env python3
"""Genera los capítulos de Moodle «Recursos» y «Notas» desde recursos.json y notas.json."""
import json,html
BASE="https://mrnovoa-dev.github.io/Ciber_CDM_IC_apuntes/"
def link(a,t): return f'<a href="{BASE}#{a}" target="_blank" rel="noopener">{t}</a>'
BTN='style="display:inline-block;background:#3d6b9e;color:#fff;padding:8px 16px;border-radius:6px;text-decoration:none"'
R=json.load(open('recursos.json'))
cats=[c for c in R['cats'] if not c.get('profe')]
def n(c): return len([i for i in c.get('items',[]) if not i.get('profe')])
li=''.join(f'<li>{link("recursos-"+c["id"],html.escape(c["h"]))}'+(f' ({n(c)})' if n(c) else '')+'</li>' for c in cats)
rec=f'''<!-- Capítulo «Recursos de ciberseguridad» para el libro (Moodle). Generado por moodle/gen_moodle_capitulos.py -->
<p>Catálogo de recursos externos del módulo, agrupado por temática y con buscador: organismos y CERT, normativa, herramientas del laboratorio, forense y análisis de malware, OSINT, privacidad, plataformas de práctica, cursos, certificaciones, vídeos, noticias y empresas. Se actualiza a menudo; los recursos recientes llevan la etiqueta <b>nuevo</b>.</p>
<p><a href="{BASE}#recursos" target="_blank" rel="noopener" {BTN}><b>Abrir los recursos en la web del módulo</b></a></p>
<p>Grupos:</p><ul>{li}</ul>
<div style="background:#fbeee9;border-left:4px solid #c0563b;padding:8px 12px;margin:10px 0">Las herramientas ofensivas, los mapas de ataques y las muestras de malware se usan solo con fines formativos, en el laboratorio aislado o en plataformas que lo autorizan expresamente. Nunca contra sistemas de terceros.</div>
<div style="background:#eef3f9;border-left:4px solid #3d6b9e;padding:8px 12px;margin:10px 0">Antes de instalar una herramienta de forense, consulta el grupo «Forense: qué herramientas están obsoletas o son de pago»: varias de las que aparecen en listas populares están abandonadas o son comerciales.</div>
'''
open('moodle/recursos_ciberseguridad.html','w').write(rec)
N=json.load(open('notas.json'))
nl=''.join(f'<li>{link("notas-"+b["id"],html.escape(b["h"]))}</li>' for b in N['bloques'])
nt=f'''<!-- Capítulo «Notas: fundamentos de ciberseguridad» para el libro (Moodle). Generado por moodle/gen_moodle_capitulos.py -->
<p>Resumen visual de los fundamentos de ciberseguridad que sostienen el módulo: conceptos, tipos de ataque, criptografía, redes, identidad, forense, continuidad y herramientas, con esquemas propios, tablas, glosario y preguntas de repaso. Es material de consulta para repasar antes de cada unidad.</p>
<p><a href="{BASE}#notas-{N['bloques'][0]['id']}" target="_blank" rel="noopener" {BTN}><b>Abrir las notas en la web del módulo</b></a></p>
<p>Temas ({len(N['bloques'])}):</p><ul>{nl}</ul>
'''
open('moodle/notas_fundamentos.html','w').write(nt)
print(len(cats),'grupos;',len(N['bloques']),'notas')
