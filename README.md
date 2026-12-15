# constructoraaragon.cl

Sitio web de Constructora Aragón. Sitio estático generado con Python y publicado con GitHub Pages desde la carpeta `docs/`.

## Editar contenido
- Servicios, comunas y proyectos: `data.py`
- Estilos: `src/assets/site.css` · Animaciones: `src/assets/app.js`
- Fotos: `src/img/` (WebP)
- Logo: original en `logo-original.jpeg`; versión del sitio en `src/assets/logo.svg`. Siempre a color (C negra, A roja); sobre fondos oscuros va en una placa blanca (`.placa`)

## Publicar cambios
```
python3 build.py
git add -A && git commit -m "Actualiza sitio" && git push
```
GitHub Pages publica automáticamente el contenido de `docs/`.
