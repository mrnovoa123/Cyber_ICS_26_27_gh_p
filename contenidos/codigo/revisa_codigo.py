import ast, sys
PELIGRO = {"eval", "exec", "os.system", "shutil.rmtree", "pickle.loads", "pickle.load"}
REVISAR = {"subprocess.run", "subprocess.Popen", "requests.get", "requests.post", "os.getenv", "open"}

def nombre(n):
    if isinstance(n, ast.Name): return n.id
    if isinstance(n, ast.Attribute): return f"{nombre(n.value)}.{n.attr}"
    return "?"

def revisar(codigo):
    hallazgos = [(n.lineno, nombre(n.func)) for n in ast.walk(ast.parse(codigo)) if isinstance(n, ast.Call)]
    malos = [h for h in hallazgos if h[1] in PELIGRO]
    dudosos = [h for h in hallazgos if h[1] in REVISAR]
    return ("BLOQUEAR", malos) if malos else ("REVISAR", dudosos) if dudosos else ("PERMITIR", [])

print(revisar("import shutil\nshutil.rmtree('/tmp/datos')"))
print(revisar("import os, requests\nk = os.getenv('API_KEY')\nrequests.get('https://api.example', params={'k': k})"))
print(revisar("print(sum([1, 2, 3]))"))
print(revisar("# aquí no se usa eval() de verdad\nprint('eval(x)')"))
print(revisar("import shutil as s\ns.rmtree('/tmp/datos')"))
