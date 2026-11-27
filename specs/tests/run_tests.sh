#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

detect_browser() {
    if [[ -n "${SELENIUM_BROWSER:-}" ]]; then
        echo "$SELENIUM_BROWSER"
        return
    fi

    if command -v firefox >/dev/null 2>&1 && command -v geckodriver >/dev/null 2>&1; then
        echo "firefox"
    elif command -v google-chrome >/dev/null 2>&1 || command -v chromium >/dev/null 2>&1 || command -v chromium-browser >/dev/null 2>&1; then
        echo "chrome"
    else
        echo "firefox"
    fi
}

usage() {
    cat <<'EOF'
Uso: ./specs/tests/run_tests.sh [opções] [-- argumentos_unittest...]

Executa os testes funcionais (unittest) em ./specs.

Opções:
  -b, --browser <firefox|chrome>  Navegador do Selenium (padrão: autodetectado)
  -u, --url <url>                 URL base da aplicação (padrão: http://localhost:8000)
  -t, --timeout <segundos>        Timeout do WebDriverWait (padrão: 10)
  -p, --pattern <padrao>          Padrão de arquivos para discovery (padrão: test_*.py)
      --headed                    Executa o navegador com interface gráfica
      --headless                  Executa o navegador em modo headless (padrão)
  -h, --help                      Exibe esta ajuda

Exemplos:
  ./specs/tests/run_tests.sh
  ./specs/tests/run_tests.sh --browser chrome --url http://localhost:8000 --headed
  ./specs/tests/run_tests.sh -- specs/tests/products/test_UCS001_manter_produtos.py
  ./specs/tests/run_tests.sh -- -k test_fp_cadastrar_produto
EOF
}

BROWSER="$(detect_browser)"
BASE_URL="${APP_BASE_URL:-http://localhost:8000}"
HEADLESS="${SELENIUM_HEADLESS:-true}"
TIMEOUT="${SELENIUM_TIMEOUT:-10}"
PATTERN="test_*.py"
EXTRA_ARGS=()

while [[ $# -gt 0 ]]; do
    case "$1" in
        -b|--browser)
            [[ $# -ge 2 ]] || { echo "Erro: '$1' requer um argumento." >&2; exit 2; }
            BROWSER="$2"
            shift 2
            ;;
        -u|--url)
            [[ $# -ge 2 ]] || { echo "Erro: '$1' requer um argumento." >&2; exit 2; }
            BASE_URL="$2"
            shift 2
            ;;
        -t|--timeout)
            [[ $# -ge 2 ]] || { echo "Erro: '$1' requer um argumento." >&2; exit 2; }
            TIMEOUT="$2"
            shift 2
            ;;
        -p|--pattern)
            [[ $# -ge 2 ]] || { echo "Erro: '$1' requer um argumento." >&2; exit 2; }
            PATTERN="$2"
            shift 2
            ;;
        --headed)
            HEADLESS="false"
            shift
            ;;
        --headless)
            HEADLESS="true"
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        --)
            shift
            EXTRA_ARGS+=("$@")
            break
            ;;
        *)
            EXTRA_ARGS+=("$1")
            shift
            ;;
    esac
done

export SELENIUM_BROWSER="$BROWSER"
export APP_BASE_URL="$BASE_URL"
export SELENIUM_HEADLESS="$HEADLESS"
export SELENIUM_TIMEOUT="$TIMEOUT"

if command -v uv >/dev/null 2>&1; then
    PYTHON_RUNNER=(uv run python)
elif [[ -x "$REPO_ROOT/.venv/bin/python" ]]; then
    PYTHON_RUNNER=("$REPO_ROOT/.venv/bin/python")
else
    PYTHON_RUNNER=(python3)
fi

cd "$REPO_ROOT"

echo "Executando testes funcionais:"
echo "  APP_BASE_URL=$APP_BASE_URL"
echo "  SELENIUM_BROWSER=$SELENIUM_BROWSER"
echo "  SELENIUM_HEADLESS=$SELENIUM_HEADLESS"
echo "  SELENIUM_TIMEOUT=$SELENIUM_TIMEOUT"
echo

# Se o usuário informou um arquivo ou módulo específico (sem iniciar com '-'),
# executa diretamente via `python -m unittest`. Caso contrário, coleta todos os
# arquivos correspondentes ao padrão sob specs/tests (mesmo sem __init__.py).
if [[ ${#EXTRA_ARGS[@]} -gt 0 && "${EXTRA_ARGS[0]}" != -* ]]; then
    exec "${PYTHON_RUNNER[@]}" -m unittest -v "${EXTRA_ARGS[@]}"
fi

mapfile -t TEST_FILES < <(find "$SCRIPT_DIR" -type f -name "$PATTERN" | sort)
if [[ ${#TEST_FILES[@]} -eq 0 ]]; then
    echo "Nenhum arquivo de teste encontrado para o padrão '$PATTERN' em $SCRIPT_DIR." >&2
    exit 1
fi

exec "${PYTHON_RUNNER[@]}" -m unittest -v "${TEST_FILES[@]}" "${EXTRA_ARGS[@]}"
