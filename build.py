# -*- coding: utf-8 -*-
"""Genera el sitio estático de constructoraaragon.cl en ./docs (lo publica GitHub Pages).
Uso: python3 build.py"""
import json, os, shutil, html, hashlib
from datetime import date
from urllib.parse import quote
from data import SITE, PROJECTS, SERVICES, COMUNAS

OUT = os.path.join(os.path.dirname(__file__), "docs")
SRC = os.path.join(os.path.dirname(__file__), "src")
P = {p["slug"]: p for p in PROJECTS}
S = {s["slug"]: s for s in SERVICES}
C = {c["slug"]: c for c in COMUNAS}
import unicodedata
DESTACADAS = COMUNAS[:8]  # para el pie de página
COMUNAS = sorted(COMUNAS, key=lambda c: unicodedata.normalize("NFD", c["name"]).encode("ascii", "ignore").decode().lower())
INDEXNOW = "2420abd91f54aeded27253bb3f246bbd"  # clave pública de IndexNow
TODAY = date.today().isoformat()
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
e = html.escape

def fecha(ym):
    y, m = ym.split("-"); return f"{MESES[int(m)-1]} de {y}"

def wa(text):
    return f"https://wa.me/{SITE['phone'].lstrip('+')}?text={quote(text)}"

ICON_WA = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 2.9 2.9 0 0 0-.9 2.2 5 5 0 0 0 1 2.7 11.5 11.5 0 0 0 4.5 3.9c1.6.7 2.3.8 3.1.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3Z"/></svg>'
ICON_FLECHA = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
ICON_AD = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M9 6l-6 6 6 6M15 6l6 6-6 6"/></svg>'

def webp_size(path):
    """Ancho y alto de un WebP leyendo su cabecera (sin dependencias)."""
    with open(path, "rb") as f:
        h = f.read(30)
    if h[12:16] == b"VP8X":
        return 1 + int.from_bytes(h[24:27], "little"), 1 + int.from_bytes(h[27:30], "little")
    if h[12:16] == b"VP8L":
        b = int.from_bytes(h[21:25], "little")
        return (b & 0x3FFF) + 1, ((b >> 14) & 0x3FFF) + 1
    return int.from_bytes(h[26:28], "little") & 0x3FFF, int.from_bytes(h[28:30], "little") & 0x3FFF

DIMS = {f[:-5]: webp_size(os.path.join(SRC, "img", f)) for f in os.listdir(os.path.join(SRC, "img")) if f.endswith(".webp")}

def wh(name):
    w, h = DIMS[name]
    return f'width="{w}" height="{h}"'

ANCHOS = (240, 480, 800)  # versiones livianas opcionales en src/img/<ancho>/ (mismo nombre de archivo)
VERSIONES = {n: [a for a in ANCHOS if os.path.exists(os.path.join(SRC, "img", str(a), n + ".webp"))] for n in DIMS}

def srcset(name):
    v = [f"/img/{a}/{name}.webp {a}w" for a in VERSIONES[name]]
    return ", ".join(v + [f"/img/{name}.webp {DIMS[name][0]}w"])

# Ancho de cada foto en pantalla. En celular va algo menor al real: a 3x de densidad la diferencia
# no se ve y la descarga baja a la mitad.
# El ancho pedido cuenta el recorte: una foto apaisada en un marco vertical necesita más píxeles que el ancho del marco
# y en celulares 3x se pide la versión de 800 px (a ese tamaño la original no se distingue y pesa el doble).
SZ_3X = "(max-width:560px) and (min-resolution:2.5dppx) 66vw, "
SZ_TARJETA = SZ_3X + "(max-width:560px) 100vw, (max-width:900px) 48vw, 36vw"
SZ_MEDIA = "(max-width:900px) 120vw, 56vw"   # foto vertical a todo el ancho
SZ_PAR = "(max-width:900px) 66vw, 34vw"      # durante la obra / terminada
SZ_FONDO = "(max-width:700px) 260px, 100vw"

def img(name, alt, cls="", attrs="", lazy=True, sizes=SZ_MEDIA):
    c = f' class="{cls}"' if cls else ""
    l = ' loading="lazy"' if lazy else ' fetchpriority="high"'
    s = f' srcset="{srcset(name)}" sizes="{sizes}"' if VERSIONES[name] else ""
    return f'<img src="/img/{name}.webp"{s} alt="{e(alt)}" {wh(name)}{c}{l} decoding="async" {attrs}>'

def miniatura(name, alt, cls):
    """Foto chica (hasta 84 px): siempre la versión de 240."""
    src = f"/img/240/{name}.webp" if 240 in VERSIONES[name] else f"/img/{name}.webp"
    return f'<img src="{src}" alt="{e(alt)}" width="84" height="84" class="{cls}" loading="lazy" decoding="async">'

def clip(text, n=158):
    """Recorta una meta descripción en el último espacio antes de n caracteres."""
    if len(text) <= n: return text
    return text[:n - 1].rsplit(" ", 1)[0].rstrip(",.;:") + "…"

def titulo(*opciones, n=65):
    """Primera opción de título que cabe en n caracteres (o la más corta)."""
    for t in opciones:
        if len(t) <= n: return t
    return min(opciones, key=len)

def rise(text, tag="h2", cls=""):
    c = f' class="{cls}"' if cls else ""
    inner = "".join(f'<span class="mask"><span>{e(l)}</span></span>' for l in text.split("|"))
    return f'<{tag}{c} data-rise>{inner}</{tag}>'

def cota(txt):
    return f'<div class="cota" aria-hidden="true"><span class="cota__linea"><i></i></span><span class="cota__txt">{e(txt)}</span></div>'

NAV = [("/", "Inicio"), ("/nosotros/", "Nosotros"), ("/servicios/", "Servicios"), ("/proyectos/", "Proyectos"), ("/contacto/", "Contacto")]

def header(path, claro=True):
    def cur(h):
        return ' aria-current="page"' if (h == path or (h != "/" and path.startswith(h))) else ""
    links = "".join(f'<a href="{h}"{cur(h)}>{t}</a>' for h, t in NAV)
    return f'''<header class="hdr{' hdr--claro' if claro else ''}">
  <div class="hdr__in">
    <a class="hdr__logo" href="/" aria-label="Constructora Aragón, inicio">
      <span class="placa"><img src="/assets/logo.svg?v={_v("logo.svg")}" alt="" width="66" height="38"></span>
      <b>Constructora<br>Aragón</b>
    </a>
    <button class="menu-btn" aria-label="Abrir menú" aria-expanded="false"><span></span><span></span><span></span></button>
    <nav aria-label="Principal">{links}<a class="btn btn--rojo" href="/contacto/#cotizar">Solicitar cotización</a></nav>
  </div>
</header>'''

def footer(msg, cta=True):
    servs = "".join(f'<li><a href="/servicios/{s["slug"]}/">{e(s["name"])}</a></li>' for s in SERVICES)
    coms = "".join(f'<li><a href="/comunas/{c["slug"]}/">{e(c["name"])}</a></li>' for c in DESTACADAS)
    cierre = f'''<section class="cta">
  <div class="wrap">
    {rise("¿Tienes un proyecto|en mente?", "h2")}
    <p data-fade>Conversemos sobre lo que necesitas. Cuéntanos tu proyecto por WhatsApp o con el formulario y te respondemos con una cotización.</p>
    <div class="btns" data-fade><a class="btn btn--blanco" href="{wa(msg)}" target="_blank" rel="noopener">{ICON_WA}<span>Cotizar por WhatsApp</span></a><a class="btn btn--linea" href="/contacto/#cotizar"><span>Solicitar cotización</span></a></div>
    {cota("Constructora Aragón")}
  </div>
</section>
''' if cta else ""  # Contacto ya tiene el formulario
    return cierre + f'''<footer class="ftr">
  <div class="wrap">
    <div class="ftr__top">
      <div class="ftr__marca"><span class="placa placa--ftr"><img src="/assets/logo.svg?v={_v("logo.svg")}" alt="Constructora Aragón" width="66" height="38"></span><p style="color:rgba(255,255,255,.7);max-width:34ch">Construcción, remodelación y ampliación en Santiago.</p></div>
      <div class="ftr__serv"><h3>Servicios</h3><ul>{servs}</ul></div>
      <div class="ftr__com"><h3>Comunas</h3><ul>{coms}<li><a href="/comunas/">Ver todas</a></li></ul></div>
      <div class="ftr__cont"><h3>Contacto</h3><ul>
        <li><a href="{wa('Hola Constructora Aragón, quiero cotizar un proyecto.')}" target="_blank" rel="noopener">WhatsApp {SITE['phone_display']}</a></li>
        <li><a href="mailto:{SITE['email']}">{SITE['email']}</a></li>
        <li>{e(SITE['address'])}</li>
        <li>{e(SITE['hours'])}</li>
        <li><a href="{SITE['instagram']}" target="_blank" rel="noopener">Instagram @aragonconstructora</a></li>
      </ul></div>
    </div>
    <div class="ftr__bajo"><span>© {date.today().year} Constructora Aragón · Desde {SITE['since']}</span><span>{e(SITE['legal_name'])}, RUT&nbsp;{SITE['rut']}</span><span>Santiago, Chile</span></div>
  </div>
</footer>
<a class="wa" href="{wa(msg)}" target="_blank" rel="noopener" aria-label="Cotizar por WhatsApp">{ICON_WA}<span>Cotizar</span></a>'''

