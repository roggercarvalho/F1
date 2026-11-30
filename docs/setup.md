# Setup

Requisitos:

- Python 3.12 ou compatível;
- Poetry como único gerenciador de dependências.

```sh
poetry config virtualenvs.in-project true --local
poetry install
poetry run pre-commit install
```

Confirme que o ambiente está em `.venv` antes de executar ferramentas:

```sh
poetry env info --path
poetry run pre-commit run --all-files
poetry run ruff check .
poetry run pytest
poetry run mkdocs build --strict
```

O hook do pre-commit executa verificações locais antes dos commits. O workflow
do GitHub Actions repete essas verificações em pull requests e pushes; configure
o status check `CI / validate` como obrigatório nas regras da branch principal.
