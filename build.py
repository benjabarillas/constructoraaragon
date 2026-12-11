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
OTRA_WA = None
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

def img(name, alt, cls="", attrs="", lazy=True):
    c = f' class="{cls}"' if cls else ""
    l = ' loading="lazy"' if lazy else ' fetchpriority="high"'
    return f'<img src="/img/{name}.webp" alt="{e(alt)}"{c}{l} decoding="async" {attrs}>'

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
      <img class="logo-osc" src="/assets/logo.svg" alt="" width="66" height="38"><img class="logo-cla" src="/assets/logo-blanco.svg" alt="" width="66" height="38">
      <b>Constructora<br>Aragón</b>
    </a>
    <button class="menu-btn" aria-label="Abrir menú" aria-expanded="false"><span></span><span></span><span></span></button>
    <nav aria-label="Principal">{links}<a class="btn btn--rojo" href="/contacto/#cotizar">Solicitar cotización</a></nav>
  </div>
</header>'''

def footer():
    servs = "".join(f'<li><a href="/servicios/{s["slug"]}/">{e(s["name"])}</a></li>' for s in SERVICES)
    coms = "".join(f'<li><a href="/comunas/{c["slug"]}/">{e(c["name"])}</a></li>' for c in DESTACADAS)
    return f'''<section class="cta">
  <div class="wrap">
    {rise("¿Tienes un proyecto|en mente?", "h2")}
    <p data-fade>Conversemos sobre lo que necesitas. Cuéntanos tu proyecto por WhatsApp o con el formulario y te respondemos con una cotización.</p>
    <div class="btns" data-fade><a class="btn btn--blanco" href="{wa('Hola Constructora Aragón, quiero cotizar un proyecto.')}" target="_blank" rel="noopener">{ICON_WA}<span>Cotizar por WhatsApp</span></a><a class="btn btn--linea" href="/contacto/#cotizar"><span>Solicitar cotización</span></a></div>
    {cota("Constructora Aragón")}
  </div>
</section>
<footer class="ftr">
  <div class="wrap">
    <div class="ftr__top">
      <div><img src="/assets/logo-blanco.svg" alt="Constructora Aragón" width="94" height="54"><p style="color:rgba(255,255,255,.7);max-width:34ch">Construcción, remodelación y ampliación en Santiago.</p></div>
      <div><h4>Servicios</h4><ul>{servs}</ul></div>
      <div><h4>Comunas</h4><ul>{coms}<li><a href="/comunas/">Ver todas</a></li></ul></div>
      <div><h4>Contacto</h4><ul>
        <li><a href="{wa('Hola Constructora Aragón, quiero cotizar un proyecto.')}" target="_blank" rel="noopener">WhatsApp {SITE['phone_display']}</a></li>
        <li><a href="mailto:{SITE['email']}">{SITE['email']}</a></li>
        <li>{e(SITE['address'])}</li>
        <li><a href="{SITE['instagram']}" target="_blank" rel="noopener">Instagram @aragonconstructora</a></li>
      </ul></div>
    </div>
    <div class="ftr__bajo"><span>© {date.today().year} Constructora Aragón</span><span>Santiago, Chile</span></div>
  </div>
