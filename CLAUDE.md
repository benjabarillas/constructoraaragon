# constructoraaragon.cl

Sitio estático: `build.py` + `data.py` + `src/` generan `docs/`, que GitHub Pages publica desde `main`.
No edites `docs/` a mano: `python3 build.py` lo borra y lo genera de nuevo.

## Después de cada push: IndexNow (siempre, sin preguntar)

1. `python3 build.py`, revisar, commit y `git push`.
2. Esperar a que el deploy termine (`gh run list --limit 1` debe decir `completed success`).
3. Ejecutar `python3 indexnow.py`. Si el push llevó varios commits, pasar el último commit que ya estaba publicado: `python3 indexnow.py <commit>`.
4. Informar cuántas URLs se avisaron y la respuesta (200 o 202 es correcto; "0 URLs con cambios de contenido" también).

## Reglas

- No inventar datos, reseñas, cifras ni proyectos.
- Mantener las URLs, los títulos y los datos de contacto tal como están, salvo que se pida cambiarlos.
- Logo siempre a color; sobre fondos oscuros, en placa blanca (`.placa`).
- Un solo rojo: `#C72825`, el del logo (`--rojo` en `src/assets/site.css`).
- Al probar el formulario, interceptar `formsubmit.co` y `wa.me`: nunca enviar solicitudes reales.
