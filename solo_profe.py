"""Marcas para que un mismo HTML sirva a las dos webs (las usan build_alumnado.py y sync_recursos.py).

  <!--p-->texto<!--/p-->   solo profesorado: se borra en alumnado
  <!--a texto a-->         solo alumnado: en profesorado es un comentario invisible
"""
import json, re

def para_alumnado(h):
    h = re.sub(r"<!--p-->.*?<!--/p-->", "", h, flags=re.S)
    h = re.sub(r"<!--a (.*?) a-->", r"\1", h, flags=re.S)
    assert "<!--p" not in h and "<!--/p" not in h and "<!--a " not in h, "marca sin cerrar"
    return h

def segia_alumnado(sec):
    """Sección «Seguridad de los sistemas de IA» sin los bloques «profe» y con los enlaces renumerados."""
    sec = json.loads(json.dumps(sec))
    nuevos, quedan = {}, []
    for i, b in enumerate(sec["blocks"]):
        if b.pop("profe", False):
            continue
        nuevos[i] = len(quedan)
        quedan.append(b)
    def enlaces(h):
        return re.sub(r'#segia-(\d+)', lambda m: f"#segia-{nuevos[int(m[1])]}", h)   # KeyError = enlace a un bloque docente
    for b in quedan:
        b["html"] = enlaces(para_alumnado(b["html"]))
        if "h_alumno" in b:
            b["h"] = b.pop("h_alumno")
    sec["blocks"] = quedan
    sec["intro"] = para_alumnado(sec["intro"])
    return sec, enlaces