</footer>
<a class="wa" href="{wa('Hola Constructora Aragón, quiero cotizar un proyecto.')}" target="_blank" rel="noopener" aria-label="Escríbenos por WhatsApp">{ICON_WA}<span>Cotizar</span></a>'''

def ld_business():
    return {
        "@context": "https://schema.org", "@type": "GeneralContractor", "@id": SITE["url"] + "/#empresa",
        "name": SITE["name"], "url": SITE["url"] + "/", "image": SITE["url"] + "/img/terraza-ampliacion-1.webp",
        "logo": SITE["url"] + "/assets/logo.svg", "telephone": SITE["phone"], "email": SITE["email"],
        "address": {"@type": "PostalAddress", "streetAddress": SITE["street"], "addressLocality": SITE["locality"], "addressRegion": SITE["region"], "postalCode": SITE["postal"], "addressCountry": "CL"},
        "areaServed": [{"@type": "City", "name": c["name"]} for c in COMUNAS],
        "sameAs": [SITE["instagram"]],
        "makesOffer": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": s["name"]}} for s in SERVICES],
    }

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
    return '<nav class="migas" aria-label="Ruta">' + '<span aria-hidden="true">/</span>'.join(out) + '</nav>'

def _v(rel):
    return hashlib.md5(open(os.path.join(SRC, "assets", rel), "rb").read()).hexdigest()[:8]

def page(path, title, desc, body, og_img="default", ld=None, claro=True, preload=""):
    preload = f'<link rel="preload" as="image" href="/img/{preload}.webp" fetchpriority="high">' if preload else ""
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    doc = f'''<!doctype html>
<html lang="es-CL">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE['url']}{path}">
<meta property="og:type" content="website"><meta property="og:locale" content="es_CL"><meta property="og:site_name" content="Constructora Aragón">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE['url']}{path}">
<meta property="og:image" content="{SITE['url']}/og/{og_img}.jpg"><meta property="og:image:secure_url" content="{SITE['url']}/og/{og_img}.jpg">
<meta property="og:image:type" content="image/jpeg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(title)}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{SITE['url']}/og/{og_img}.jpg">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="geo.region" content="CL-RM"><meta name="geo.placename" content="Las Condes, Santiago">
<meta name="theme-color" content="#111111">
<link rel="icon" href="/assets/logo.svg" type="image/svg+xml"><link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">{preload}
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
{footer()}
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

def pcard(p, cls=""):
    return f'''<a class="pcard {cls}" href="/proyectos/{p['slug']}/" data-kind="{e(p['kind'])}">
  <div class="pcard__img">{img(p['imgs'][0], p['title'])}</div>
  <div class="pcard__meta"><span>{e(p['kind'])}</span><span>{fecha(p['date']).capitalize()}</span></div>
  <h3>{e(p['title'])}</h3>
</a>'''

def phero(path_items, title_lines, lead, bg, btns=True, extra=""):
    t = rise(title_lines, "h1")
    b = f'<div class="btns" data-fade><a class="btn btn--rojo" href="{wa("Hola Constructora Aragón, quiero cotizar: " + title_lines.replace("|", " "))}" target="_blank" rel="noopener">{ICON_WA}<span>Cotizar por WhatsApp</span></a><a class="btn btn--linea" href="/proyectos/"><span>Ver proyectos</span></a></div>' if btns else ""
    return f'''<section class="phero">
  <div class="phero__fondo">{img(bg, "", lazy=False)}</div>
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
  <div class="campo"><label for="f-nombre">Nombre</label><input id="f-nombre" name="nombre" autocomplete="name" required></div>
  <div class="campo"><label for="f-empresa">Empresa <em>(opcional)</em></label><input id="f-empresa" name="empresa" autocomplete="organization"></div>
  <div class="campo"><label for="f-tel">Teléfono</label><input id="f-tel" name="telefono" type="tel" autocomplete="tel" placeholder="+56 9"></div>
  <div class="campo"><label for="f-correo">Correo</label><input id="f-correo" name="correo" type="email" autocomplete="email"></div>
  <fieldset class="campo campo--full" style="border:0;padding:0;margin:0"><legend style="font-weight:600;font-size:15px;margin-bottom:8px">Tipo de proyecto</legend><div class="tipos">{tipos}</div></fieldset>
  <div class="campo campo--full"><label for="f-comuna">Comuna de la obra</label><select id="f-comuna" name="comuna">{coms}</select></div>
  <div class="campo campo--full"><label for="f-msg">Cuéntanos tu proyecto</label><textarea id="f-msg" name="mensaje" placeholder="Qué quieres hacer, medidas aproximadas, plazos…"></textarea></div>
  <input type="text" name="_honey" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px">
  <p class="form__error" role="alert"></p>
  <p class="form__ok" role="status"></p>
  <div class="form__pie">
    <button class="btn btn--rojo" type="submit" data-via="wa">{ICON_WA}<span>Enviar por WhatsApp</span></button>
    <button class="btn btn--linea" type="submit" data-via="correo"><span>Enviar por correo</span></button>
    <p>Con WhatsApp se abre el chat con tu solicitud lista; si puedes, adjunta fotos del lugar. Con "Enviar por correo" la solicitud nos llega al instante, sin abrir nada.</p>
  </div>
</form>'''


