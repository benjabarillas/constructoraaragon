# -*- coding: utf-8 -*-
"""Avisa a Bing y otros buscadores (IndexNow) qué páginas cambiaron en el último push.
Uso, después de `git push`:   python3 indexnow.py            compara HEAD~1 con HEAD
                              python3 indexnow.py <commit>   compara ese commit con HEAD
                              python3 indexnow.py --prueba   solo muestra las URLs, no envía nada
Solo cuenta el contenido propio de cada página (título, descripción, datos estructurados y cuerpo):
un cambio de estilos o del pie de página no obliga a avisar todas las URLs."""
import json, re, subprocess, sys, time, urllib.error, urllib.request
from build import INDEXNOW
from data import SITE

HOST = SITE["url"].split("//")[1]

def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True, encoding="utf-8")

def contenido(commit, ruta):
    r = git("show", f"{commit}:{ruta}")
    if r.returncode: return None  # la página no existía en ese commit
    t = r.stdout
    cabeza = re.findall(r'<title>.*?</title>|<meta name="description"[^>]*>|<script type="application/ld\+json">.*?</script>', t, re.S)
    cuerpo = re.search(r"<main.*?</main>", t, re.S)
    # texto, enlaces y fotos; sin clases, estilos ni versiones de archivos
    c = re.sub(r"<svg.*?</svg>", "", cuerpo.group() if cuerpo else "", flags=re.S)
    datos = [d for d in re.findall(r'\b(?:href|src|alt)="([^"]*)"', c) if "wa.me/" not in d]
    return cabeza, datos, " ".join(re.sub(r"<[^>]+>", " ", c).split())

def cambiadas(desde):
    rutas = git("diff", "--name-only", desde, "HEAD", "--", "docs").stdout.split("\n")
    urls = []
    for r in rutas:
        if r.endswith("/index.html") and contenido(desde, r) != contenido("HEAD", r):
            urls.append(SITE["url"] + r[len("docs"):-len("index.html")])
    return urls

def publicado():
    """Espera a que GitHub Pages tenga en línea el archivo de la clave."""
    for _ in range(30):
        try:
            req = urllib.request.Request(f"{SITE['url']}/{INDEXNOW}.txt", headers={"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"})
            if urllib.request.urlopen(req, timeout=10).read().decode().strip() == INDEXNOW: return True
        except (urllib.error.URLError, TimeoutError): pass
        time.sleep(10)
    return False

def main():
    args = [a for a in sys.argv[1:] if a != "--prueba"]
    desde = args[0] if args else "HEAD~1"
    if git("rev-parse", "--verify", desde).returncode: sys.exit(f"No existe el commit {desde}")
    urls = cambiadas(desde)
    print(len(urls), "URLs con cambios de contenido")
    if "--prueba" in sys.argv: print("\n".join(urls)); return
    if not urls: return
    if not publicado(): sys.exit("La clave todavía no está en línea. Vuelve a intentarlo en unos minutos.")
    datos = {"host": HOST, "key": INDEXNOW, "keyLocation": f"{SITE['url']}/{INDEXNOW}.txt", "urlList": urls}
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=json.dumps(datos).encode(), headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        print("IndexNow respondió", urllib.request.urlopen(req, timeout=30).status)
    except urllib.error.HTTPError as x:
        sys.exit(f"IndexNow rechazó el envío: {x.code} {x.read().decode()[:300]}")

if __name__ == "__main__":
    main()
