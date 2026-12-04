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
- **Cómo publicar en PyPI.** Frena la publicación en PyPI y Docker Hub (fase 7). `bioage` ya está cogido en PyPI (`bioage-es` está libre), y el paquete no lleva los modelos, así que `bioage-predict` no funcionaría instalado desde PyPI. La versión ya es 1.0.1. Lo desbloquea: decidir nombre y si los modelos van dentro del paquete.

## Me toca a mí
- Encender Docker Desktop para probar la imagen.
- Crear las cuentas de PyPI y Docker Hub e iniciar sesión cuando toque publicar.
- Conseguir analíticas de ejemplo de distintos laboratorios españoles para probar el parser (tengo PDFs propios).
