# Metadatos

## Qué contiene
Apuntes rápidos sin sitio claro todavía: decisiones pendientes que no bloquean, ideas, dudas y cosas a revisar.

Lo que no encaje en esta descripción no va aquí.

## Actualización
- Cualquiera de los dos añade una línea en cuanto surge algo, sin interpretarlo ni dejarlo para el final. Una línea por apunte, corta.
- Si está claro a qué archivo pertenece, va directo a ese archivo y no pasa por aquí.
- Si un apunte pasa a bloquear algo, se mueve a `ESTADO.md`.
- Se lee al empezar cada fase. Se ordena en la revisión integral (ver `PROTOCOLOS.md`): cada apunte pasa a su archivo o se borra.


# Contenido

## Decisiones pendientes
- Aviso "Tenías esta edad cuando te hiciste la analítica (marzo de 2023)": falta el criterio (propuesta: si tiene más de 12 meses; sin fecha, no sale). El parser ya saca la fecha.
- La tabla de mejores y peores parámetros puede quedar fuera de la primera versión de la app si vamos justos.
- Almacén remoto de DVC: DagsHub o una carpeta local. Hay que elegirlo antes de montar DVC (fase 7).
- Versión del modelo: registro de MLflow, o etiqueta de git con las huellas de datos y modelo (fase 7).
- Monitorización: si se hace, qué se puede contar sin almacenar datos de salud (fase 7).

## Ideas y dudas
- Secciones del parser: si con PDFs de otros labs falla el interruptor de orina (nota con "orina", título con cabeceras o con cifras), que el primer valor solo de sangre (hemoglobina, colesterol, AST…) cierre la sección y que gane la primera lectura con unidad conocida.
- Mirar el histograma de la diferencia entre edad biológica y real del notebook de edad biológica.
- Al desplegar: `ROOT` se calcula desde la ruta de `paths.py`, así que `models/` solo se encuentra si el hosting ejecuta desde el repo (instalación editable), no desde un paquete construido.
- Tras las pruebas con amigos: mirar en los logs cuántos `too_few` llevan 6 o 9 valores que faltan (un bloque entero); si son muchos, pasar a una regla por bloques.
- Al elegir hosting: su proxy guarda las IPs aunque la app no lo haga; mirarlo y ajustar la letra pequeña ("no se guarda nada") si hace falta.
- Sesgo en los de 18-29: con los bloques juntos, el modelo les quita de 5 a 7 años (mueren más de lo que predice; solo 81 muertes, quizá accidentes y sobredosis que la analítica no ve). Estudiarlo después de la entrega; corregirlo ahora sería ajustar al ruido.
- Albúmina de 6,0 g/dL (alejandra2, justo en el techo de lo posible): el modelo le quita 12 años de hígado. Mirar en un notebook si conviene recortar cada valor al máximo visto en NHANES antes de predecir; junto con el sesgo de 18-29.
- Fecha de la analítica: en el laboratorio de ruly1, "Fecha:" es la de impresión y la buena es "Fecha de la valoración". Revisar las etiquetas de la fecha antes de hacer el aviso de la edad: con fecha de nacimiento y sin edad, la edad saldría mal.
- Parser por columnas: situar valor y unidad por las cabeceras ("Resultado", "Unidades"), con las reglas de ahora de respaldo, si con más laboratorios siguen saliendo diseños nuevos.