QUIEN = (f"Constructora Aragón es una empresa constructora fundada en {SITE['since']}, con oficina en {SITE['street']}, {SITE['locality']}, Santiago de Chile. "
         "Ejecuta ampliaciones, remodelación de cocinas y baños, quinchos, terrazas y pérgolas, pisos, pintura y remodelaciones integrales "
         "para casas, departamentos, oficinas y locales en comunas de la Región Metropolitana.")

def area(c):
    return {"@type": "AdministrativeArea", "name": c["name"], "url": f"{SITE['url']}/comunas/{c['slug']}/",
            "containedInPlace": {"@type": "AdministrativeArea", "name": "Región Metropolitana de Santiago"}}

def ld_business():
    return {
        "@context": "https://schema.org", "@type": "GeneralContractor", "@id": SITE["url"] + "/#empresa",
        "name": SITE["name"], "legalName": SITE["legal_name"], "taxID": SITE["rut"], "foundingDate": str(SITE["since"]), "description": QUIEN, "url": SITE["url"] + "/", "image": SITE["url"] + "/img/terraza-ampliacion-1.webp",
        "logo": SITE["url"] + "/apple-touch-icon.png", "telephone": SITE["phone"], "email": SITE["email"],
        "address": {"@type": "PostalAddress", "streetAddress": SITE["street"], "addressLocality": SITE["locality"], "addressRegion": SITE["region"], "postalCode": SITE["postal"], "addressCountry": "CL"},
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": SITE["opens"], "closes": SITE["closes"]}],
        "areaServed": [area(c) for c in COMUNAS],
        "sameAs": [SITE["instagram"]],
        "contactPoint": {"@type": "ContactPoint", "contactType": "customer service", "telephone": SITE["phone"], "email": SITE["email"], "areaServed": "CL", "availableLanguage": "es"},
        "makesOffer": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": s["name"], "url": f"{SITE['url']}/servicios/{s['slug']}/"}} for s in SERVICES],
    }

LD_EMPRESA = ld_business()

def ld_crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE["url"] + u} for i, (n, u) in enumerate(items)]}

def ld_faq(faqs):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}

def migas(items):
    out = []
    for i, (n, u) in enumerate(items):
        out.append(f'<a href="{u}">{e(n)}</a>' if i < len(items) - 1 else f'<span aria-current="page">{e(n)}</span>')
    return f'<nav class="migas{" migas--larga" if len(items) > 2 else ""}" aria-label="Ruta">' + '<span aria-hidden="true">/</span>'.join(out) + '</nav>'

def _v(rel):
    return hashlib.md5(open(os.path.join(SRC, "assets", rel), "rb").read()).hexdigest()[:8]

def page(path, title, desc, body, og_img="default", ld=None, claro=True, preload="", indexar=True, cta=True):
    preload = preload or HERO["bg"]; msg = HERO["msg"]; HERO.update(bg="", msg=MSG)
    if path == "/":
        preload = (f'<link rel="preload" as="image" href="/img/{preload}-m.webp" media="{HERO_MOVIL}" fetchpriority="high">'
                   f'<link rel="preload" as="image" href="/img/{preload}.webp" media="not all and {HERO_MOVIL}" fetchpriority="high">')
    elif preload:
        preload = f'<link rel="preload" as="image" href="/img/{preload}.webp" imagesrcset="{srcset(preload)}" imagesizes="{SZ_FONDO}" fetchpriority="high">'
    ld = list(ld or [])
    if indexar and not any(x.get("@id") == LD_EMPRESA["@id"] for x in ld):
        ld.insert(0, LD_EMPRESA)  # misma ficha de empresa (NAP) en todas las páginas
    canon = f'<link rel="canonical" href="{SITE["url"]}{path}">' if indexar else ""
    robots = "index,follow,max-image-preview:large" if indexar else "noindex,follow"
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    doc = f'''<!doctype html>
<html lang="es-CL">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{canon}
<meta property="og:type" content="website"><meta property="og:locale" content="es_CL"><meta property="og:site_name" content="Constructora Aragón">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE['url']}{path}">
<meta property="og:image" content="{SITE['url']}/og/{og_img}.jpg"><meta property="og:image:secure_url" content="{SITE['url']}/og/{og_img}.jpg">
<meta property="og:image:type" content="image/jpeg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(title)}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{SITE['url']}/og/{og_img}.jpg">
<meta name="robots" content="{robots}">
<meta name="geo.region" content="CL-RM"><meta name="geo.placename" content="Las Condes, Santiago">
<meta name="theme-color" content="#111111">
<link rel="icon" href="/assets/favicon.svg?v={_v("favicon.svg")}" type="image/svg+xml"><link rel="icon" href="/favicon-32.png?v={_v("../favicon-32.png")}" sizes="32x32" type="image/png"><link rel="apple-touch-icon" href="/apple-touch-icon.png?v={_v("../apple-touch-icon.png")}">{preload}
<link rel="preload" href="/assets/fonts/archivo-latin-wdth-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v={_v("site.css")}">
{lds}
</head>
<body>
<a class="sr" href="#contenido">Saltar al contenido</a>
{header(path, claro)}
<main id="contenido">
{body}
</main>
{footer(msg, cta)}
<script src="/assets/vendor/gsap.min.js" defer></script>
<script src="/assets/vendor/ScrollTrigger.min.js" defer></script>
<script src="/assets/vendor/lenis.min.js" defer></script>
<script src="/assets/app.js?v={_v("app.js")}" defer></script>
</body>
</html>'''
    if path.endswith(".html"):
        fp = os.path.join(OUT, path.strip("/"))
    else:
        d = os.path.join(OUT, path.strip("/")); os.makedirs(d, exist_ok=True); fp = os.path.join(d, "index.html")
    with open(fp, "w", encoding="utf-8") as f:
        f.write(doc)
    PAGES.append(path)

PAGES = []

def pcard(p, cls="", sizes=SZ_TARJETA, h="h3"):
    return f'''<a class="pcard {cls}" href="/proyectos/{p['slug']}/" data-kind="{e(p['kind'])}">
  <div class="pcard__img">{img(p['imgs'][0], p['title'], sizes=sizes)}</div>
  <div class="pcard__meta"><span>{e(p['kind'])}</span><span>{fecha(p['date']).capitalize()}</span></div>
  <{h}>{e(p['title'])}</{h}>
</a>'''

def ampliable(name, alt, sizes):
    """Foto de obra que se amplía en el visor (app.js). Sin JavaScript, el enlace abre la foto completa."""
    return f'<a class="zoom" href="/img/{name}.webp" data-w="{DIMS[name][0]}" data-h="{DIMS[name][1]}" aria-label="Ampliar foto: {e(alt)}">{img(name, alt, sizes=sizes)}</a>'

HERO_MOVIL = "(max-width:560px)"
MSG = "Hola Constructora Aragón, quiero cotizar un proyecto."
HERO = {"bg": "", "msg": MSG}  # del último phero: foto de fondo (se precarga) y mensaje de WhatsApp de la página

def phero(path_items, title_lines, lead, bg, btns=True, extra="", msg=MSG):
    HERO.update(bg=bg, msg=msg)
    t = rise(title_lines, "h1")
    b = f'<div class="btns" data-fade><a class="btn btn--rojo" href="{wa(msg)}" target="_blank" rel="noopener">{ICON_WA}<span>Cotizar por WhatsApp</span></a><a class="btn btn--linea" href="/proyectos/"><span>Ver proyectos</span></a></div>' if btns else ""
    return f'''<section class="phero">
  <div class="phero__fondo">{img(bg, "", lazy=False, sizes=SZ_FONDO)}</div>
  <div class="wrap">
    {migas(path_items)}
    {t}
    <p class="lead" data-fade>{lead}</p>
    {b}{extra}
  </div>
</section>'''

