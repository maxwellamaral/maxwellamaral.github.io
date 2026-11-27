# Ambiente de testes

## Instalação

1. Na raiz do repositório, crie o ambiente virtual (`.venv`) e instale as dependências com `uv sync`
2. Execute os testes, scripts ou notebooks com `uv run` ou pelo script auxiliar:
   - `./specs/tests/run_tests.sh` (autodetecta navegador, suporta `--browser`, `--url`, `--headed`, `--timeout`)
   - `uv run python specs/tests/products/test_UCS001_manter_produtos.py`
   - `uv run jupyter notebook`



## Modo de uso

```Shell

./specs/tests/run_tests.sh
./specs/tests/run_tests.sh --browser chrome --url http://localhost:8000 --headed
./specs/tests/run_tests.sh -- -k test_fp_cadastrar_produto
./specs/tests/run_tests.sh -- specs/tests/products/test_UCS001_manter_produtos.py
```

## TODO

| Necessidade                                                            | Status |
| ---------------------------------------------------------------------- | ------ |
| Verificar a possibilidade de executar testes para quaisquer fronts web | 🆕     |
