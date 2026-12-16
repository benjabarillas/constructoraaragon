# constructoraaragon.cl

Sitio web de Constructora Aragón. Sitio estático generado con Python y publicado con GitHub Pages desde la carpeta `docs/`.

## Editar contenido
- Servicios, zonas de trabajo (y qué servicios lleva cada una) y proyectos: `data.py`
- Textos de las páginas de zona, de servicio y de servicio en una zona: `textos/*.md`. Cada `# clave` es una página; el formato está explicado en `leer_textos()` de `build.py`
- Comunas donde ya no trabajamos: sus URLs antiguas siguen existiendo y redirigen (`COMUNAS_ANTERIORES` en `data.py`)
- Estilos: `src/assets/site.css` · Animaciones: `src/assets/app.js`
- Fotos: `src/img/` (WebP). Versiones livianas opcionales, con el mismo nombre, en `src/img/240`, `480` y `800`
- Logo: original en `logo-original.jpeg`; versión del sitio en `src/assets/logo.svg`. Siempre a color (C negra, A roja); sobre fondos oscuros va en una placa blanca (`.placa`)

## Publicar cambios
```
python3 build.py
git add -A && git commit -m "Actualiza sitio" && git push
python3 indexnow.py   # avisa a Bing y otros buscadores qué páginas cambiaron
```
GitHub Pages publica automáticamente el contenido de `docs/`.
