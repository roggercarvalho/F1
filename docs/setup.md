# Setup

Requisitos:

- Python 3.12 ou compatível;
- Poetry como único gerenciador de dependências.

```sh
poetry config virtualenvs.in-project true --local
poetry install
```

Confirme que o ambiente está em `.venv` antes de executar ferramentas:

```sh
poetry env info --path
poetry run ruff check .
poetry run pytest
poetry run mkdocs build --strict
```
