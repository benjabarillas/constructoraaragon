# -*- coding: utf-8 -*-
"""Contenido de constructoraaragon.cl. Edita aquí servicios, comunas y obras; luego corre build.py."""

SITE = {
    "name": "Constructora Aragón",
    "url": "https://constructoraaragon.cl",
    "phone": "+56984118639",
    "phone_display": "+56 9 8411 8639",
    "email": "construc.aragon@gmail.com",
    "address": "Asturias 257, Las Condes, Santiago",
    "street": "Asturias 257",
    "locality": "Las Condes",
    "region": "Región Metropolitana",
    "postal": "7530303",
    "instagram": "https://www.instagram.com/aragonconstructora/",
    "since": 2018,
    "legal_name": "Constructora e Inmobiliaria Aragón Limitada",
    "rut": "76.850.155-6",
    "hours": "Lunes a viernes, 08:00 a 18:00",
    "hours_closed": "Sábado y domingo cerrado",
    "opens": "08:00", "closes": "18:00",  # lunes a viernes (schema)
}

# Obras reales publicadas en @aragonconstructora (fecha = publicación en Instagram)
PROJECTS = [
    {"slug": "ampliacion-terraza-casa", "title": "Ampliación de terraza", "date": "2024-11",
     "kind": "Ampliación", "imgs": ["terraza-ampliacion-1", "terraza-ampliacion-2", "terraza-ampliacion-3", "terraza-obra-1", "terraza-obra-2", "terraza-obra-3"],
     "before": "terraza-obra-1", "after": "terraza-ampliacion-1",
     "text": "Ampliamos la terraza de una casa nueva para que la familia pudiera aprovechar el patio. Hicimos el radier, instalamos porcelanato y levantamos la estructura de la terraza siguiendo la arquitectura de la casa, con el mismo revestimiento de grano y el mismo color."},
    {"slug": "quincho-carbon-y-gas", "title": "Quincho con parrilla a carbón y a gas", "date": "2025-01",
     "kind": "Quincho", "imgs": ["quincho-carbon-gas-1", "quincho-carbon-gas-4", "quincho-carbon-gas-2", "quincho-carbon-gas-3"],
     "before": "quincho-carbon-gas-3", "after": "quincho-carbon-gas-1",
     "text": "Un quincho completo en un espacio reducido: muebles de obra en hormigón, campana metálica, parrilla a carbón y parrilla a gas bajo una pérgola de madera."},
    {"slug": "piso-vinilico-centro-kinesiologico", "title": "Piso vinílico en centro kinesiológico", "date": "2025-01",
     "kind": "Pisos", "imgs": ["piso-vinilico-1", "piso-vinilico-3", "piso-vinilico-2"],
     "text": "Cambiamos todo el piso de un centro kinesiológico por piso vinílico en un solo fin de semana, para que el centro no tuviera que dejar de atender."},
    {"slug": "remodelacion-oficinas-heal", "title": "Remodelación de segundo piso para Heal Chile", "date": "2024-01",
     "kind": "Oficinas", "imgs": ["oficina-heal-4", "oficina-heal-2", "oficina-heal-1", "oficina-heal-3"],
     "text": "Movimos tabiques, instalamos piso flotante, pintamos cielos y muros e instalamos un pasamanos en la escalera. El resultado: espacios mejor aprovechados para atender a más pacientes."},
    {"slug": "ampliacion-quincho-madera-nativa", "title": "Ampliación de quincho en madera nativa", "date": "2023-08",
     "kind": "Quincho", "imgs": ["quincho-ampliacion-1", "quincho-terraza-interior-2", "quincho-terraza-interior-1", "pergola-estructura", "pergola-obra", "quincho-ampliacion-2"],
     "before": "pergola-estructura", "after": "quincho-ampliacion-1",
     "text": "Radier de hormigón con porcelanato italiano, pilares de madera nativa de 10 x 10 pulgadas y estructura de pino cepillado. El techo de acrílico da luz y tiene un sistema para retirarlo en verano."},
    {"slug": "pintura-de-piscina", "title": "Pintura de piscina", "date": "2023-07",
     "kind": "Pintura", "imgs": ["piscina-3", "piscina-4", "piscina-2", "piscina-1"],
     "before": "piscina-2", "after": "piscina-3",
     "text": "Vaciamos y secamos la piscina, limpiamos y reparamos las fisuras, y la pintamos con pintura especial para piscinas antes de volver a llenarla."},
    {"slug": "enchape-de-ladrillo-departamento", "title": "Enchape de ladrillo en departamento", "date": "2023-01",
     "kind": "Revestimientos", "imgs": ["enchape-ladrillo-1", "enchape-ladrillo-4", "enchape-ladrillo-2", "enchape-ladrillo-3"],
     "text": "Enchapamos en ladrillo dos tabiques del living de un departamento. Le da al espacio un carácter cálido y rústico sin perder metros."},
    {"slug": "pintura-hall-living-comedor", "title": "Pintura de hall, living y comedor", "date": "2022-08",
     "kind": "Pintura", "imgs": ["pintura-hall", "pintura-pasillo", "pintura-living"],
     "text": "Pintura completa del hall de entrada, living y comedor de una casa, incluyendo cielos, molduras y puertas."},
    {"slug": "reja-de-acceso-chapa-electrica", "title": "Reja de acceso con chapa eléctrica", "date": "2022-05",
     "kind": "Exteriores", "imgs": ["reja-acceso-1", "reja-acceso-2"],
     "text": "Reemplazamos la reja de entrada de una casa por una nueva reja metálica con chapa eléctrica."},
    {"slug": "remodelacion-de-bano", "title": "Remodelación de baño", "date": "2022-04",
     "kind": "Baños", "imgs": ["bano-mueble", "bano-ducha"],
     "text": "Cambio de cerámicas de muro, porcelanato de piso, grifería, mueble de lavamanos, espejo, iluminación y W.C."},
    {"slug": "remodelacion-total-de-cocina", "title": "Remodelación total de cocina", "date": "2021-09",
     "kind": "Cocinas", "imgs": ["cocina-isla-2", "cocina-isla-1"],
     "text": "Remodelación completa de una cocina con isla central: muebles nuevos, cubiertas, revestimiento de muros y piso."},
    {"slug": "ampliacion-cocina-departamento", "title": "Remodelación y ampliación de cocina en departamento", "date": "2021-01",
     "kind": "Cocinas", "imgs": ["cocina-azul"],
     "text": "Ampliamos la cocina de un departamento integrando la logia, con muebles nuevos y cubiertas claras."},
    {"slug": "remodelacion-terraza-y-patio", "title": "Remodelación de terraza y patio trasero", "date": "2021-07",
     "kind": "Terrazas", "imgs": ["terraza-patio"],
     "text": "Renovamos la terraza y el patio trasero de una casa para convertirlos en un espacio para estar al aire libre."},
    {"slug": "confeccion-de-quincho", "title": "Confección de quincho", "date": "2020-06",
     "kind": "Quincho", "imgs": ["quincho-parrilla"],
     "text": "Muebles de obra en hormigón, ladrillo refractario, campana y parrilla de acero inoxidable, y cubiertas enchapadas en porcelanato."},
    {"slug": "deck-exterior-terraza", "title": "Deck exterior en terraza", "date": "2020-05",
     "kind": "Terrazas", "imgs": ["deck-terraza"],
     "text": "Instalamos un deck exterior sobre un envigado de piso de 2 x 6 pulgadas."},
    {"slug": "escalera-fierro-y-madera", "title": "Escalera de fierro revestida en madera", "date": "2020-09",
     "kind": "Terminaciones", "imgs": ["escalera-madera"],
     "text": "Escalera con estructura de fierro revestida en madera, terminada en tono nogal."},
    {"slug": "porcelanato-living-comedor-cocina", "title": "Porcelanato en living, comedor y cocina", "date": "2020-08",
     "kind": "Pisos", "imgs": ["pisos-porcelanato-living"],
     "text": "Instalación de porcelanato tipo madera en todo el primer piso: living, comedor y cocina."},
    {"slug": "ampliacion-sala-de-estar", "title": "Ampliación de sala de estar", "date": "2020-05",
     "kind": "Ampliación", "imgs": ["ampliacion-sala"],
     "text": "Ampliación de una casa para sumar una sala de estar."},
]

