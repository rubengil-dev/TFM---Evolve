# Metadatos

## Qué contiene
Lo que frena el avance y lo que me toca a mí, más el contador para saber cuándo toca revisión integral. En qué fase estamos y qué falta no se repite aquí: lo dice `PLAN.md`.

Lo que no encaje en esta descripción no va aquí.

## Actualización
- Se actualiza al cerrar cada sesión y cuando aparece o se resuelve un bloqueo o una tarea mía.
- Solo guarda lo vigente: lo resuelto se borra. El historial está en git.
- Cada bloqueo dice qué frena, por qué y qué lo desbloquea, y la casilla de `PLAN.md` afectada se marca con `[/]`. Al resolverlo, esa casilla vuelve a `[ ]` o `[*]`.
- Un bloqueo puede ser una decisión pendiente que impide avanzar. Si no impide nada, va a `NOTAS.md`.
- Aquí va lo que me toca a mí y no puedes hacer tú: crear cuentas, darte claves o permisos, contratar un servicio, y lo que he dicho que no pruebo ahora (ver `PROTOCOLOS.md`).


# Contenido

## Revisión integral
Sesiones desde la última: 2

## Bloqueos
- **Publicación automática sin permisos.** Frena la casilla de PyPI (fase 7): `release.yml` no puede publicar hasta que PyPI confíe en el workflow y GitHub tenga el token de Docker Hub. Lo desbloquean mis dos tareas de abajo.

## Me toca a mí
- En PyPI (cuenta `ruben-gil`), añadir el pending publisher: proyecto `bioage-es`, owner `rubengil-dev`, repo `TFM---Evolve`, workflow `release.yml`.
- Crear un token de Docker Hub (Read & Write) y guardarlo en GitHub como secreto `DOCKERHUB_TOKEN`.
- Conseguir analíticas de ejemplo de distintos laboratorios españoles para probar el parser (tengo PDFs propios).