ICONS = {
 "wa": ICON_WA,
 "plan": '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="4" width="18" height="17" rx="1"/><path d="M3 9h18M8 2v4M16 2v4M7 13h4M7 17h7"/></svg>',
 "obra": '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 21h18M5 21V10l7-6 7 6v11M9 21v-6h6v6"/></svg>',
}

def servpanel(items):
    """items: (href, img, name, lead). Lista con vista previa fija al lado (sin imagen que siga al cursor)."""
    lis = "".join(f'''<li><a href="{h}" data-i="{i}">{img(im, n, 'mini')}<span class="servlist__txt"><h3>{e(n)}</h3><p>{e(l)}</p></span><span class="flecha">{ICON_FLECHA}</span></a></li>''' for i, (h, im, n, l) in enumerate(items))
    prev = "".join(f'<img src="/img/{im}.webp" alt="" loading="lazy" decoding="async"{" class=\"on\"" if i == 0 else ""}>' for i, (h, im, n, l) in enumerate(items))
    return f'<div class="servpanel"><ul class="servlist">{lis}</ul><div class="servprev" aria-hidden="true">{prev}</div></div>'

def banda():
    its = [("wa", "Cotización por WhatsApp", "Respuesta directa con quien ejecuta la obra"),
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
    ("¿En qué comunas trabajan?", "Tenemos oficina en Las Condes y ejecutamos obras en las comunas del Gran Santiago y alrededores: desde Las Condes, Vitacura, Lo Barnechea y Providencia hasta Maipú, La Florida, Puente Alto, San Bernardo, Colina y Chicureo, Lampa y Buin."),
    ("¿Cómo pido una cotización?", "Escríbenos por WhatsApp al +56 9 8411 8639 o completa el formulario de contacto. Si puedes, envía fotos del lugar, medidas aproximadas y la comuna de la obra."),
    ("¿Trabajan con empresas?", "Sí. Además de casas y departamentos, ejecutamos remodelaciones y habilitaciones de oficinas y locales, como la remodelación del segundo piso de Heal Chile."),
    ("¿Qué tipo de obras hacen?", "Ampliaciones, remodelación de cocinas y baños, quinchos, terrazas y pérgolas, pisos y porcelanato, pintura y remodelaciones integrales."),
    ("¿Me ayudan con el permiso municipal?", "Te orientamos sobre el trámite ante la Dirección de Obras Municipales de tu comuna antes de empezar una ampliación."),
]