SERVICES = [
    {"slug": "remodelacion-de-cocinas", "name": "Remodelación de cocinas", "short": "Cocinas",
     "img": "cocina-isla-2", "projects": ["remodelacion-total-de-cocina", "ampliacion-cocina-departamento", "porcelanato-living-comedor-cocina"],
     "lead": "Cocinas nuevas o integradas al living: muebles, cubiertas, cerámicas, piso, electricidad y gasfitería en una sola obra.",
     "includes": ["Demolición y retiro de escombros", "Muebles a medida y cubiertas", "Cerámicas, porcelanato y revestimientos de muro", "Puntos eléctricos, iluminación y gasfitería", "Integración de logia o apertura hacia el living"]},
    {"slug": "remodelacion-de-banos", "name": "Remodelación de baños", "short": "Baños",
     "img": "bano-mueble", "projects": ["remodelacion-de-bano"],
     "lead": "Baños renovados de piso a cielo: cerámicas, porcelanato, grifería, muebles, iluminación e impermeabilización.",
     "includes": ["Retiro de cerámicas y artefactos", "Impermeabilización y sellado contra humedad", "Cerámica de muros y porcelanato de piso", "Grifería, W.C., vanitorio y espejo", "Iluminación y accesorios"]},
    {"slug": "ampliaciones", "name": "Ampliaciones", "short": "Ampliaciones",
     "img": "terraza-ampliacion-1", "projects": ["ampliacion-terraza-casa", "ampliacion-quincho-madera-nativa", "ampliacion-sala-de-estar", "ampliacion-cocina-departamento"],
     "lead": "Más metros para tu casa: terrazas, salas de estar, dormitorios y segundos pisos, integrados a la arquitectura existente.",
     "includes": ["Radier, fundaciones y estructura", "Terminaciones iguales a la casa existente", "Ventanas, puertas y techumbre", "Electricidad e iluminación", "Orientación sobre el permiso ante la Dirección de Obras"]},
    {"slug": "quinchos", "name": "Quinchos", "short": "Quinchos",
     "img": "quincho-carbon-gas-1", "projects": ["quincho-carbon-y-gas", "ampliacion-quincho-madera-nativa", "confeccion-de-quincho"],
     "lead": "Quinchos a medida con parrilla a carbón o gas, muebles de obra, campana y techumbre, incluso en patios chicos.",
     "includes": ["Muebles de obra en hormigón o albañilería", "Parrilla a carbón, a gas o ambas", "Campana metálica y ladrillo refractario", "Pérgola o techumbre", "Cubiertas en porcelanato y puntos eléctricos"]},
    {"slug": "terrazas-y-pergolas", "name": "Terrazas y pérgolas", "short": "Terrazas",
     "img": "quincho-terraza-interior-2", "projects": ["ampliacion-terraza-casa", "ampliacion-quincho-madera-nativa", "remodelacion-terraza-y-patio", "deck-exterior-terraza"],
     "lead": "Terrazas, pérgolas de madera y decks para vivir el patio todo el año.",
     "includes": ["Pérgolas en madera nativa, pino o acero", "Decks y radieres con porcelanato", "Techos de policarbonato o acrílico", "Cierres de terraza", "Iluminación exterior"]},
    {"slug": "pisos", "name": "Pisos y porcelanato", "short": "Pisos",
     "img": "piso-vinilico-3", "projects": ["piso-vinilico-centro-kinesiologico", "porcelanato-living-comedor-cocina", "remodelacion-oficinas-heal", "deck-exterior-terraza"],
     "lead": "Porcelanato, piso flotante, vinílico, cerámica y deck, con guardapolvos y junquillos incluidos.",
     "includes": ["Retiro del piso existente", "Nivelación del radier", "Porcelanato, cerámica, flotante o vinílico", "Guardapolvos y junquillos", "Coordinación de horarios en locales y oficinas"]},
    {"slug": "pintura", "name": "Pintura", "short": "Pintura",
     "img": "pintura-living", "projects": ["pintura-hall-living-comedor", "pintura-de-piscina", "remodelacion-oficinas-heal"],
     "lead": "Pintura interior y exterior de casas, departamentos y oficinas, y pintura de piscinas.",
     "includes": ["Reparación de fisuras y empaste", "Cielos, muros, molduras y puertas", "Fachadas y rejas", "Pintura especial para piscinas", "Protección de muebles y pisos"]},
    {"slug": "remodelacion-integral", "name": "Remodelación integral", "short": "Remodelación",
     "img": "enchape-ladrillo-1", "projects": ["remodelacion-oficinas-heal", "enchape-de-ladrillo-departamento", "pintura-hall-living-comedor", "escalera-fierro-y-madera"],
     "lead": "Casas, departamentos y oficinas renovados por completo: tabiques, pisos, revestimientos, pintura y terminaciones.",
     "includes": ["Movimiento y confección de tabiques", "Pisos, revestimientos y enchapes", "Pintura completa", "Escaleras, closets y terminaciones", "Planificación de la obra por etapas"]},
]