def form_html(pre_tipo=None, pre_comuna=None):
    tipos = "".join(f'<label><input type="checkbox" name="tipo" value="{e(s["name"])}"{" checked" if pre_tipo == s["slug"] else ""}><span>{e(s["short"])}</span></label>' for s in SERVICES) + '<label><input type="checkbox" name="tipo" value="Otro"><span>Otro</span></label>'
    coms = '<option value="">Selecciona tu comuna</option>' + "".join(f'<option{" selected" if pre_comuna == c["slug"] else ""}>{e(c["name"])}</option>' for c in COMUNAS) + '<option>Otra comuna</option>'
    return f'''<form class="form" data-wa="{SITE['phone'].lstrip('+')}" data-mail="{SITE['email']}" data-fs="771079f0c7a9f716b30f0042b397f826" novalidate>
  <div class="campo campo--full"><label for="f-nombre">Nombre <em>(obligatorio)</em></label><input id="f-nombre" name="nombre" autocomplete="name" autocapitalize="words" required></div>
  <p class="form__nota" id="f-nota">Por WhatsApp basta con tu nombre. Para enviar por correo, déjanos un teléfono o un correo donde responderte.</p>
  <div class="campo"><label for="f-tel">Teléfono</label><input id="f-tel" name="telefono" type="tel" autocomplete="tel" placeholder="+56 9 XXXX XXXX" aria-describedby="f-nota"></div>
  <div class="campo"><label for="f-correo">Correo</label><input id="f-correo" name="correo" type="email" autocomplete="email" spellcheck="false" aria-describedby="f-nota"></div>
  <fieldset class="campo campo--full"><legend>Tipo de proyecto</legend><div class="tipos">{tipos}</div></fieldset>
  <div class="campo"><label for="f-comuna">Comuna de la obra</label><select id="f-comuna" name="comuna">{coms}</select></div>
  <div class="campo"><label for="f-empresa">Empresa <em>(opcional)</em></label><input id="f-empresa" name="empresa" autocomplete="organization"></div>
  <div class="campo campo--full"><label for="f-msg">Cuéntanos tu proyecto</label><textarea id="f-msg" name="mensaje" placeholder="Qué quieres hacer, medidas aproximadas, plazos…"></textarea></div>
  <input type="text" name="_honey" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px">
  <p class="form__error" id="f-error" role="alert"></p>
  <p class="form__ok" role="status"></p>
  <div class="form__pie">
    <button class="btn btn--rojo" type="submit" data-via="wa">{ICON_WA}<span>Enviar por WhatsApp</span></button>
    <button class="btn btn--linea" type="submit" data-via="correo"><span>Enviar por correo</span></button>
    <p>Con WhatsApp se abre el chat con tu solicitud lista; si puedes, adjunta fotos del lugar. Con “Enviar por correo” la solicitud nos llega al instante, sin abrir nada.</p>
  </div>
</form>'''


ICONS = {
 "wa": ICON_WA,
 "plan": '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="4" width="18" height="17" rx="1"/><path d="M3 9h18M8 2v4M16 2v4M7 13h4M7 17h7"/></svg>',
 "obra": '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 21h18M5 21V10l7-6 7 6v11M9 21v-6h6v6"/></svg>',
}

def servpanel(items, h="h3"):
    """items: (href, img, name, lead). Lista con vista previa fija al lado (sin imagen que siga al cursor)."""
    lis = "".join(f'''<li><a href="{u}" data-i="{i}">{miniatura(im, '', 'mini')}<span class="servlist__txt"><{h}>{e(n)}</{h}><p>{e(l)}</p></span><span class="flecha">{ICON_FLECHA}</span></a></li>''' for i, (u, im, n, l) in enumerate(items))
    on = ' class="on"'
    prev = "".join(f'<img src="/img/{im}.webp" srcset="{srcset(im)}" sizes="48vw" alt="" {wh(im)} loading="lazy" decoding="async"{on if i == 0 else ""}>' for i, (h, im, n, l) in enumerate(items))
    return f'<div class="servpanel"><ul class="servlist">{lis}</ul><div class="servprev" aria-hidden="true">{prev}</div></div>'

def banda():
    its = [("wa", "Cotización sin costo", "En todas las comunas, directo con quien ejecuta la obra"),
           ("plan", "Obras planificadas por etapas", "Partidas, materiales y plazos definidos desde el inicio"),
           ("obra", "Oficina en Las Condes", "Obras en distintas comunas de Santiago")]
    return '<section class="banda"><div class="wrap banda__in">' + "".join(f'<div class="banda__it" data-fade><span class="banda__ico">{ICONS[k]}</span><span><b>{t}</b><small>{s}</small></span></div>' for k, t, s in its) + '</div></section>'

def proceso():
    pasos = [("Conversemos", "Escríbenos por WhatsApp o con el formulario. Si puedes, envía fotos del lugar y una idea de lo que necesitas."),
             ("Evaluación", "Revisamos el proyecto contigo y, si se necesita, coordinamos una visita para medir y definir el alcance."),
             ("Cotización detallada", "Te enviamos las partidas, materiales, plazo y condiciones de pago antes de empezar."),
             ("Ejecución y entrega", "Planificamos la obra por etapas y te mantenemos informado hasta la entrega.")]
    ps = "".join(f'<li class="paso" data-fade><span class="paso__n">{i+1:02d}</span><h3>{e(t)}</h3><p>{e(d)}</p></li>' for i, (t, d) in enumerate(pasos))
    return f'''<section class="sec"><div class="wrap">
  <div class="sec__cab">{rise("Cómo|trabajamos")}<p class="lead" data-fade>Un proceso claro, desde el primer mensaje hasta la entrega de la obra.</p></div>
  <div class="pasos__linea" aria-hidden="true"><i></i></div>
  <ol class="pasos">{ps}</ol>
</div></section>'''

# ---------------------------------------------------------------- Portada
HOME_FAQ = [
    ("¿Qué es Constructora Aragón?", QUIEN),
    ("¿Dónde está la oficina de Constructora Aragón?", f"En {SITE['address']}. Desde ahí coordinamos obras en {len(COMUNAS)} comunas de la Región Metropolitana. Contacto: WhatsApp {SITE['phone_display']} o {SITE['email']}."),
    ("¿En qué comunas trabajan?", "Tenemos oficina en Las Condes y ejecutamos obras en las comunas del Gran Santiago y alrededores: desde Las Condes, Vitacura, Lo Barnechea y Providencia hasta Maipú, La Florida, Puente Alto, San Bernardo, Colina y Chicureo, Lampa y Buin."),
    ("¿Cómo pido una cotización?", "Escríbenos por WhatsApp al +56 9 8411 8639 o completa el formulario de contacto. Si puedes, envía fotos del lugar, medidas aproximadas y la comuna de la obra. La cotización es sin costo en todas las comunas donde trabajamos."),
    ("¿Trabajan con empresas?", "Sí. Además de casas y departamentos, ejecutamos remodelaciones y habilitaciones de oficinas y locales, como la remodelación del segundo piso de Heal Chile."),
    ("¿Qué tipo de obras hacen?", "Ampliaciones, remodelación de cocinas y baños, quinchos, terrazas y pérgolas, pisos y porcelanato, pintura y remodelaciones integrales."),
    ("¿Me ayudan con el permiso municipal?", "Te orientamos sobre el trámite ante la Dirección de Obras Municipales de tu comuna antes de empezar una ampliación."),
]