def build_home():
    tiles = ["terraza-ampliacion-1", "quincho-carbon-gas-1", "cocina-isla-2", "quincho-terraza-interior-2", "enchape-ladrillo-1"]
    mosaico = f'<div class="hero__tile">{img("terraza-ampliacion-1", "", lazy=False)}</div>' 
    servlist = servpanel([(f"/servicios/{s['slug']}/", s['img'], s['name'], s['lead']) for s in SERVICES])
    dest = ["ampliacion-terraza-casa", "quincho-carbon-y-gas", "remodelacion-total-de-cocina", "ampliacion-quincho-madera-nativa", "enchape-de-ladrillo-departamento", "pintura-de-piscina"]
    cards = "".join(pcard(P[s]) for s in dest)
    marquee = "".join(f"<span>{e(s['name'])}</span>" for s in SERVICES)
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
    galeria = "".join(f'<a class="mos" href="/proyectos/{p}/">{img(i, P[p]["title"])}<span>{e(P[p]["title"])}</span></a>' for i, p in gal)
    tabs = "".join(f'<button role="tab" aria-selected="{"true" if c["slug"] == "las-condes" else "false"}" aria-controls="cm-{c["slug"]}" id="tb-{c["slug"]}">{e(c["name"])}</button>' for c in COMUNAS) + f'<a class="matriz__otra" href="{wa("Hola Constructora Aragón, quiero cotizar una obra en otra comuna: ")}" target="_blank" rel="noopener">Otra comuna</a>'
    paneles = "".join(f'''<div class="matriz__panel" role="tabpanel" id="cm-{c["slug"]}" aria-labelledby="tb-{c["slug"]}"{"" if c["slug"] == "las-condes" else " hidden"}>
      <ul>{"".join(f'<li><a href="/servicios/{s["slug"]}/{c["slug"]}/">{img(s["img"], "", "matriz__img")}<span>{e(s["name"])}<small>en {e(c["name"])}</small></span></a></li>' for s in SERVICES)}</ul>
      <a class="matriz__mas" href="/comunas/{c["slug"]}/">Todo sobre {e(c["name"])}</a></div>''' for k, c in enumerate(COMUNAS))
    faqh = "".join(f'<details><summary>{e(q)}<i></i></summary><p>{e(a)}</p></details>' for q, a in HOME_FAQ)
    home_faq_html = f'''<section class="sec"><div class="wrap cols"><div>{rise("Preguntas|frecuentes")}<p class="muted" data-fade style="margin-top:20px">¿Otra duda? Escríbenos por WhatsApp.</p></div><div class="faq">{faqh}</div></div></section>'''
    body = f'''
<section class="hero">
  <div class="hero__mosaico" aria-hidden="true">{mosaico}</div>
  <div class="hero__cont">
    <p class="hero__eyebrow" data-fade><span aria-hidden="true"></span>Constructora en Las Condes, Santiago</p>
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
      <p data-fade class="muted">Trabajamos para personas y empresas: ampliaciones, quinchos y terrazas, cocinas y baños, pisos, pintura y habilitación de oficinas.</p>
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
      <figure class="pr__a" data-reveal>{img(ad['before'], 'Casa durante la obra de ampliación')}<figcaption>Durante la obra</figcaption></figure>
      <figure class="pr__b" data-reveal>{img(ad['after'], 'Terraza terminada')}<figcaption>Terminada</figcaption></figure>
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
      <div class="matriz__tabs" role="tablist" aria-label="Comunas">{tabs}</div>
      <div class="matriz__paneles">{paneles}</div>
    </div>
  </div>
</section>
'''
    page("/", "Constructora Aragón | Constructora en Las Condes y Santiago",
         "Constructora en Las Condes: ampliaciones, remodelación de cocinas y baños, quinchos, terrazas, pisos y pintura en Santiago. Obras reales y cotización por WhatsApp.",
         body + home_faq_html, ld=[ld_business(), ld_faq(HOME_FAQ), {"@context": "https://schema.org", "@type": "WebSite", "name": SITE["name"], "url": SITE["url"] + "/", "inLanguage": "es-CL"}], preload="terraza-ampliacion-1")

