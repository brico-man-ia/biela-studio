#!/usr/bin/env bash
set -euo pipefail

# Biela Studio — Script de despliegue seguro a itch.io con butler
# Bloquea la publicación si QA no ha aprobado la build o si falta la declaración de IA.

usage() {
  echo "Uso: $0 <game-slug> <itch-user/itch-game:channel> [--dry-run]"
  echo "Ejemplo: $0 pendulo-de-sal biela-studio/pendulo-de-sal:html5 --dry-run"
  exit 1
}

if [[ $# -lt 2 ]]; then
  usage
fi

SLUG="$1"
TARGET="$2"
DRY_RUN="${3:-}"

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
GAME_DIR="${REPO_ROOT}/games/${SLUG}"
DIST_DIR="${GAME_DIR}/dist"
QA_VERDICT="${GAME_DIR}/qa/qa-verdict.json"
ITCH_PAGE="${GAME_DIR}/marketing/itch-page.md"

echo "==> [Biela Studio] Verificando precondiciones para '${SLUG}'..."

# 1. Verificar directorio y build HTML5
if [[ ! -f "${DIST_DIR}/index.html" ]]; then
  echo "ERROR: No existe ${DIST_DIR}/index.html. Compila la build primero." >&2
  exit 2
fi

# 2. Verificar GATE DE QA (obligatorio, con poder de veto)
if [[ ! -f "${QA_VERDICT}" ]]; then
  echo "BLOQUEADO: No existe ${QA_VERDICT}. QA debe jugar y emitir veredicto antes de publicar." >&2
  exit 3
fi

QA_STATUS="$(jq -r '.status // "MISSING"' "${QA_VERDICT}")"
if [[ "${QA_STATUS}" != "APPROVED" ]]; then
  QA_REASON="$(jq -r '.summary // "Sin resumen"' "${QA_VERDICT}")"
  echo "BLOQUEADO POR QA: status=${QA_STATUS} — ${QA_REASON}" >&2
  exit 4
fi
echo "  [OK] QA Veredicto: APPROVED"

# 3. Verificar declaración explícita de uso de IA en la ficha de itch.io
if [[ ! -f "${ITCH_PAGE}" ]]; then
  echo "ERROR: Falta ${ITCH_PAGE} con la ficha de itch.io y declaración de IA." >&2
  exit 5
fi

if ! grep -qiE "generado por IA|100% IA|AI-generated|100% AI" "${ITCH_PAGE}"; then
  echo "ERROR: ${ITCH_PAGE} no contiene la declaración obligatoria de uso de IA." >&2
  exit 6
fi
echo "  [OK] Declaración de uso de IA verificada en itch-page.md"

# 4. Modo dry-run o subida real con butler
if [[ "${DRY_RUN}" == "--dry-run" ]]; then
  echo "==> [DRY-RUN] Todas las validaciones pasaron. Comando listo para ejecutar:"
  echo "    butler push \"${DIST_DIR}\" \"${TARGET}\""
  exit 0
fi

if ! command -v butler >/dev/null 2>&1; then
  echo "ERROR: 'butler' no está instalado en PATH. Instálalo desde https://itch.io/docs/butler/installing.html" >&2
  exit 7
fi

if [[ -z "${BUTLER_API_KEY:-}" ]]; then
  echo "ERROR: Falta la variable de entorno BUTLER_API_KEY." >&2
  exit 8
fi

echo "==> Ejecutando butler push hacia ${TARGET}..."
butler push "${DIST_DIR}" "${TARGET}"
echo "==> Publicación completada."