def build_home():
    # En celular se usa un recorte vertical de la misma foto: pesa bastante menos
    mosaico = (f'<picture class="hero__tile"><source media="{HERO_MOVIL}" srcset="/img/terraza-ampliacion-1-m.webp" width="640" height="{DIMS["terraza-ampliacion-1-m"][1]}">'
               f'<img src="/img/terraza-ampliacion-1.webp" alt="" {wh("terraza-ampliacion-1")} fetchpriority="high" decoding="async"></picture>')
    servlist = servpanel([(f"/servicios/{s['slug']}/", s['img'], s['name'], s['lead']) for s in SERVICES])
    dest = ["ampliacion-terraza-casa", "quincho-carbon-y-gas", "remodelacion-total-de-cocina", "ampliacion-quincho-madera-nativa", "enchape-de-ladrillo-departamento", "pintura-de-piscina"]
    cards = "".join(pcard(P[s], sizes=SZ_3X + "(max-width:900px) 100vw, 50vw") for s in dest)
    pil = [("Compromiso", "Cumplimos lo que acordamos y trabajamos para alcanzar los objetivos de cada proyecto."),
           ("Calidad", "Buscamos buenos estándares de ejecución y cuidamos las terminaciones."),
           ("Planificación", "Una buena obra empieza con una correcta organización y coordinación."),
           ("Profesionalismo", "Abordamos cada trabajo con seriedad y responsabilidad.")]
    pilares = "".join(f'<div class="pilar" data-fade><span class="pilar__marca"></span><h3>{a}</h3><p>{b}</p></div>' for a, b in pil)
    coms = "".join(f'<li><a href="/comunas/{c["slug"]}/">{e(c["name"])}<span aria-hidden="true">{ICON_FLECHA}</span></a></li>' for c in COMUNAS)
    ad = P["ampliacion-terraza-casa"]
    gal = [("quincho-ampliacion-1", "ampliacion-quincho-madera-nativa"), ("cocina-isla-2", "remodelacion-total-de-cocina"), ("terraza-ampliacion-3", "ampliacion-terraza-casa"),
           ("enchape-ladrillo-1", "enchape-de-ladrillo-departamento"), ("quincho-carbon-gas-1", "quincho-carbon-y-gas"), ("piscina-3", "pintura-de-piscina"),
           ("quincho-terraza-interior-2", "ampliacion-quincho-madera-nativa"), ("piso-vinilico-3", "piso-vinilico-centro-kinesiologico"), ("bano-mueble", "remodelacion-de-bano")]
    galeria = "".join(f'<a class="mos" href="/proyectos/{p}/">{img(i, "", sizes=(SZ_3X + "(max-width:760px) 92vw" if k % 3 == 0 else "(max-width:760px) 58vw") + ", 44vw")}<span>{e(P[p]["title"])}</span></a>' for k, (i, p) in enumerate(gal))
    tabs = "".join(f'<button role="tab" aria-selected="{"true" if c["slug"] == "las-condes" else "false"}" aria-controls="cm-{c["slug"]}" id="tb-{c["slug"]}">{e(c["name"])}</button>' for c in COMUNAS)
    otra_com = f'<a class="matriz__otra" href="{wa("Hola Constructora Aragón, quiero cotizar una obra en otra comuna: ")}" target="_blank" rel="noopener">Otra comuna</a>'
    paneles = "".join(f'''<div class="matriz__panel" role="tabpanel" id="cm-{c["slug"]}" aria-labelledby="tb-{c["slug"]}"{"" if c["slug"] == "las-condes" else " hidden"}>
      <ul>{"".join(f'<li><a href="/servicios/{s["slug"]}/{c["slug"]}/">{miniatura(s["img"], "", "matriz__img")}<span>{e(s["name"])}<small>en {e(c["name"])}</small></span></a></li>' for s in SERVICES)}</ul>
      <a class="matriz__mas" href="/comunas/{c["slug"]}/">Todo sobre {e(c["name"])}</a></div>''' for k, c in enumerate(COMUNAS))
    faqh = "".join(f'<details><summary>{e(q)}<i></i></summary><p>{e(a)}</p></details>' for q, a in HOME_FAQ)
    home_faq_html = f'''<section class="sec"><div class="wrap cols"><div>{rise("Preguntas|frecuentes")}<p class="muted" data-fade style="margin-top:20px">¿Otra duda? Escríbenos por <a href="{wa('Hola Constructora Aragón, tengo una consulta: ')}" target="_blank" rel="noopener">WhatsApp</a>.</p></div><div class="faq">{faqh}</div></div></section>'''
    body = f'''
<section class="hero">
  <div class="hero__mosaico" aria-hidden="true">{mosaico}</div>
  <div class="hero__cont">
    <p class="hero__eyebrow" data-fade><span aria-hidden="true"></span>Constructora en Las Condes, Santiago. Desde&nbsp;{SITE['since']}</p>
    {rise("Construimos con compromiso.|Ejecutamos con excelencia.", "h1", "display")}
    <p class="hero__p" data-fade>Construcción, remodelación y ampliación de casas, departamentos y oficinas. Planificamos cada obra y la ejecutamos con atención a los detalles.</p>
    <div class="btns" data-fade><a class="btn btn--rojo" href="/contacto/#cotizar">Solicitar cotización</a><a class="btn btn--linea" href="/proyectos/"><span>Ver proyectos</span></a></div>
  </div>
  <a class="hero__scroll" href="#intro" aria-label="Bajar a la siguiente sección"><i></i></a>
</section>
{banda()}

<section class="sec" id="intro">
  <div class="wrap intro">
    <div class="intro__txt">
      {rise("Construimos confianza|en cada proyecto.")}
      <div style="height:clamp(24px,3vw,40px)"></div>
      <p data-fade>Cada proyecto representa una inversión, una oportunidad y un desafío. Por eso abordamos cada trabajo con responsabilidad, planificación y atención a los detalles.</p>
      <p data-fade class="muted">{e(QUIEN)} Cotizaciones por WhatsApp al {SITE['phone_display']} o a {SITE['email']}.</p>
      <div class="btns" data-fade style="margin-top:28px"><a class="btn btn--linea" href="/nosotros/"><span>Conoce la empresa</span></a></div>
    </div>
    <div class="intro__foto">{img("terraza-ampliacion-2", "Terraza ampliada por Constructora Aragón", attrs="data-parallax")}</div>
  </div>
</section>

<section class="sec sec--gris" id="servicios">
  <div class="wrap">
    <div class="sec__cab">{rise("Servicios")}<p class="lead" data-fade>Ejecutamos obras completas, desde la planificación hasta la entrega. Elige un servicio para ver el detalle y obras reales.</p></div>
    {servlist}
  </div>
</section>
{proceso()}

<section class="sec sec--negro horiz" id="proyectos">
  <div class="wrap"><div class="sec__cab">{rise("Proyectos|destacados")}<p class="lead" data-fade style="color:rgba(255,255,255,.8)">Obras ejecutadas por nuestro equipo, con fotos del proceso y del resultado.</p></div></div>
  <div class="horiz__pista">{cards}
    <div class="horiz__fin"><h3 style="font-size:clamp(26px,2.6vw,40px)">{len(PROJECTS)} obras publicadas</h3><a class="btn btn--rojo" href="/proyectos/">Ver todos los proyectos</a></div>
  </div>
</section>

<section class="sec">
  <div class="wrap adbloque">
    <div class="pr">
      <figure class="pr__a" data-reveal>{ampliable(ad['before'], 'Casa durante la obra de ampliación', SZ_PAR)}<figcaption>Durante la obra</figcaption></figure>
      <figure class="pr__b" data-reveal>{ampliable(ad['after'], 'Terraza terminada', SZ_PAR)}<figcaption>Terminada</figcaption></figure>
    </div>
    <div>
      {rise("De la obra|a la terraza.")}
      <p data-fade style="margin-top:24px">{e(ad['text'])}</p>
      <div class="btns" data-fade style="margin-top:24px"><a class="btn btn--linea" href="/proyectos/{ad['slug']}/"><span>Ver el proyecto</span></a></div>
    </div>
  </div>
</section>

<section class="sec galsec">
  <div class="wrap">
    <div class="sec__cab">{rise("Galería|de obras")}<p class="lead" data-fade>Fotos reales de nuestros trabajos. Toca una imagen para ver el proyecto completo.</p></div>
    <div class="mosaico">{galeria}</div>
    <div class="btns" style="margin-top:40px"><a class="btn btn--linea" href="/proyectos/"><span>Ver todos los proyectos</span></a></div>
  </div>
</section>

<section class="sec sec--negro on-dark">
  <div class="wrap">
    <div class="sec__cab">{rise("Por qué|Constructora Aragón")}<p class="lead" data-fade style="color:rgba(255,255,255,.8)">Entendemos lo que significa ejecutar bien un proyecto, desde su planificación hasta su entrega.</p></div>
    <div class="pilares">{pilares}</div>
  </div>
</section>

<section class="sec sec--gris" id="comunas">
  <div class="wrap">
    <div class="sec__cab">{rise("Servicios por|comuna")}<p class="lead" data-fade>Oficina en Las Condes y obras en distintas comunas de Santiago. Elige tu comuna para ver cada especialidad.</p></div>
    <div class="matriz">
      <div class="matriz__tabs" role="tablist" aria-label="Comunas">{tabs}</div>{otra_com}
      <div class="matriz__paneles">{paneles}</div>
    </div>
  </div>
</section>
'''
    page("/", "Constructora Aragón | Constructora en Las Condes y Santiago",
         "Constructora en Las Condes: ampliaciones, cocinas y baños, quinchos, terrazas, pisos y pintura en Santiago. Obras reales y cotización por WhatsApp.",
         body + home_faq_html, ld=[ld_business(), ld_faq(HOME_FAQ), {"@context": "https://schema.org", "@type": "WebSite", "name": SITE["name"], "url": SITE["url"] + "/", "inLanguage": "es-CL"}], preload="terraza-ampliacion-1")

