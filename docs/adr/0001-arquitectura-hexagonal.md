# ADR-0001 — Adoptar puertos y adaptadores en citas-api

- **Estado:** aceptada
- **Fecha:** 2026-12-02
- **Decisores:** equipo de desarrollo de ReservaSalud

## Contexto

En la Parte C, `servicio_citas.py` concentraba las reglas de negocio, el acceso a PostgreSQL y el envío de avisos por SMTP. En el commit `e3f7dd6`, Ruff midió un V(G) de 13 en `reservar`, 5 en `cancelar` y 2 en `historial`. El archivo obtuvo 240 puntos de hotspot frente a 15 de `main.py` y acumuló 10 cambios frente a 3. Una sola persona hizo 8 de esos 10 cambios (80 %), señal de riesgo de bus factor por concentración de conocimiento. La captura posterior de SonarQube Cloud registró un ratio de deuda del 0,7 % y 89 minutos de deuda estimada para el proyecto. El plan recoge la procedencia de estas cifras y las limitaciones de las capturas iniciales. [Línea base del Plan de ACS](../quality/PLAN-ACS.md#12-métricas-e-informes--lab-2-y-lab-5).

La cancelación ilustra el problema de testabilidad. Con el reloj del sistema dentro del servicio, probar exactamente el límite de 24 horas exige controlar el instante que recibe la regla. El acoplamiento con PostgreSQL y SMTP también obliga a preparar esos servicios para comprobar reglas que podrían ejecutarse en memoria.

## Opciones consideradas

1. **Arquitectura hexagonal con puertos y adaptadores.** Los casos de uso reciben la persistencia, las notificaciones y el reloj mediante interfaces del dominio. Las implementaciones reales y los dobles se eligen al montar la aplicación.
2. **Capas clásicas sin inversión de dependencias.** Separar HTTP, negocio y persistencia facilitaría localizar el código. Los casos de uso seguirían acoplados a las implementaciones concretas, lo que dificulta sustituirlas en las pruebas.
3. **Mantener el servicio heredado y probar solo de extremo a extremo.** Evitaría el coste inmediato de la refactorización, pero conservaría el hotspot y exigiría levantar infraestructura para verificar las reglas de negocio.

## Decisión

Adoptamos puertos y adaptadores. Los casos de uso dependen de `RepositorioCitas`, `Notificador` y `Reloj`. La composición de producción conecta PostgreSQL, SMTP y el reloj del sistema. Las pruebas unitarias usan un repositorio en memoria, un notificador espía y un reloj fijo. La suite de caracterización verifica que la API mantiene el comportamiento acordado al cambiar la estructura interna.

## Consecuencias

- **Positivas.** Podemos probar el límite exacto de cancelación de forma determinista y verificar los casos de uso sin Docker. Separar las reglas de los detalles de infraestructura facilita entender y revisar los cambios.
- **Coste aceptado.** Mantenemos tres interfaces, sus implementaciones reales y sus dobles, además del cableado de la aplicación. La suite de caracterización sigue siendo necesaria para comprobar que los dobles representan el comportamiento que importa de los adaptadores reales.
- **Indicador y umbral.** Revisaremos la decisión si se incumple RC-3 del Plan de ACS. Las unitarias deben pasar al 100 % con Docker parado y su ejecución completa debe tardar como máximo 2 s de media en cinco ejecuciones locales. Si alguno de esos umbrales falla, comprobaremos si los casos de uso han vuelto a depender de infraestructura o si los puertos dificultan sustituirla. La caracterización debe seguir pasando al 100 % según RC-4.