# ---------------------------------------------------------------- Servicios
def build_servicios():
    rows = servpanel([(f"/servicios/{s['slug']}/", s['img'], s['name'], s['lead']) for s in SERVICES])
    body = phero([("Inicio", "/"), ("Servicios", "/servicios/")], "Servicios de|construcción", "Remodelaciones, ampliaciones, quinchos, terrazas, pisos y pintura para casas, departamentos y oficinas en Santiago.", "quincho-terraza-interior-1") + f'''
<section class="sec"><div class="wrap">{rows}</div></section>
{proceso()}'''
    page("/servicios/", "Servicios de construcción y remodelación en Santiago | Constructora Aragón",
         "Ampliaciones, remodelación de cocinas y baños, quinchos, terrazas y pérgolas, pisos, pintura y remodelación integral en Santiago.", body,
         ld=[ld_crumbs([("Inicio", "/"), ("Servicios", "/servicios/")])])

    for s in SERVICES:
        projs = [P[x] for x in s["projects"]]
        gal = "".join(pcard(p) for p in projs)
        faq = "".join(f'<details><summary>{e(q)}<i></i></summary><p>{e(a)}</p></details>' for q, a in s["faq"])
        coms = "".join(f'<li><a href="/servicios/{s["slug"]}/{c["slug"]}/">{e(s["short"])} en {e(c["name"])}</a></li>' for c in COMUNAS) + f'<li><a href="{wa("Hola Constructora Aragón, quiero cotizar " + s["name"].lower() + " en otra comuna: ")}" target="_blank" rel="noopener">Otra comuna</a></li>'
        inc = "".join(f"<li>{e(i)}</li>" for i in s["includes"])
        otros = "".join(f'<li><a href="/servicios/{o["slug"]}/">{e(o["name"])}</a></li>' for o in SERVICES if o is not s)
        body = phero([("Inicio", "/"), ("Servicios", "/servicios/"), (s["name"], f"/servicios/{s['slug']}/")], s["name"], s["lead"], s["img"]) + f'''
<section class="sec"><div class="wrap cols">
  <div class="prosa">{rise("Qué incluye")}<div style="height:28px"></div><ul class="check">{inc}</ul>
    <p style="margin-top:28px" class="muted">El alcance final se define en la cotización según tu proyecto.</p></div>
  <div class="foto" style="aspect-ratio:4/5">{img(s['img'], s['name'], attrs='data-parallax style="height:115%"' )}</div>
</div></section>
<section class="sec sec--gris"><div class="wrap">
  <div class="sec__cab">{rise("Obras de|" + s["short"].lower())}<p class="lead" data-fade>Proyectos reales ejecutados por Constructora Aragón.</p></div>
  <div class="grid-p">{gal}</div>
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
             f"{s['lead']} Obras reales y cotización por WhatsApp con Constructora Aragón.", body, og_img="s-"+s["slug"],
             ld=[ld_crumbs([("Inicio", "/"), ("Servicios", "/servicios/"), (s["name"], f"/servicios/{s['slug']}/")]), ld_faq(s["faq"]),
                 {"@context": "https://schema.org", "@type": "Service", "name": s["name"], "description": s["lead"], "provider": {"@id": SITE["url"] + "/#empresa"}, "areaServed": [c["name"] for c in COMUNAS]}])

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
                local.append((f"¿Necesito permiso municipal en {c['name']}?", f"Las ampliaciones y construcciones nuevas normalmente se tramitan ante la Dirección de Obras Municipales (DOM) de {c['name']}. Antes de cotizar revisamos tu caso y te orientamos sobre el trámite."))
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
            body = phero(crumbs, title_h1, intro, s["img"]) + f'''
<section class="sec"><div class="wrap cols">
  <div class="prosa">{rise("Qué incluye")}<div style="height:28px"></div><ul class="check">{inc}</ul></div>
  <div>{cota(c["name"])}<p style="margin-top:24px" class="muted">Oficina en {e(SITE["address"])}. Atendemos obras en {e(c["name"])} y comunas cercanas.</p>
    <div class="btns" style="margin-top:24px"><a class="btn btn--rojo" href="{wa(f'Hola Constructora Aragón, quiero cotizar {serv_l} en {c["name"]}.')}" target="_blank" rel="noopener">{ICON_WA}<span>Cotizar en {e(c["name"])}</span></a></div></div>
</div></section>
<section class="sec sec--gris"><div class="wrap">
  <div class="sec__cab">{rise("Obras de|referencia")}<p class="lead" data-fade>Trabajos reales de {e(s["short"].lower())} ejecutados por nuestro equipo en Santiago.</p></div>
  <div class="grid-p">{gal}</div>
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
  <div>{rise("Cotiza tu obra|en " + c["name"])}<p data-fade style="margin-top:20px">Completa el formulario y se abrirá WhatsApp con tu solicitud lista para enviar.</p></div>
  {form_html(s["slug"], c["slug"])}