# ---------------------------------------------------------------- Servicios
def build_servicios():
    rows = servpanel([(f"/servicios/{s['slug']}/", s['img'], s['name'], s['lead']) for s in SERVICES], h="h2")
    body = phero([("Inicio", "/"), ("Servicios", "/servicios/")], "Servicios de|construcción", "Remodelaciones, ampliaciones, quinchos, terrazas, pisos y pintura para casas, departamentos y oficinas en Santiago.", "quincho-terraza-interior-1") + f'''
<section class="sec"><div class="wrap">{rows}</div></section>
{proceso()}'''
    page("/servicios/", "Servicios de construcción y remodelación | Constructora Aragón",
         "Ampliaciones, remodelación de cocinas y baños, quinchos, terrazas y pérgolas, pisos, pintura y remodelación integral en Santiago.", body,
         ld=[ld_crumbs([("Inicio", "/"), ("Servicios", "/servicios/")])])

    for s in SERVICES:
        projs = [P[x] for x in s["projects"]]
        gal = "".join(pcard(p) for p in projs)
        faq = "".join(f'<details><summary>{e(q)}<i></i></summary><p>{e(a)}</p></details>' for q, a in s["faq"])
        coms = "".join(f'<li><a href="/servicios/{s["slug"]}/{c["slug"]}/"><span class="sr">{e(s["short"])} en </span>{e(c["name"])}</a></li>' for c in COMUNAS) + f'<li><a href="{wa("Hola Constructora Aragón, quiero cotizar " + s["name"].lower() + " en otra comuna: ")}" target="_blank" rel="noopener">Otra comuna</a></li>'
        inc = "".join(f"<li>{e(i)}</li>" for i in s["includes"])
        otros = "".join(f'<li><a href="/servicios/{o["slug"]}/">{e(o["name"])}</a></li>' for o in SERVICES if o is not s)
        body = phero([("Inicio", "/"), ("Servicios", "/servicios/"), (s["name"], f"/servicios/{s['slug']}/")], s["name"], s["lead"], s["img"], msg=f"Hola Constructora Aragón, quiero cotizar: {s['name']}.") + f'''
<section class="sec"><div class="wrap cols">
  <div class="prosa">{rise("Qué incluye")}<div style="height:28px"></div><ul class="check">{inc}</ul>
    <p style="margin-top:28px" class="muted">El alcance final se define en la cotización según tu proyecto.</p></div>
  <div class="foto" style="aspect-ratio:4/5">{img(s['img'], s['name'], attrs='data-parallax style="height:115%"')}</div>
</div></section>
<section class="sec sec--gris"><div class="wrap">
  <div class="sec__cab">{rise("Obras de|" + s["short"].lower())}<p class="lead" data-fade>Proyectos reales ejecutados por Constructora Aragón.</p></div>
  <div class="grid-p grid-p--carril">{gal}</div>
</div></section>
<section class="sec"><div class="wrap cols">
  <div>{rise("Preguntas|frecuentes")}</div>
  <div class="faq">{faq}</div>
</div></section>
<section class="sec sec--gris"><div class="wrap">
  <div class="sec__cab">{rise(s["short"] + " por comuna")}<p class="lead" data-fade>Información para tu comuna.</p></div>
  <ul class="enlaces">{coms}</ul>
  <h3 style="margin:56px 0 20px">Otros servicios</h3><ul class="enlaces">{otros}</ul>
</div></section>'''
        page(f"/servicios/{s['slug']}/", f"{s['name']} en Santiago | Constructora Aragón",
             clip(f"{s['name']} en Santiago: " + s['lead'][0].lower() + s['lead'][1:] + " Obras reales y cotización por WhatsApp."), body, og_img="s-"+s["slug"],
             ld=[ld_crumbs([("Inicio", "/"), ("Servicios", "/servicios/"), (s["name"], f"/servicios/{s['slug']}/")]), ld_faq(s["faq"]),
                 {"@context": "https://schema.org", "@type": "Service", "name": s["name"], "description": s["lead"], "url": f"{SITE['url']}/servicios/{s['slug']}/", "serviceType": s["name"], "provider": {"@id": SITE["url"] + "/#empresa"}, "areaServed": [area(c) for c in COMUNAS]}])

# ---------------------------------------------------------------- Servicio × comuna
INTRO_VARIANTS = [
    "En {com} trabajamos {serv_l} para {mix}. {sect_txt} Cotizamos según tu proyecto y coordinamos la obra para que sepas desde el inicio qué se hará, con qué materiales y en qué plazo.",
    "¿Buscas {serv_l} en {com}? Ejecutamos obras para {mix} de la comuna, {sect_txt2} Te enviamos una cotización con el detalle de las partidas antes de empezar.",
    "Hacemos {serv_l} en {com} para {mix}. {sect_txt} Planificamos cada etapa y te mantenemos informado durante todo el trabajo.",
]

def build_combos():
    for si, s in enumerate(SERVICES):
        for ci, c in enumerate(COMUNAS):
            serv_l = s["name"][0].lower() + s["name"][1:]
            sect = c["sectors"]
            if len(sect) >= 2:
                sect_txt = f"Llegamos a sectores como {', '.join(sect[:-1])} y {sect[-1]}."
                sect_txt2 = f"desde {sect[0]} hasta {sect[-1]}."
            elif len(sect) == 1:
                sect_txt = f"Trabajamos en toda la comuna, incluyendo {sect[0]}."
                sect_txt2 = f"incluyendo {sect[0]}."
            else:
                sect_txt = f"Coordinamos la obra desde nuestra oficina en Las Condes."
                sect_txt2 = "en toda la comuna."
            intro = INTRO_VARIANTS[(si + ci) % 3].format(com=c["name"], serv_l=serv_l, mix=c["mix"], sect_txt=sect_txt, sect_txt2=sect_txt2)
            projs = [P[x] for x in s["projects"]][:3]
            gal = "".join(pcard(p) for p in projs)
            # FAQ local + del servicio
            local = []
            if s["slug"] in ("ampliaciones", "quinchos", "terrazas-y-pergolas"):
                local.append((f"¿Necesito permiso municipal en {c['name']}?", f"Las ampliaciones y construcciones nuevas normalmente se tramitan ante la Dirección de Obras Municipales (DOM) de la Municipalidad de {c['muni']}. Antes de cotizar revisamos tu caso y te orientamos sobre el trámite."))
            if "departamento" in c["mix"]:
                local.append((f"¿Trabajan en departamentos de {c['name']}?", f"Sí. En edificios de {c['name']} coordinamos con la administración los horarios de trabajo, el uso de ascensores y el retiro de escombros según el reglamento de copropiedad."))
            local.append((f"¿Cómo pido una cotización en {c['name']}?", f"Escríbenos por WhatsApp al {SITE['phone_display']} con fotos del lugar, medidas aproximadas y la dirección en {c['name']}. Con eso preparamos una primera estimación y coordinamos una visita si es necesaria."))
            faqs = local + s["faq"][:2]
            faq = "".join(f'<details><summary>{e(q)}<i></i></summary><p>{e(a)}</p></details>' for q, a in faqs)
            inc = "".join(f"<li>{e(i)}</li>" for i in s["includes"])
            otros_serv = "".join(f'<li><a href="/servicios/{o["slug"]}/{c["slug"]}/">{e(o["name"])} en {e(c["name"])}</a></li>' for o in SERVICES if o is not s)
            cercanas = "".join(f'<li><a href="/servicios/{s["slug"]}/{n}/">{e(s["short"])} en {e(C[n]["name"])}</a></li>' for n in c["near"] if n in C)
            path = f"/servicios/{s['slug']}/{c['slug']}/"
            crumbs = [("Inicio", "/"), ("Servicios", "/servicios/"), (s["name"], f"/servicios/{s['slug']}/"), (c["name"], path)]
            title_h1 = f"{s['name']}|en {c['name']}"
            body = phero(crumbs, title_h1, intro, s["img"], msg=f"Hola Constructora Aragón, quiero cotizar: {s['name']} en {c['name']}.") + f'''
<section class="sec"><div class="wrap cols">
  <div class="prosa">{rise("Qué incluye")}<div style="height:28px"></div><ul class="check">{inc}</ul></div>
  <div>{cota(c["name"])}<p style="margin-top:24px" class="muted">Oficina en {e(SITE["address"])}. Atendemos obras en {e(c["name"])} ({SECTOR_TXT[c["sector"]]} de Santiago) y comunas cercanas.</p>
    <div class="btns" style="margin-top:24px"><a class="btn btn--rojo" href="{wa(f'Hola Constructora Aragón, quiero cotizar {serv_l} en {c["name"]}.')}" target="_blank" rel="noopener">{ICON_WA}<span>Cotizar en {e(c["name"])}</span></a></div></div>
</div></section>
<section class="sec sec--gris"><div class="wrap">
  <div class="sec__cab">{rise("Obras de|referencia")}<p class="lead" data-fade>Trabajos reales de {e(s["short"].lower())} ejecutados por nuestro equipo en Santiago.</p></div>
  <div class="grid-p grid-p--carril">{gal}</div>
</div></section>
<section class="sec"><div class="wrap cols">
  <div>{rise("Preguntas|frecuentes")}</div>
  <div class="faq">{faq}</div>
</div></section>
<section class="sec sec--gris"><div class="wrap">
  <h3 style="margin:0 0 20px">Otros servicios en {e(c["name"])}</h3><ul class="enlaces">{otros_serv}</ul>
  <h3 style="margin:48px 0 20px">{e(s["short"])} en comunas cercanas</h3><ul class="enlaces">{cercanas}</ul>
</div></section>
<section class="sec" id="cotizar"><div class="wrap cotiza">
  <div>{rise("Cotiza tu obra|en " + c["name"])}<p data-fade style="margin-top:20px">Completa el formulario y envíalo por WhatsApp o por correo.</p></div>
  {form_html(s["slug"], c["slug"])}
</div></section>'''
            d1 = f"{s['name']} en {c['name']}: " + s['lead'][0].lower() + s['lead'][1:] + " Cotiza por WhatsApp."
            d2 = f"{s['name']} en {c['name']}, {SECTOR_TXT[c['sector']]} de Santiago, con Constructora Aragón. Obras reales y cotización por WhatsApp."
            page(path, titulo(f"{s['name']} en {c['name']} | Constructora Aragón", f"{s['name']} en {c['name']}"),
                 d1 if len(d1) <= 158 else clip(d2),
                 body, og_img="s-"+s["slug"], ld=[ld_crumbs(crumbs), ld_faq(faqs),
                 {"@context": "https://schema.org", "@type": "Service", "name": f"{s['name']} en {c['name']}", "provider": {"@id": SITE["url"] + "/#empresa"}, "serviceType": s["name"], "url": SITE["url"] + path, "areaServed": area(c)}])