# Zonas donde trabajamos (solo estas 12). Cada una lleva los 3 o 4 servicios que calzan con su tipo de vivienda.
# Los textos están en textos/comunas.md y textos/<servicio>.md: cada combinación de "serv" necesita el suyo.
COMUNAS = [
    {"slug": "providencia", "name": "Providencia", "serv": ["remodelacion-de-cocinas", "remodelacion-de-banos", "remodelacion-integral", "pintura"], "near": ["las-condes", "nunoa", "santiago", "vitacura"]},
    {"slug": "las-condes", "name": "Las Condes", "serv": ["remodelacion-de-cocinas", "remodelacion-de-banos", "ampliaciones", "terrazas-y-pergolas"], "near": ["vitacura", "lo-barnechea", "la-reina", "providencia"]},
    {"slug": "vitacura", "name": "Vitacura", "serv": ["remodelacion-integral", "remodelacion-de-cocinas", "quinchos", "terrazas-y-pergolas"], "near": ["las-condes", "lo-barnechea", "providencia", "huechuraba"]},
    {"slug": "lo-barnechea", "name": "Lo Barnechea", "serv": ["quinchos", "terrazas-y-pergolas", "ampliaciones"], "near": ["las-condes", "vitacura", "chicureo"]},
    {"slug": "nunoa", "name": "Ñuñoa", "serv": ["remodelacion-integral", "remodelacion-de-cocinas", "remodelacion-de-banos", "pintura"], "near": ["providencia", "la-reina", "macul", "santiago"]},
    {"slug": "la-reina", "name": "La Reina", "serv": ["quinchos", "terrazas-y-pergolas", "ampliaciones"], "near": ["las-condes", "nunoa", "penalolen"]},
    {"slug": "penalolen", "name": "Peñalolén", "serv": ["ampliaciones", "quinchos", "remodelacion-de-cocinas"], "near": ["la-reina", "macul", "la-florida", "nunoa"]},
    {"slug": "santiago", "name": "Santiago Centro", "serv": ["remodelacion-integral", "remodelacion-de-banos", "remodelacion-de-cocinas", "pintura"], "near": ["providencia", "nunoa"]},
    {"slug": "chicureo", "name": "Chicureo, Colina", "serv": ["quinchos", "terrazas-y-pergolas", "ampliaciones"], "near": ["huechuraba", "lo-barnechea", "vitacura"]},
    {"slug": "huechuraba", "name": "Huechuraba", "serv": ["ampliaciones", "terrazas-y-pergolas", "pisos"], "near": ["vitacura", "chicureo", "santiago"]},
    {"slug": "macul", "name": "Macul", "serv": ["ampliaciones", "remodelacion-de-banos", "pintura"], "near": ["nunoa", "penalolen", "la-florida"]},
    {"slug": "la-florida", "name": "La Florida", "serv": ["ampliaciones", "remodelacion-de-cocinas", "pisos"], "near": ["penalolen", "macul"]},
]

ZONA = "el sector oriente de Santiago, Chicureo y Santiago centro"
OTRA_COMUNA = "Hoy trabajamos en el sector oriente, Chicureo y Santiago centro. Escríbenos igual y te confirmamos si podemos llegar."

# Comunas que tuvieron página y donde ya no trabajamos. Sus URLs siguen respondiendo: llevan a la página más cercana (ver build_redirecciones).
COMUNAS_ANTERIORES = ("colina puente-alto recoleta independencia conchali quilicura renca quinta-normal estacion-central "
                      "lo-prado cerro-navia pudahuel maipu cerrillos pedro-aguirre-cerda san-miguel san-joaquin la-cisterna "
                      "lo-espejo la-granja san-ramon el-bosque la-pintana san-bernardo pirque lampa padre-hurtado penaflor "
                      "talagante calera-de-tango buin ").split()
# Dirección anterior -> zona actual
REEMPLAZOS = {"colina": "chicureo"}