</div></section>'''
            page(path, f"{s['name']} en {c['name']} | Constructora Aragón",
                 f"{s['name']} en {c['name']}. {s['lead']} Cotiza por WhatsApp con Constructora Aragón.",
                 body, og_img="s-"+s["slug"], ld=[ld_crumbs(crumbs), ld_faq(faqs),
                 {"@context": "https://schema.org", "@type": "Service", "name": f"{s['name']} en {c['name']}", "provider": {"@id": SITE["url"] + "/#empresa"}, "areaServed": {"@type": "City", "name": c["name"]}}])

# ---------------------------------------------------------------- Comunas
def build_comunas():
    lis = "".join(f'<li><a href="/comunas/{c["slug"]}/">{e(c["name"])}<span aria-hidden="true">{ICON_FLECHA}</span></a></li>' for c in COMUNAS) + f'''<li><a href="{wa('Hola Constructora Aragón, quiero cotizar una obra en otra comuna: ')}" target="_blank" rel="noopener">Otra comuna<span aria-hidden="true">{ICON_FLECHA}</span></a></li>'''
    body = phero([("Inicio", "/"), ("Comunas", "/comunas/")], "Dónde|trabajamos", f"Oficina en {SITE['address']}. Ejecutamos obras en estas comunas de Santiago.", "terraza-ampliacion-3") + f'<section class="sec"><div class="wrap"><ul class="comunas">{lis}</ul></div></section>'
    page("/comunas/", "Constructora en Santiago por comuna | Constructora Aragón", "Constructora Aragón ejecuta obras de construcción, remodelación y ampliación en Las Condes, Vitacura, Lo Barnechea, Providencia, Ñuñoa, La Reina y más comunas de Santiago.", body)
    for c in COMUNAS:
        rows = servpanel([(f"/servicios/{s['slug']}/{c['slug']}/", s['img'], s['name'], s['lead']) for s in SERVICES])
        cerca = "".join(f'<li><a href="/comunas/{n}/">{e(C[n]["name"])}</a></li>' for n in c["near"] if n in C)
        crumbs = [("Inicio", "/"), ("Comunas", "/comunas/"), (c["name"], f"/comunas/{c['slug']}/")]
        body = phero(crumbs, f"Constructora en|{c['name']}", f"Remodelaciones, ampliaciones, quinchos, terrazas, pisos y pintura para {c['mix']} en {c['name']}" + (f", incluyendo sectores como {', '.join(c['sectors'][:3])}." if c['sectors'] else "."), "terraza-ampliacion-1") + f'''
<section class="sec"><div class="wrap"><div class="sec__cab">{rise("Servicios en|" + c["name"])}<p class="lead" data-fade>Elige el tipo de obra para ver el detalle en tu comuna.</p></div>{rows}</div></section>
<section class="sec sec--negro"><div class="wrap"><div class="sec__cab">{rise("Obras de|referencia")}<p class="lead" data-fade style="color:rgba(255,255,255,.8)">Trabajos reales ejecutados por Constructora Aragón en Santiago.</p></div><div class="grid-p">{"".join(pcard(P[x]) for x in ["ampliacion-terraza-casa","quincho-carbon-y-gas","remodelacion-total-de-cocina","ampliacion-quincho-madera-nativa","enchape-de-ladrillo-departamento","pintura-de-piscina"])}</div></div></section>
<section class="sec sec--gris"><div class="wrap"><h3 style="margin:0 0 20px">Comunas cercanas</h3><ul class="enlaces">{cerca}</ul></div></section>'''
        page(f"/comunas/{c['slug']}/", f"Constructora en {c['name']}: remodelaciones y ampliaciones | Constructora Aragón",
             f"Constructora en {c['name']}: ampliaciones, remodelación de cocinas y baños, quinchos, terrazas, pisos y pintura. Cotiza por WhatsApp.", body, ld=[ld_crumbs(crumbs)])

# ---------------------------------------------------------------- Proyectos
def build_proyectos():
    kinds = []
    for p in PROJECTS:
        if p["kind"] not in kinds: kinds.append(p["kind"])
    filt = '<button aria-pressed="true" data-kind="todos">Todos</button>' + "".join(f'<button aria-pressed="false" data-kind="{e(k)}">{e(k)}</button>' for k in kinds)
    projs = sorted(PROJECTS, key=lambda p: p["date"], reverse=True)
    cards = "".join(pcard(p, "pcard--claro") for p in projs)
    body = phero([("Inicio", "/"), ("Proyectos", "/proyectos/")], "Proyectos", "Obras ejecutadas por Constructora Aragón, con fotos del proceso y del resultado final.", "quincho-ampliacion-1", btns=False) + f'''