# ---------------------------------------------------------------- Comunas
SECTOR_TXT = {"oriente": "sector oriente", "suroriente": "sector suroriente", "centro": "sector centro",
              "norte": "sector norte", "poniente": "sector poniente", "sur": "sector sur"}
# Perfil según el tipo de vivienda de cada comuna: ordena servicios y elige obras de referencia afines.
PERFILES = {
    "oficinas": {"serv": ["remodelacion-integral", "remodelacion-de-cocinas", "remodelacion-de-banos", "pisos", "pintura", "ampliaciones", "terrazas-y-pergolas", "quinchos"],
                 "obras": ["remodelacion-oficinas-heal", "piso-vinilico-centro-kinesiologico", "enchape-de-ladrillo-departamento", "ampliacion-cocina-departamento", "remodelacion-de-bano", "pintura-hall-living-comedor"],
                 "img": "oficina-heal-4"},
    "deptos": {"serv": ["remodelacion-de-cocinas", "remodelacion-de-banos", "pisos", "pintura", "remodelacion-integral", "terrazas-y-pergolas", "ampliaciones", "quinchos"],
               "obras": ["enchape-de-ladrillo-departamento", "ampliacion-cocina-departamento", "remodelacion-de-bano", "remodelacion-total-de-cocina", "pintura-hall-living-comedor", "porcelanato-living-comedor-cocina"],
               "img": "enchape-ladrillo-1"},
    "mixto": {"serv": ["ampliaciones", "remodelacion-de-cocinas", "remodelacion-de-banos", "quinchos", "terrazas-y-pergolas", "pisos", "pintura", "remodelacion-integral"],
              "obras": ["ampliacion-terraza-casa", "remodelacion-total-de-cocina", "enchape-de-ladrillo-departamento", "quincho-carbon-y-gas", "remodelacion-de-bano", "ampliacion-cocina-departamento"],
              "img": "cocina-isla-2"},
    "casas": {"serv": ["ampliaciones", "quinchos", "terrazas-y-pergolas", "remodelacion-de-cocinas", "remodelacion-de-banos", "pisos", "pintura", "remodelacion-integral"],
              "obras": ["ampliacion-terraza-casa", "quincho-carbon-y-gas", "ampliacion-quincho-madera-nativa", "remodelacion-total-de-cocina", "ampliacion-sala-de-estar", "remodelacion-terraza-y-patio"],
              "img": "terraza-ampliacion-1"},
    "parcelas": {"serv": ["quinchos", "terrazas-y-pergolas", "ampliaciones", "pintura", "remodelacion-de-cocinas", "remodelacion-de-banos", "pisos", "remodelacion-integral"],
                 "obras": ["ampliacion-quincho-madera-nativa", "quincho-carbon-y-gas", "pintura-de-piscina", "deck-exterior-terraza", "remodelacion-terraza-y-patio", "ampliacion-terraza-casa"],
                 "img": "quincho-ampliacion-1"},
}

def perfil(c):
    m = c["mix"]
    if "oficinas" in m: return "oficinas"
    if "parcelas" in m: return "parcelas"
    if m.startswith("departamentos"): return "deptos"
    if "departamentos" in m: return "mixto"
    return "casas"

