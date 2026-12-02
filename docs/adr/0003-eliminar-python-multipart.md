# ADR-0003 — Eliminar python-multipart

- **Estado:** aceptada
- **Fecha:** 2026-12-02
- **Decisores:** equipo de desarrollo de ReservaSalud

## Contexto

Trivy bloqueó el PR al detectar cuatro vulnerabilidades de gravedad alta en `python-multipart==0.0.17`. La más antigua era `CVE-2024-53981`. Al revisar `src/`, comprobamos que la API recibe las solicitudes de cita como JSON y carece de rutas que procesen formularios o subidas de archivos con `Form` o `UploadFile`. [Evidencia E13a](../evidencias/lab2/E13a_20261202T180627Z.txt).

## Opciones consideradas

1. **Actualizar a una versión parcheada.** Resolvería las alertas detectadas si la versión elegida corrige las cuatro CVE, pero mantendría una dependencia sin uso.
2. **Eliminar la dependencia.** Retira del entorno un componente prescindible para los endpoints actuales.
3. **Aceptar el riesgo.** Mantendría una dependencia con vulnerabilidades altas conocidas y exigiría justificar una excepción al control de Trivy.

## Decisión

Eliminamos `python-multipart` de las dependencias del proyecto. La API puede seguir atendiendo sus solicitudes JSON y la retirada del analizador multipart reduce la superficie de ataque.

## Consecuencias

- Reducimos el número de dependencias instaladas y evitamos mantener un analizador que la API no utiliza.
- Si incorporamos subidas de archivos o formularios con `UploadFile` o `Form`, habrá que volver a añadir `python-multipart` en una versión parcheada que supere el análisis de Trivy.
- Verificaremos la decisión comprobando que la suite existente pasa y que Trivy informa de cero vulnerabilidades altas o críticas atribuibles a `python-multipart` en el entorno analizado.