<section class="sec"><div class="wrap"><div class="filtros" role="group" aria-label="Filtrar por tipo de obra">{filt}</div><div class="grid-p">{cards}</div></div></section>'''
    page("/proyectos/", "Proyectos y obras realizadas | Constructora Aragón", "Portafolio de obras de Constructora Aragón: ampliaciones, quinchos, cocinas, baños, pisos, pintura y oficinas en Santiago.", body,
         ld=[ld_crumbs([("Inicio", "/"), ("Proyectos", "/proyectos/")])], og_img="p-ampliacion-quincho-madera-nativa")
    for p in PROJECTS:
        gal = "".join(f'<figure>{img(i, p["title"])}</figure>' for i in p["imgs"])
        ad = ""
        if p.get("before"):
            ad = f'''<section class="sec sec--gris"><div class="wrap adbloque">
  <div class="pr">
      <figure class="pr__a" data-reveal>{img(p['before'], p['title'] + ' durante la obra')}<figcaption>Durante la obra</figcaption></figure>
      <figure class="pr__b" data-reveal>{img(p['after'], p['title'] + ' terminado')}<figcaption>Terminado</figcaption></figure>
  </div>
  <div>{rise("Proceso y|resultado")}<p data-fade style="margin-top:20px">Cada etapa de la obra, desde el inicio hasta la entrega.</p></div>
</div></section>'''
        rel_serv = [s for s in SERVICES if p["slug"] in s["projects"]]
        rs = "".join(f'<li><a href="/servicios/{s["slug"]}/">{e(s["name"])}</a></li>' for s in rel_serv)
        otros = [x for x in sorted(PROJECTS, key=lambda q: q["date"], reverse=True) if x is not p][:3]
        crumbs = [("Inicio", "/"), ("Proyectos", "/proyectos/"), (p["title"], f"/proyectos/{p['slug']}/")]
        body = phero(crumbs, p["title"], p["text"], p["imgs"][0], btns=False) + f'''
<section class="sec"><div class="wrap">
  <div class="cols" style="margin-bottom:clamp(40px,5vw,72px)">
    <dl class="ficha"><div><dt>Tipo de obra</dt><dd>{e(p['kind'])}</dd></div><div><dt>Publicado</dt><dd>{fecha(p['date']).capitalize()}</dd></div></dl>
    <div><p class="muted" style="margin-top:0">Servicios relacionados</p><ul class="enlaces">{rs}</ul></div>
  </div>
  <div class="galeria">{gal}</div>