def lista_y(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " y " + xs[-1]

def oficina_rel(c):
    if c["slug"] == "las-condes":
        return f"Nuestra oficina está en la misma comuna, en {SITE['street']}."
    if "las-condes" in c["near"]:
        return f"Es una comuna cercana a Las Condes, donde está nuestra oficina ({SITE['street']})."
    return f"Coordinamos las obras desde nuestra oficina en {SITE['street']}, Las Condes."

def comuna_quien(c):
    """Párrafo citable: quién, qué y dónde, con datos propios de la comuna."""
    sect = f", en sectores como {lista_y(c['sectors'][:4])}" if c["sectors"] else ""
    return (f"Constructora Aragón ejecuta obras de construcción, remodelación y ampliación en {c['name']}, "
            f"en el {SECTOR_TXT[c['sector']]} de Santiago (Provincia de {c['provincia']}, Región Metropolitana). "
            f"{oficina_rel(c)} En {c['name']} atendemos {c['mix']}{sect}.")

def comuna_claves(c):
    m, out = c["mix"], []
    if "departamentos" in m:
        out.append("En edificios coordinamos la obra con la administración: horarios permitidos, uso de ascensores, protección de áreas comunes y retiro de escombros según el reglamento de copropiedad.")
    if "casas" in m:
        out.append(f"Las ampliaciones y construcciones nuevas en casas se tramitan ante la Dirección de Obras Municipales (DOM) de la Municipalidad de {c['muni']}. Te orientamos sobre el trámite antes de cotizar.")
    if "parcelas" in m:
        out.append("En parcelas suele haber más espacio exterior para quinchos, terrazas y pérgolas; coordinamos con anticipación el acceso y el traslado de materiales.")
    if "oficinas" in m:
        out.append("En oficinas y locales planificamos la obra para afectar lo menos posible la atención; por ejemplo, en 2025 cambiamos el piso de un centro kinesiológico en un fin de semana.")
    if c["slug"] != "las-condes":
        out.append(f"Para obras en {c['name']}, envíanos por WhatsApp fotos y medidas aproximadas: con eso preparamos una primera estimación y coordinamos la visita a terreno.")
    out.append("La cotización detalla partidas, materiales, plazo y condiciones de pago antes de empezar.")
    return out

def comuna_faq(c):
    sect = f", incluyendo sectores como {lista_y(c['sectors'][:3])}" if c["sectors"] else ""
    f = [(f"¿Constructora Aragón hace obras en {c['name']}?",
          f"Sí. Ejecutamos ampliaciones, remodelación de cocinas y baños, quinchos, terrazas, pisos y pintura en {c['name']}{sect}. Coordinamos cada obra desde nuestra oficina en {SITE['street']}, Las Condes.")]
    if "casas" in c["mix"]:
        f.append((f"¿Dónde se tramita el permiso para ampliar una casa en {c['name']}?",
                  f"En la Dirección de Obras Municipales (DOM) de la Municipalidad de {c['muni']}. Antes de empezar revisamos tu caso y te orientamos sobre el trámite."))
    if "departamentos" in c["mix"]:
        f.append((f"¿Trabajan en departamentos de {c['name']}?",
                  f"Sí. En edificios de {c['name']} coordinamos con la administración los horarios de trabajo, el uso de ascensores y el retiro de escombros según el reglamento de copropiedad."))
    if "parcelas" in c["mix"]:
        f.append((f"¿Trabajan en parcelas de {c['name']}?",
                  "Sí. En parcelas hacemos quinchos, terrazas, pérgolas y ampliaciones, y coordinamos con anticipación el acceso y el traslado de materiales."))
    f.append((f"¿Cómo cotizo una obra en {c['name']}?",
              f"Escríbenos por WhatsApp al {SITE['phone_display']} o a {SITE['email']} con fotos del lugar, medidas aproximadas y la dirección en {c['name']}. También puedes usar el formulario de contacto."))
    return f

def build_comunas():
    otra = wa('Hola Constructora Aragón, quiero cotizar una obra en otra comuna: ')
    lis = "".join(f'<li><a href="/comunas/{c["slug"]}/">{e(c["name"])}<span aria-hidden="true">{ICON_FLECHA}</span></a></li>' for c in COMUNAS) + f'<li><a href="{otra}" target="_blank" rel="noopener">Otra comuna<span aria-hidden="true">{ICON_FLECHA}</span></a></li>'
    crumbs0 = [("Inicio", "/"), ("Comunas", "/comunas/")]
    body = phero(crumbs0, "Dónde|trabajamos", f"Oficina en {SITE['address']}. Ejecutamos obras en {len(COMUNAS)} comunas de la Región Metropolitana: sector oriente, centro, norte, poniente, sur y suroriente de Santiago.", "terraza-ampliacion-3") + f'<section class="sec"><div class="wrap"><ul class="comunas">{lis}</ul></div></section>'
    page("/comunas/", "Constructora en Santiago por comuna | Constructora Aragón", "Constructora Aragón hace obras de construcción, remodelación y ampliación en Las Condes, Vitacura, Lo Barnechea, Providencia, Ñuñoa y más comunas de Santiago.", body,
         ld=[ld_crumbs(crumbs0)])
    for c in COMUNAS:
        n = c["name"]
        pf = PERFILES[perfil(c)]
        rows = servpanel([(f"/servicios/{s['slug']}/{c['slug']}/", s['img'], s['name'], s['lead']) for s in (S[x] for x in pf["serv"])])
        cerca = "".join(f'<li><a href="/comunas/{x}/">{e(C[x]["name"])}</a></li>' for x in c["near"] if x in C)
        crumbs = [("Inicio", "/"), ("Comunas", "/comunas/"), (n, f"/comunas/{c['slug']}/")]
        claves = "".join(f"<li>{e(x)}</li>" for x in comuna_claves(c))
        faqs = comuna_faq(c)
        faq = "".join(f'<details><summary>{e(q)}<i></i></summary><p>{e(a)}</p></details>' for q, a in faqs)
        lead = (f"Remodelaciones, ampliaciones, quinchos, terrazas, pisos y pintura para {c['mix']} en {n}, {SECTOR_TXT[c['sector']]} de Santiago"
                + (f". Sectores como {lista_y(c['sectors'][:3])}." if c['sectors'] else "."))
        cot = wa(f"Hola Constructora Aragón, quiero cotizar una obra en {n}.")
        obras = "".join(pcard(P[x]) for x in pf["obras"])
        body = phero(crumbs, f"Constructora en|{n}", e(lead), pf["img"], msg=f"Hola Constructora Aragón, quiero cotizar una obra en {n}.") + f'''
<section class="sec"><div class="wrap cols">
  <div class="prosa">{rise("Obras en|" + n)}<div style="height:28px"></div>
    <p>{e(comuna_quien(c))}</p>
    <h3 style="margin:36px 0 16px">Qué considerar en tu obra</h3>
    <ul class="check">{claves}</ul></div>
  <div>{cota(n)}<p style="margin-top:24px" class="muted">Oficina en {e(SITE["address"])}. <a style="white-space:nowrap" href="{cot}" target="_blank" rel="noopener">WhatsApp {SITE["phone_display"]}</a> · <a href="mailto:{SITE["email"]}">{SITE["email"]}</a></p>
    <div class="btns" style="margin-top:24px"><a class="btn btn--rojo" href="{cot}" target="_blank" rel="noopener">{ICON_WA}<span>Cotizar en {e(n)}</span></a></div></div>
</div></section>
<section class="sec sec--gris"><div class="wrap"><div class="sec__cab">{rise("Servicios en|" + n)}<p class="lead" data-fade>Elige el tipo de obra para ver el detalle en {e(n)}.</p></div>{rows}</div></section>
<section class="sec sec--negro"><div class="wrap"><div class="sec__cab">{rise("Obras de|referencia")}<p class="lead" data-fade style="color:rgba(255,255,255,.8)">Trabajos reales de Constructora Aragón en Santiago, similares a los que se hacen en {e(c["mix"])}.</p></div><div class="grid-p grid-p--carril">{obras}</div></div></section>
<section class="sec"><div class="wrap cols">
  <div>{rise("Preguntas|frecuentes")}</div>
  <div class="faq">{faq}</div>
</div></section>
<section class="sec sec--gris"><div class="wrap"><h2 class="h3" style="margin:0 0 20px">Comunas cercanas</h2><ul class="enlaces">{cerca}</ul><p style="margin-top:28px"><a class="matriz__mas" href="/comunas/">Ver todas las comunas</a></p></div></section>'''
        page(f"/comunas/{c['slug']}/",
             titulo(f"Constructora en {n}: remodelaciones y ampliaciones", f"Constructora en {n} | Constructora Aragón"),
             clip(f"Constructora en {n}, {SECTOR_TXT[c['sector']]} de Santiago: ampliaciones, cocinas, baños, quinchos, terrazas, pisos y pintura para {c['mix']}. Cotiza por WhatsApp."),
             body, ld=[ld_crumbs(crumbs), ld_faq(faqs)])

# ---------------------------------------------------------------- Proyectos
def build_proyectos():
    kinds = []
    for p in PROJECTS:
        if p["kind"] not in kinds: kinds.append(p["kind"])
    filt = '<button aria-pressed="true" data-kind="todos">Todos</button>' + "".join(f'<button aria-pressed="false" data-kind="{e(k)}">{e(k)}</button>' for k in kinds)
    projs = sorted(PROJECTS, key=lambda p: p["date"], reverse=True)
    cards = "".join(pcard(p, "pcard--claro", h="h2") for p in projs)
    body = phero([("Inicio", "/"), ("Proyectos", "/proyectos/")], "Proyectos", "Obras ejecutadas por Constructora Aragón, con fotos del proceso y del resultado final.", "quincho-ampliacion-1", btns=False) + f'''
<section class="sec"><div class="wrap"><div class="filtros" role="group" aria-label="Filtrar por tipo de obra">{filt}</div><p class="oculto" role="status" id="filtro-estado"></p><div class="grid-p">{cards}</div></div></section>'''
    page("/proyectos/", "Proyectos y obras realizadas | Constructora Aragón", "Portafolio de obras de Constructora Aragón: ampliaciones, quinchos, cocinas, baños, pisos, pintura y oficinas en Santiago.", body,
         ld=[ld_crumbs([("Inicio", "/"), ("Proyectos", "/proyectos/")])], og_img="p-ampliacion-quincho-madera-nativa")
    for p in PROJECTS:
        n = len(p["imgs"])
        # ancho de cada foto en escritorio según cuántas hay (ver .galeria en site.css)
        def foto(k, i):
            ancho = "46vw" if n in (1, 2, 4) else "66vw" if k == 1 else "32vw"
            return ampliable(i, p["title"] if n == 1 else f"{p['title']}, foto {k} de {n}", f"{SZ_3X}(max-width:700px) 92vw, {ancho}")
        gal = "".join(f"<figure>{foto(k, i)}</figure>" for k, i in enumerate(p["imgs"], 1))
        ad = ""
        if p.get("before"):
            ad = f'''<section class="sec sec--gris"><div class="wrap adbloque">
  <div class="pr">
      <figure class="pr__a" data-reveal>{ampliable(p['before'], p['title'] + ' durante la obra', SZ_PAR)}<figcaption>Durante la obra</figcaption></figure>
      <figure class="pr__b" data-reveal>{ampliable(p['after'], p['title'] + ' terminado', SZ_PAR)}<figcaption>Terminado</figcaption></figure>
  </div>
  <div>{rise("Proceso y|resultado")}<p data-fade style="margin-top:20px">Cada etapa de la obra, desde el inicio hasta la entrega.</p></div>
</div></section>'''
        rel_serv = [s for s in SERVICES if p["slug"] in s["projects"]]
        rs = "".join(f'<li><a href="/servicios/{s["slug"]}/">{e(s["name"])}</a></li>' for s in rel_serv)
        otros = [x for x in sorted(PROJECTS, key=lambda q: q["date"], reverse=True) if x is not p][:3]
        crumbs = [("Inicio", "/"), ("Proyectos", "/proyectos/"), (p["title"], f"/proyectos/{p['slug']}/")]
        ficha = f'''<dl class="ficha"><div><dt>Tipo de obra</dt><dd>{e(p['kind'])}</dd></div><div><dt>Publicado</dt><dd>{fecha(p['date']).capitalize()}</dd></div></dl>'''
        rel = f'''<div><p class="muted" style="margin-top:0">Servicios relacionados</p><ul class="enlaces">{rs}</ul></div>''' if rs else ""
        galeria = f'''<div class="galeria galeria--{n}">{gal}</div>'''
        if n == 1:  # una sola foto: va al lado de los datos
            obra = f'''<div class="cols obra-1"><div class="obra-1__datos">{ficha}{rel}</div>{galeria}</div>'''
        else:
            obra = f'''<div class="cols" style="margin-bottom:clamp(40px,5vw,72px)">{ficha}{rel}</div>{galeria}'''
        body = phero(crumbs, p["title"], p["text"], p["imgs"][0], btns=False, msg=f"Hola Constructora Aragón, vi el proyecto “{p['title']}” en su sitio web y quiero cotizar algo similar.") + f'''
<section class="sec"><div class="wrap">
  {obra}
</div></section>
{ad}
<section class="sec"><div class="wrap"><div class="sec__cab">{rise("Más proyectos")}</div><div class="grid-p grid-p--carril">{"".join(pcard(o, "pcard--claro") for o in otros)}</div></div></section>'''
        page(f"/proyectos/{p['slug']}/", titulo(f"{p['title']} | Proyectos Constructora Aragón", f"{p['title']} | Constructora Aragón", p["title"]),
             clip(p["text"] if len(p["text"]) >= 110 else p["text"] + " Obra de Constructora Aragón en Santiago, con fotos del proyecto."), body, og_img="p-"+p["slug"], ld=[ld_crumbs(crumbs)])

# ---------------------------------------------------------------- Nosotros
def build_nosotros():
    val = [("Profesionalismo", "Abordamos cada proyecto con seriedad, planificación y responsabilidad."),
           ("Compromiso", "Cumplimos los compromisos adquiridos y trabajamos para alcanzar los objetivos de cada proyecto."),
           ("Calidad", "Buscamos buenos estándares de ejecución y terminaciones."),
           ("Planificación", "Una buena construcción comienza con una correcta organización y coordinación."),
           ("Transparencia", "Mantenemos una comunicación clara con nuestros clientes durante todo el trabajo."),
           ("Eficiencia", "Optimizamos recursos, tiempos y procesos constructivos.")]
    vals = "".join(f'<div data-fade><h3>{a}</h3><p>{b}</p></div>' for a, b in val)
    body = phero([("Inicio", "/"), ("Nosotros", "/nosotros/")], "Somos|Constructora Aragón", f"Una empresa del rubro de la construcción, dirigida por dos socios. Desde {SITE['since']} desarrollamos y ejecutamos proyectos con profesionalismo, compromiso y responsabilidad.", "terraza-obra-3", btns=False) + f'''
<section class="sec"><div class="wrap intro">
  <div class="intro__txt">
    {rise("Una buena obra|empieza antes|de construir.")}
    <div style="height:32px"></div>
    <p data-fade>Creemos que una buena obra no depende únicamente de su resultado final, sino también de la planificación, la coordinación y la dedicación que existe detrás de cada etapa.</p>
    <p data-fade>Nuestro objetivo es construir relaciones de confianza con nuestros clientes, entregando soluciones que respondan a sus necesidades y expectativas.</p>
    <p data-fade class="muted">{e(QUIEN)}</p>
  </div>
  <div class="intro__foto">{img("terraza-obra-2", "Obra en proceso de Constructora Aragón", attrs="data-parallax")}</div>
</div></section>
<section class="sec sec--negro"><div class="wrap cols">
  <div>{rise("Misión")}<p data-fade class="lead" style="margin-top:24px;color:rgba(255,255,255,.85)">Desarrollar proyectos de construcción con compromiso, profesionalismo y responsabilidad, entregando soluciones de calidad y generando relaciones de confianza con nuestros clientes.</p></div>
  <div>{rise("Visión")}<p data-fade class="lead" style="margin-top:24px;color:rgba(255,255,255,.85)">Consolidarnos como una empresa constructora reconocida por su profesionalismo, calidad de ejecución y capacidad para desarrollar proyectos, creciendo de manera sostenible.</p></div>
</div></section>
<section class="sec"><div class="wrap"><div class="sec__cab">{rise("Nuestros valores")}<p class="lead" data-fade>Los principios con los que trabajamos en cada obra.</p></div><div class="valores">{vals}</div></div></section>'''
    page("/nosotros/", "Nosotros | Constructora Aragón", "Constructora Aragón: empresa de construcción en Las Condes, Santiago. Misión, visión y valores de trabajo.", body, ld=[ld_crumbs([("Inicio", "/"), ("Nosotros", "/nosotros/")])])

# ---------------------------------------------------------------- Contacto
def build_contacto():
    body = phero([("Inicio", "/"), ("Contacto", "/contacto/")], "Contacto", "Cuéntanos tu proyecto y te respondemos con una cotización.", "quincho-carbon-gas-1", btns=False, extra=f'<div class="btns" data-fade><a class="btn btn--rojo" href="{wa(MSG)}" target="_blank" rel="noopener">{ICON_WA}<span>Cotizar por WhatsApp</span></a></div>') + f'''
<section class="sec" id="cotizar"><div class="wrap cotiza">
  <div>
    {rise("Solicitar|cotización")}
    <p class="lead" data-fade style="margin-top:20px"><b>Cotización sin costo</b> en todas las comunas donde trabajamos.</p>
  </div>
  {form_html()}
  <div class="cotiza__datos">
      <div><small>WhatsApp</small><a href="{wa('Hola Constructora Aragón, quiero cotizar un proyecto.')}" target="_blank" rel="noopener">{SITE['phone_display']}</a></div>
      <div><small>Correo</small><a href="mailto:{SITE['email']}">{SITE['email']}</a></div>
      <div><small>Dirección</small>{e(SITE['address'])}</div>
      <div><small>Horario de atención</small>{e(SITE['hours'])}<br>{e(SITE['hours_closed'])}</div>
      <div><small>Instagram</small><a href="{SITE['instagram']}" target="_blank" rel="noopener">@aragonconstructora</a></div>
  </div>
</div></section>'''
    page("/contacto/", "Contacto y cotizaciones | Constructora Aragón", f"Solicita una cotización sin costo a Constructora Aragón por WhatsApp ({SITE['phone_display']}) o correo. Oficina en {SITE['address']}.", body,
         ld=[ld_crumbs([("Inicio", "/"), ("Contacto", "/contacto/")]), ld_business()], cta=False)

def build_404():
    body = f'''<section class="phero" style="min-height:80svh;display:flex;align-items:center"><div class="wrap">{rise("Esta página|no existe.", "h1")}<p class="lead" data-fade>Puede que el enlace haya cambiado. Vuelve al inicio o revisa nuestros servicios.</p><div class="btns" data-fade style="margin-top:28px"><a class="btn btn--rojo" href="/">Ir al inicio</a><a class="btn btn--linea" href="/servicios/"><span>Ver servicios</span></a></div></div></section>'''
    page("/404.html", "Página no encontrada | Constructora Aragón", "La página que buscas no existe.", body, indexar=False)
    PAGES.remove("/404.html")

# Rastreadores de buscadores con IA: acceso permitido explícitamente (GEO)
BOTS_IA = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User",
           "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot-Extended"]
