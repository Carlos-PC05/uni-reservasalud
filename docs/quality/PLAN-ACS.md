# Plan de ACS · ReservaSalud · v0.1

Cada cambio de este plan se revisa por Pull Request. La configuración ejecutable vive en `.github/workflows/`, `.pre-commit-config.yaml`, `pyproject.toml` y `sonar-project.properties`.

| Versión | Fecha | Autor | Cambios |
|---|---|---|---|
| 0.0 | — | — | Plantilla vacía |
| 0.1 | 2026-12-02 | @Carlos-PC05 | Alcance, requisitos medibles, pruebas, gates, seguridad y línea base del Lab 2 |

## 1. Propósito, alcance y contexto · Lab 2

`citas-api` es el servicio HTTP de ReservaSalud para consultar especialidades, reservar y cancelar citas, consultar el historial y emitir avisos por SMS. Lo consumen las aplicaciones de pacientes y el personal de clínica que gestiona citas. El plan cubre la API, sus reglas, los adaptadores PostgreSQL y SMTP, y la cadena de entrega. Las prioridades son proteger los datos, mantener el comportamiento de las citas y poder verificar cambios sin depender de servicios externos en las pruebas unitarias.

En la Parte C, `servicio_citas.py` concentraba 10 cambios frente a 3 de `main.py` y obtuvo 240 puntos de hotspot frente a 15 según el cálculo de la guía. Marta Ruiz hizo 8 de los 10 cambios (80 %), señal de concentración de conocimiento. En ese mismo archivo, Ruff midió un V(G) de 13 en `reservar`, 5 en `cancelar` y 2 en `historial`. El §12 distingue la medición local de la captura posterior de SonarQube Cloud.

| ID | Característica y subcaracterística | Requisito medible | Medición y evidencia |
|---|---|---|---|
| RC-1 | Seguridad · Confidencialidad | 0 vulnerabilidades altas o críticas abiertas más allá del plazo del §8 | Semgrep y Trivy en G1, SonarQube Cloud en G2 y fechas de las alertas o issues |
| RC-2 | Mantenibilidad · Modularidad | 0 contratos de arquitectura rotos en `main` | `lint-imports` en G0 y G1. Evidencia E11b |
| RC-3 | Mantenibilidad · Capacidad para ser probado | 100 % de las unitarias pasan con Docker parado y la suite completa tarda ≤ 2 s de media en cinco ejecuciones locales | Resumen de pytest y evidencias E10a y E10b. Reloj fijo para el límite de 24 h |
| RC-4 | Adecuación funcional · Corrección | 100 % de las pruebas de caracterización pasan en cada PR que modifica el servicio | `pytest -m caracterizacion` con PostgreSQL y Mailpit. Evidencia del job G1 |
| RC-5 | Fiabilidad · Disponibilidad | Borrador para Lab 5. ≥ 99,9 % de comprobaciones de disponibilidad satisfactorias en una ventana móvil de 30 días | Sonda HTTP por minuto, con éxito si recibe HTTP 200 dentro de 2 s. Panel y presupuesto de error de G6. Umbrales por validar en Lab 5 |

## 2. Marco normativo · Lab 2

