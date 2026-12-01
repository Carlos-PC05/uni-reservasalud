He leído la política de uso de IA de la asignatura.

# Declaración de uso de IA · Lab 2 · E052

## Entrada 1

- **Herramienta:** Codex (OpenAI).
- **Prompt (literal, copiado tal cual):**

  ```text
  Paso B.4 — Mapa de componentes
  DÓNDE: papel o VS Code.
  Dibujad, con cajas y flechas, qué componentes intervienen al reservar una cita: navegador o curl, main.py,
  ServicioCitas, PostgreSQL, el servidor SMTP (Mailpit) y el reloj del sistema. Marcad en rojo cada flecha que
  sale de ServicioCitas hacia algo que no es Python puro.

  y pásame la imagen aquí en la terminal para que la pueda descargar
  ```

- **Código recibido (el fragmento, o la ruta del archivo donde está):** No aplica. El resultado que recibí fue el diagrama [mapa-componentes-b4.png](../mapa-componentes-b4.png).
- **Dónde lo usé (parte, archivo o pregunta):** Parte B, paso B.4, mapa de componentes de la reserva de una cita.
- **Propósito (para qué lo necesitaba):** Dibujar el recorrido de una reserva e identificar las dependencias externas de `ServicioCitas`.
- **Qué hace (con mis palabras; línea a línea si es corto):** El navegador o `curl` envía `POST /citas` a `main.py`, que llama a `ServicioCitas`. Las flechas rojas muestran que el servicio consulta el reloj del sistema, comprueba la disponibilidad y guarda la cita en PostgreSQL, y envía la confirmación por SMTP a Mailpit.
- **Evidencia de ejecución:** Codex generó el PNG con Graphviz y lo abrió para comprobar el resultado. La imagen se guardó en la raíz del repositorio y se copió a `~/Downloads/`.

<!--
Si usáis IA: borrad la línea «No he usado IA.» y copiad el bloque de abajo una vez por cada uso,
numerando las entradas (## Entrada 1, ## Entrada 2…). La entrada de ejemplo sin tocar no cuenta.
Los siete campos son obligatorios; si fue solo como tutor o para la ortografía, escribid
«no aplica» en «Código recibido» y en «Evidencia de ejecución».

## Entrada N

- **Herramienta:**
- **Prompt (literal, copiado tal cual):**
- **Código recibido (el fragmento, o la ruta del archivo donde está):**
- **Dónde lo usé (parte, archivo o pregunta):**
- **Propósito (para qué lo necesitaba):**
- **Qué hace (con mis palabras; línea a línea si es corto):**
- **Evidencia de ejecución:**
-->