ROBOTS = ("User-agent: *\nAllow: /\n\n# Buscadores y asistentes con IA\n"
          + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in BOTS_IA)
          + f"Sitemap: {SITE['url']}/sitemap.xml\n")

def llms_txt():
    u = SITE["url"]
    L = [f"# {SITE['name']}", "", f"> {QUIEN}", "",
         f"- Razón social: {SITE['legal_name']}, RUT {SITE['rut']}",
         f"- Desde: {SITE['since']}",
         f"- Oficina: {SITE['address']}, Región Metropolitana, Chile",
         f"- Horario de atención: {SITE['hours']} ({SITE['hours_closed'].lower()})",
         f"- WhatsApp: {SITE['phone_display']} (https://wa.me/{SITE['phone'].lstrip('+')})",
         f"- Correo: {SITE['email']}",
         f"- Instagram: {SITE['instagram']}",
         "- Cotización sin costo en todas las comunas: por WhatsApp, correo o el formulario de contacto; se recomienda enviar fotos del lugar, medidas aproximadas y la comuna de la obra.",
         "", "## Páginas principales", "",
         f"- [Inicio]({u}/): presentación, servicios, proyectos destacados y preguntas frecuentes",
         f"- [Nosotros]({u}/nosotros/): misión, visión y valores de la empresa",
         f"- [Contacto]({u}/contacto/): datos de contacto y formulario de cotización",
         f"- [Proyectos]({u}/proyectos/): portafolio de obras reales con fotos",
         f"- [Comunas]({u}/comunas/): comunas de Santiago donde trabajamos",
         "", "## Servicios", ""]
    L += [f"- [{s['name']}]({u}/servicios/{s['slug']}/): {s['lead']}" for s in SERVICES]
    L += ["", "## Comunas", ""]
    L += [f"- [{c['name']}]({u}/comunas/{c['slug']}/): {SECTOR_TXT[c['sector']]} de Santiago, Provincia de {c['provincia']}" for c in COMUNAS]
    L += ["", "## Proyectos", ""]
    L += [f"- [{p['title']}]({u}/proyectos/{p['slug']}/): {p['text']}" for p in sorted(PROJECTS, key=lambda p: p["date"], reverse=True)]
    return "\n".join(L) + "\n"

def main():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(SRC, "assets"), os.path.join(OUT, "assets"))
    shutil.copytree(os.path.join(SRC, "img"), os.path.join(OUT, "img"))
    shutil.copytree(os.path.join(SRC, "og"), os.path.join(OUT, "og"))
    for f in ("favicon-32.png", "apple-touch-icon.png", "favicon.ico"):
        shutil.copy(os.path.join(SRC, f), os.path.join(OUT, f))
    build_home(); build_servicios(); build_combos(); build_comunas(); build_proyectos(); build_nosotros(); build_contacto(); build_404()
    with open(os.path.join(OUT, "sitemap.xml"), "w") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for pth in PAGES: f.write(f"  <url><loc>{SITE['url']}{pth}</loc><lastmod>{TODAY}</lastmod></url>\n")
        f.write("</urlset>\n")
    with open(os.path.join(OUT, "robots.txt"), "w") as f:
        f.write(ROBOTS)
    with open(os.path.join(OUT, "llms.txt"), "w", encoding="utf-8") as f:
        f.write(llms_txt())
    # IndexNow: archivo que prueba que el sitio es nuestro (lo usa indexnow.py para avisar a Bing y otros)
    with open(os.path.join(OUT, INDEXNOW + ".txt"), "w") as f: f.write(INDEXNOW)
    with open(os.path.join(OUT, "CNAME"), "w") as f: f.write("constructoraaragon.cl\n")
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    print(len(PAGES), "páginas")

if __name__ == "__main__":
    main()
