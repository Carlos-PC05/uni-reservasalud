# ADR-0002 — Verificar la arquitectura con Import Linter

- **Estado:** aceptada
- **Fecha:** 2026-12-02
- **Decisores:** equipo de desarrollo de ReservaSalud

## Contexto

La arquitectura de puertos y adaptadores descrita en ADR-0001 separa el dominio y los casos de uso de la infraestructura. Sin una comprobación automática, un PR puede introducir un import prohibido que pase desapercibido en la revisión. El efecto puede ser transitivo. Por ejemplo, si `dominio/modelos.py` importa `smtplib` o `sqlalchemy`, `aplicacion/citas.py` también pasa a depender de esos módulos a través de su import de `modelos.py`.

## Opciones consideradas

1. **Revisión manual en cada PR.** Evita añadir una herramienta, pero depende de que quien revise detecte todos los imports prohibidos y siga sus cadenas de dependencias.
2. **Script propio con el módulo `ast`.** Permite detectar imports directos con la biblioteca estándar. Comprobar también las dependencias transitivas exige construir y mantener un grafo de imports.
3. **Contratos de Import Linter en `pyproject.toml`.** Declara los límites entre capas en la configuración del proyecto y comprueba las dependencias directas y transitivas.

## Decisión

Usamos Import Linter con tres contratos en `pyproject.toml`:

1. **Capas (`layers`).** Los imports respetan la dirección `api → adaptadores → aplicacion → dominio`. Una capa puede importar capas inferiores.
2. **Dominio (`forbidden`).** `citas_api.dominio` tiene prohibido depender de `fastapi`, `starlette`, `pydantic`, `sqlalchemy`, `psycopg`, `smtplib` y `httpx`.
3. **Aplicación (`forbidden`).** `citas_api.aplicacion` tiene prohibido depender de `fastapi`, `starlette`, `sqlalchemy`, `psycopg` y `smtplib`.

Activamos `include_external_packages = true` para incluir en el grafo tanto paquetes de terceros como los módulos de la biblioteca estándar que comprueban estos contratos.

## Consecuencias

- El comando `lint-imports` detecta infracciones entre capas y muestra la cadena de imports que las causa. La [evidencia E11a](../evidencias/lab2/E11a_20261202T170855Z.txt) muestra dos contratos rotos al introducir imports prohibidos en el dominio. La [evidencia E11b](../evidencias/lab2/E11b_20261202T170934Z.txt) muestra los tres contratos cumplidos tras retirarlos.
- Aceptamos el pequeño tiempo adicional que supone ejecutar la comprobación en pre-commit y CI.
- Una entrada en `ignore_imports` puede ocultar un incumplimiento. Cada excepción debe justificarse en una ADR para que el equipo pueda auditarla.
- El criterio de verificación es que `lint-imports` mantenga los tres contratos y que haya cero excepciones en `ignore_imports` sin una ADR que las justifique.