- **RGPD.** Una cita vinculada a un paciente puede revelar información de salud. Aplicamos minimización y protección reforzada. Las pruebas, capturas y evidencias usan datos sintéticos. Los logs omiten nombres, teléfonos, especialidades asociadas a pacientes y cuerpos de petición. Los prompts usan ejemplos sintéticos y excluyen datos de pacientes y credenciales. Para un despliegue real se documentarán la base jurídica, la condición aplicable a datos de salud y los plazos de retención. [RGPD, arts. 5, 6, 9 y 32](https://eur-lex.europa.eu/eli/reg/2016/679/oj).
- **CRA y NIS2.** Si ReservaSalud opera como SaaS, se evaluará NIS2 según el tipo de proveedor, el tamaño, el sector y la normativa nacional aplicable. El CRA se evaluará si se comercializa un producto con elementos digitales del que el servicio sea una solución remota necesaria. La clasificación depende del modelo de despliegue y de la entidad operadora. [CRA](https://eur-lex.europa.eu/eli/reg/2024/2847/oj) · [NIS2](https://eur-lex.europa.eu/eli/dir/2022/2555/oj).
- **AI Act.** Consideramos provisionalmente de riesgo mínimo la sugerencia de huecos si se limita a ordenar franjas disponibles y deja la decisión al usuario. En Lab 3 se revisará la clasificación, especialmente si cambia el propósito hacia triaje o priorización clínica. Si el usuario interactúa directamente con un sistema de IA se evaluará el deber de transparencia. [AI Act, art. 50 y anexo III](https://eur-lex.europa.eu/eli/reg/2024/1689/oj).

## 3. Organización y roles · Lab 2

R ejecuta, A responde por la decisión, C asesora e I recibe información.

| Actividad | Autor @Carlos-PC05 | Revisor @isramrtnz | Profesor · Tech Lead |
|---|---|---|---|
| Implementar, probar y aportar evidencias | R/A | C | I |
| Revisar el PR y aprobar cambios del autor como propietario del código | C | R/A | I |
| Aprobar el plan de ACS y sus cambios de umbral | R | C | A |
| Evaluar excepciones a un gate y registrar la decisión | R | C | A |

Los propietarios de código están registrados en [CODEOWNERS](../../.github/CODEOWNERS). La revisión de un cambio requiere un propietario distinto del autor.

## 4. Objetivos de calidad (SLI, SLO y presupuesto de error) · Lab 5

Se completa en Lab 5. RC-5 recoge el borrador de disponibilidad.

## 5. Estándares y Definition of Done · Lab 2

- Los commits siguen Conventional Commits y el PR enlaza el issue que describe el cambio y su criterio de aceptación.
- Ruff, Import Linter y los demás gates aplicables pasan. El PR tiene la revisión exigida en G3.
- La caracterización pasa con PostgreSQL y Mailpit. Los cambios funcionales actualizan las pruebas que documentan el comportamiento acordado.
- El PR enlaza las evidencias necesarias y declara el uso de IA en [el registro del laboratorio](../lab2-ia.md) cuando corresponda, con la herramienta, el propósito y la verificación humana.

## 6. Estrategia de pruebas · Lab 2 y Lab 3

- **Base unitaria.** `tests/unit/` prueba casos de uso y traducción HTTP con repositorio en memoria, notificador espía y reloj fijo. El reloj permite comprobar de forma reproducible la cancelación con 24 h y 1 min, 24 h exactas y 23 h 59 min.
- **Caracterización.** `tests/caracterizacion/` conserva el comportamiento observado de la API usando PostgreSQL y Mailpit reales y datos sintéticos. G1 ejecuta ambas suites y publica la cobertura de líneas y ramas. Lab 3 añade la medición por mutación prevista en G5.

## 7. Quality Gates · Lab 2 (G0–G3), Lab 3 (G5), Lab 4 (G4), Lab 5 (G6)

| Gate y estado | Criterio | Umbral | Acción | Responsable | Evidencia |
|---|---|---|---|---|---|
| G0 · Implantado localmente | Higiene, estilo, secretos y arquitectura en pre-commit | 0 fallos en los hooks aplicables | Hard. Impide el commit local | Autor | `.pre-commit-config.yaml`, `.gitleaksignore`, E12a y E12b |
| G1 · Implantado en CI | Build, Ruff, Import Linter, pytest, SAST Semgrep y SCA Trivy | 100 % de pruebas pasan, 0 errores de estilo, contratos rotos o hallazgos bloqueantes de Semgrep, y 0 CVE altas o críticas con corrección disponible detectadas por Trivy | Hard. Falla el job correspondiente | Autor y revisor | `.github/workflows/calidad.yml`, `.semgrep/`, artefacto `cobertura`, E13a y E13b |
| G2 · Implantado en CI | Quality Gate Sonar way de SonarQube Cloud sobre código nuevo | Veredicto OK del perfil configurado. La guía fija como referencia ≥ 80 % de cobertura, ≤ 3 % de duplicación y 100 % de hotspots revisados | Hard. Falla el job si el quality gate falla | Autor y revisor | `sonar-project.properties`, job «G2 · SonarQube Cloud (Sonar way)», E13b |
| G3 · Implantado en configuración | Revisión de un propietario distinto del autor | ≥ 1 aprobación válida de Code Owner. G1 y G2 en verde según la Definition of Done | Hard cuando el ruleset aplica a la rama | Revisor y Tech Lead | `.github/CODEOWNERS`, ruleset «main protegida» y evidencia E14 pendiente |
| G4 · Planificado, Lab 4 | Seguridad y trazabilidad del artefacto de release | Borrador. SBOM publicada, artefacto verificable y 0 vulnerabilidades críticas o altas bloqueantes | Hard. Detener la publicación ante incumplimiento | Autor y Tech Lead | SBOM, escaneo y ejecución de release |
| G5 · Planificado, Lab 3 | Eficacia de las pruebas por mutación en reglas de dominio | Borrador. ≥ 70 % de mutantes eliminados en el alcance acordado | Soft inicialmente. Abrir issue para revisar mutantes supervivientes | Autor y revisor | Informe de mutación y issue de seguimiento |
| G6 · Planificado, Lab 5 | Disponibilidad y consumo del presupuesto de error | Borrador. SLO de RC-5. Un 0,1 % de comprobaciones fallidas agota el presupuesto de 30 días | Soft. Avisar y priorizar el trabajo de fiabilidad | Tech Lead y autor | Panel de SLI, alerta y registro de incidentes |

El ruleset «main protegida» figura activo y exige una aprobación de Code Owner, pero su selector de ramas está vacío y GitHub no devuelve reglas efectivas para `main`. El bloqueo de G3 sigue pendiente de verificar con E14 una vez que el ruleset apunte a `main`.

## 8. Seguridad y cadena de suministro · Lab 2 y Lab 4

El autor registra cada hallazgo confirmado en un issue y hace seguimiento hasta su mitigación o corrección. El plazo se cuenta desde la detección. Las vulnerabilidades **críticas se corrigen o mitigan en 48 h** y las **altas en 7 días naturales**. Cualquier excepción se documenta con responsable, vencimiento y aprobación del Tech Lead.

Gitleaks detecta secretos en pre-commit. Semgrep analiza el código en CI y Trivy las dependencias con corrección disponible según la configuración del job. Dependabot complementa el control entre ejecuciones del pipeline con alertas y actualizaciones de dependencias. SonarQube Cloud revisa el código nuevo y publica el estado de su quality gate.

## 9. Despliegue y gestión de cambios · Lab 4

## 10. Observabilidad e incidentes · Lab 5

## 11. Fiabilidad y resiliencia · Lab 5

## 12. Métricas e informes · Lab 2 y Lab 5

| Métrica | Línea base de Parte C | v1.0.0 |
|---|---|---|
| Frecuencia de cambios del hotspot | 10 cambios en `servicio_citas.py` frente a 3 en `main.py` en `e3f7dd6` | Archivo heredado retirado. Pendiente recalcular sobre las capas nuevas con una ventana comparable |
| Puntuación de hotspot | 240 en `servicio_citas.py` frente a 15 en `main.py`, cálculo de la guía | Pendiente medir |
| Concentración de cambios | Marta Ruiz 8/10 (80 %) y Óscar Lema 2/10 (20 %) en `servicio_citas.py` | Pendiente medir por módulo |
| V(G) máxima | 13 en `reservar` sobre `e3f7dd6`. Cancelar tenía 5 e historial 2 | 8 en `validar_solicitud` (`dominio/modelos.py`), medido con Ruff C901 sobre `3690606` |
| Total de pruebas | Pendiente en la Parte C | 44 recogidas por pytest (31 de caracterización y 13 unitarias) |
| SonarQube Cloud · vulnerabilidades, hotspots, duplicación y deuda | La captura inicial E4 no devolvió métricas. La captura posterior del proyecto registró 7 vulnerabilidades, 0 hotspots, 0,0 % de duplicación y 89 min de deuda (0,7 %) | Último análisis publicado de `main` consultado el 2026-12-02. 1 vulnerabilidad y ratio de deuda del 0,0 %. Hotspots, duplicación y minutos de deuda pendientes de registrar |
| Duración de las suites por prueba | Pendiente en la Parte C | Referencia posterior al refactor en E10a. Caracterización 31 pruebas a 4.641,1 ms/prueba. Unitarias 13 pruebas a 6,4 ms/prueba |
| Cobertura de líneas y ramas | Pendiente de una captura comparable | Pendiente registrar desde el artefacto `cobertura` de G1 |

La captura original E5 documenta la frecuencia de cambios. El recuento por autor y V(G) se verificaron de nuevo sobre el mismo commit porque esas dos órdenes fallaron en la captura inicial. [Índice de evidencias del Lab 2](../evidencias/lab2/INDICE.md).

## 13. Riesgos · Lab 2

| Riesgo | Probabilidad | Impacto | Mitigación |
|---|---|---|---|
| Concentración de conocimiento en la agenda. Una persona hizo el 80 % de los cambios en el hotspot heredado | Alta | Alto | Revisar cambios en pareja, rotar la revisión de agenda y registrar decisiones en ADR y pruebas |
| Exposición de datos de pacientes en logs, evidencias o prompts | Media | Alto | Usar datos sintéticos, omitir campos identificativos y revisar capturas antes de publicarlas |
| Vulnerabilidad nueva entre dos ejecuciones de CI | Media | Alto | Atender avisos de Dependabot y aplicar los plazos del §8 |
| Fusión sin revisión si se desactiva la protección de `main` | Media | Alto | Verificar el ruleset y conservar E14 antes de dar por validado el bloqueo de G3 |

## 14. Mejora continua y revisión · Lab 2

Revisamos el plan al cierre de cada laboratorio y antes de cada release. También se revisa tras un incidente relevante o un cambio de arquitectura, alcance o umbrales. El autor propone el cambio en PR, @isramrtnz lo revisa y el profesor, como Tech Lead, aprueba los cambios de política. El historial queda en la tabla de versiones, los PRs y el historial de Git. Las decisiones de arquitectura se registran en `docs/adr/` y las comprobaciones en el índice de evidencias.
