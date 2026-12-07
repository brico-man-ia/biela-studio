# Pipeline de Publicación en itch.io (`butler`)

## 1. Filosofía de distribución
- **Formato principal:** HTML5 (jugable en el navegador directamente dentro de la página de itch.io). Reduce a cero la fricción para que un desconocido pruebe el juego desde un enlace de YouTube.
- **Formato secundario (opcional):** ZIP descargable guardado también en `games/<slug>/dist/`.
- **Herramienta oficial:** [`butler`](https://itch.io/docs/butler/) (CLI oficial de itch.io) para subidas incrementales, reproducibles y versionadas.

## 2. Requisitos de cuenta (a configurar con el fundador humano)
Para habilitar `butler` desde este entorno necesitaremos:
1. Crear la cuenta de itch.io del estudio (ej. `biela-studio.itch.io`) y el proyecto del juego en borrador (*Draft*).
2. Generar una **API Key de butler** en itch.io (`Account Settings → API Keys`).
3. Guardar la clave de forma segura como secreto de entorno (`BUTLER_API_KEY`) cuando llegue el momento de la primera subida (nunca pegada en texto plano en el chat ni commiteada en Git).

## 3. Declaración obligatoria de uso de IA
Cumplimos estrictamente las normas de transparencia de itch.io:
- En la configuración del proyecto en itch.io activamos la clasificación correspondiente de **contenido generado por IA**.
- Incluimos el bloque estándar de [`pipelines/butler/itch-ai-disclosure.md`](../pipelines/butler/itch-ai-disclosure.md) al pie de cada página de juego.

## 4. Flujo de despliegue (Fase 1)
1. `qa-gatekeeper` ejecuta la suite real sobre `games/<slug>/dist/` y emite `qa-verdict.json` con `"status": "APPROVED"`.
2. `growth-youtube` prepara la ficha y capturas en `games/<slug>/marketing/`.
3. El fundador humano revisa la build, el informe de QA y la ficha, y da **aprobación explícita**.
4. Se ejecuta:
   ```bash
   ./pipelines/butler/deploy_itch.sh <slug> <itch-user>/<itch-game>:html5
   ```
5. El script verifica automáticamente:
   - Que `games/<slug>/qa/qa-verdict.json` tiene `"status": "APPROVED"`.
   - Que existe `games/<slug>/dist/index.html`.
   - Que existe la declaración de IA en `games/<slug>/marketing/itch-page.md`.
   - Solo entonces ejecuta `butler push` (o `--dry-run` si se pasa el flag).