</div></section>
{ad}
<section class="sec"><div class="wrap"><div class="sec__cab">{rise("Más proyectos")}</div><div class="grid-p">{"".join(pcard(o, "pcard--claro") for o in otros)}</div></div></section>'''
        page(f"/proyectos/{p['slug']}/", f"{p['title']} | Proyectos Constructora Aragón", p["text"][:155], body, og_img="p-"+p["slug"], ld=[ld_crumbs(crumbs)])

# ---------------------------------------------------------------- Nosotros
def build_nosotros():
    val = [("Profesionalismo", "Abordamos cada proyecto con seriedad, planificación y responsabilidad."),
           ("Compromiso", "Cumplimos los compromisos adquiridos y trabajamos para alcanzar los objetivos de cada proyecto."),
           ("Calidad", "Buscamos buenos estándares de ejecución y terminaciones."),
           ("Planificación", "Una buena construcción comienza con una correcta organización y coordinación."),
           ("Transparencia", "Mantenemos una comunicación clara con nuestros clientes durante todo el trabajo."),
           ("Eficiencia", "Optimizamos recursos, tiempos y procesos constructivos.")]
    vals = "".join(f'<div data-fade><h3>{a}</h3><p>{b}</p></div>' for a, b in val)
    body = phero([("Inicio", "/"), ("Nosotros", "/nosotros/")], "Somos|Constructora Aragón", "Una empresa del rubro de la construcción, dirigida por dos socios, enfocada en desarrollar y ejecutar proyectos con profesionalismo, compromiso y responsabilidad.", "terraza-obra-3", btns=False) + f'''
<section class="sec"><div class="wrap intro">
  <div class="intro__txt">
    {rise("Una buena obra|empieza antes|de construir.")}
    <div style="height:32px"></div>
    <p data-fade>Creemos que una buena obra no depende únicamente de su resultado final, sino también de la planificación, la coordinación y la dedicación que existe detrás de cada etapa.</p>
    <p data-fade>Nuestro objetivo es construir relaciones de confianza con nuestros clientes, entregando soluciones que respondan a sus necesidades y expectativas.</p>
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
    body = phero([("Inicio", "/"), ("Contacto", "/contacto/")], "Contacto", "Cuéntanos tu proyecto y te respondemos con una cotización.", "quincho-carbon-gas-1", btns=False) + f'''
<section class="sec" id="cotizar"><div class="wrap cotiza">
  <div>
    {rise("Solicitar|cotización")}
    <div class="cotiza__datos">
      <div><small>WhatsApp</small><a href="{wa('Hola Constructora Aragón, quiero cotizar un proyecto.')}" target="_blank" rel="noopener">{SITE['phone_display']}</a></div>
      <div><small>Correo</small><a href="mailto:{SITE['email']}">{SITE['email']}</a></div>
      <div><small>Dirección</small>{e(SITE['address'])}</div>
      <div><small>Instagram</small><a href="{SITE['instagram']}" target="_blank" rel="noopener">@aragonconstructora</a></div>
    </div>
  </div>
  {form_html()}
</div></section>'''
    page("/contacto/", "Contacto y cotizaciones | Constructora Aragón", f"Solicita una cotización a Constructora Aragón por WhatsApp ({SITE['phone_display']}) o correo. Oficina en {SITE['address']}.", body,
         ld=[ld_crumbs([("Inicio", "/"), ("Contacto", "/contacto/")]), ld_business()])

def build_404():
    body = f'''<section class="phero" style="min-height:80svh;display:flex;align-items:center"><div class="wrap">{rise("Esta página|no existe.", "h1")}<p class="lead" data-fade>Puede que el enlace haya cambiado. Vuelve al inicio o revisa nuestros servicios.</p><div class="btns" data-fade style="margin-top:28px"><a class="btn btn--rojo" href="/">Ir al inicio</a><a class="btn btn--linea" href="/servicios/"><span>Ver servicios</span></a></div></div></section>'''
    page("/404.html", "Página no encontrada | Constructora Aragón", "La página que buscas no existe.", body)
    PAGES.remove("/404.html")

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
        f.write(f"User-agent: *\nAllow: /\nSitemap: {SITE['url']}/sitemap.xml\n")
    with open(os.path.join(OUT, "CNAME"), "w") as f: f.write("constructoraaragon.cl\n")
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    print(len(PAGES), "páginas")

if __name__ == "__main__":
    main()
