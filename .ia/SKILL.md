---
name: python-data-engineering
description: Diretrizes obrigatórias para criar e manter projetos Python modulares de engenharia de dados usando Poetry, Ruff, pytest e MkDocs Material.
---

# Skill: projetos Python para engenharia de dados

## Objetivo e stack

Use estas regras ao criar ou alterar projetos Python de engenharia de dados. Priorize código modular, reproduzível, testável e seguro para dados.

- **Empacotamento, dependências e ambiente virtual:** Poetry.
- **Layout de código:** `src/projeto/`.
- **Lint, ordenação de imports e formatação:** Ruff.
- **Testes unitários e cobertura:** pytest e pytest-cov.
- **Documentação técnica:** MkDocs Material.
- **Configuração e metadados:** `pyproject.toml`; mantenha `poetry.lock` versionado.

Use a versão de Python declarada pelo projeto em `pyproject.toml`. Execute comandos Python e ferramentas do projeto pelo Poetry. Não introduza gerenciadores alternativos.

## Inicialização e ambiente

Para criar um projeto novo:

```sh
poetry new --src projeto
cd projeto
poetry config virtualenvs.in-project true --local
poetry env use <caminho-ou-versao-do-python-do-projeto>
poetry install
poetry add --group dev ruff pytest pytest-cov mkdocs mkdocs-material
```

Se estiver trabalhando em um projeto existente, preserve seu `pyproject.toml` e `poetry.lock`: configure o ambiente local, selecione a versão de Python compatível, então execute `poetry install`. Não recrie o projeto nem substitua arquivos de configuração sem necessidade.

Confirme que o ambiente virtual está dentro do projeto:

```sh
poetry config virtualenvs.in-project true --local
poetry env info --path
```

O caminho retornado deve apontar para `.venv` dentro da raiz do projeto. Todas as dependências de produção devem ser declaradas com `poetry add <pacote>` e as ferramentas de desenvolvimento com `poetry add --group dev <pacote>`. Execute ferramentas com `poetry run <comando>`.

## Arquitetura modular para engenharia de dados

Organize o pacote por responsabilidades e adapte os módulos às necessidades reais do sistema:

```text
projeto/
├── pyproject.toml
├── poetry.lock
├── mkdocs.yml
├── docs/
├── src/
│   └── projeto/
│       ├── __init__.py
│       ├── config/
│       ├── ingestion/
│       ├── transformations/
│       ├── validation/
│       ├── storage/
│       └── orchestration/
└── tests/
```

- Separe ingestão, transformação, validação, persistência e orquestração. Evite módulos monolíticos e dependências circulares.
- Mantenha regras de negócio em funções e módulos Python reutilizáveis, não apenas em notebooks ou scripts de execução.
- Use interfaces e contratos claros entre etapas; valide esquemas, tipos e campos obrigatórios nos limites de entrada e saída.
- Prefira funções pequenas, com entradas e saídas explícitas. Separe efeitos colaterais (I/O, banco, rede, filesystem) da lógica transformacional sempre que possível.
- Projete etapas para serem seguras em reexecuções quando aplicável; documente pressupostos de idempotência, particionamento, ordenação e tratamento de duplicatas.
- Centralize configuração; não codifique credenciais, tokens, caminhos específicos de máquina ou parâmetros de ambiente no código.
- Use logging estruturado e mensagens de erro úteis. Não registre segredos nem dados pessoais ou sensíveis; não esconda erros com exceções amplas ou valores padrão silenciosos.
- Use type hints, nomes explícitos e APIs públicas pequenas. Prefira bibliotecas padrão e dependências justificadas.
- Em transformações temporais, trate explicitamente timezone e formatos. Evite conversões ou coerções implícitas que possam alterar o significado dos dados.
- Testes devem usar dados sintéticos e pequenos fixtures; não dependa de serviços externos, credenciais ou dados reais para a suíte unitária.

## Configuração padrão do `pyproject.toml`

Adapte metadados e dependências ao projeto, preservando a arquitetura `src/projeto`:

```toml
[project]
name = "projeto"
version = "0.1.0"
description = "Pipeline de engenharia de dados"
readme = "README.md"
requires-python = ">=3.12"
dependencies = []

[tool.poetry]
packages = [{ include = "projeto", from = "src" }]

[tool.poetry.group.dev.dependencies]
ruff = "^0.11"
pytest = "^8.3"
pytest-cov = "^6.0"
mkdocs = "^1.6"
mkdocs-material = "^9.6"

[tool.ruff]
line-length = 88
src = ["src", "tests"]

[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B"]

[tool.ruff.format]
quote-style = "double"
indent-style = "space"

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "--cov=src/projeto --cov-report=term-missing --cov-fail-under=50"

[build-system]
requires = ["poetry-core>=2.0.0,<3.0.0"]
build-backend = "poetry.core.masonry.api"
```

O código de produção deve permanecer em `src/projeto`; a cobertura deve medir esse diretório, não os testes. Não remova nem reduza o limite de 50%.

## Ruff: lint, imports e formatação

Ruff é a ferramenta única de lint e formatação. A regra `I` habilita a verificação e correção da ordenação de imports.

Antes de concluir qualquer alteração de código, execute:

```sh
poetry run ruff check --fix .
poetry run ruff format .
```

Corrija todos os problemas restantes e rode os dois comandos novamente após qualquer alteração subsequente. Não use Black, isort, Flake8 ou ferramentas equivalentes em paralelo.

## Testes unitários e cobertura

- Coloque os testes em `tests/`, espelhando os módulos de `src/projeto` quando isso ajudar a localizar os casos.
- Crie ou atualize testes para toda funcionalidade nova e toda correção de comportamento.
- Cubra comportamentos e limites relevantes, incluindo entradas inválidas, dados vazios e regras de transformação.
- Mantenha testes unitários determinísticos e independentes de rede, bancos externos, credenciais e ordem de execução.
- Execute:

  ```sh
  poetry run pytest
  ```

- A suíte deve passar e atingir cobertura mínima de **50% em `src/projeto`**. O comando falha automaticamente abaixo do limite por causa de `--cov-fail-under=50`.
- Não exclua código relevante da cobertura, reduza o limite ou mascare falhas para obter um resultado verde.

## Documentação com MkDocs Material

Mantenha `mkdocs.yml` na raiz e documentação em `docs/`. Configure o tema Material:

```yaml
site_name: Documentação do projeto
theme:
  name: material
docs_dir: docs
```

Crie uma página inicial, por exemplo `docs/index.md`, e registre-a na navegação conforme o projeto crescer. Atualize a documentação quando criar ou alterar módulos, pipelines, comandos, configurações, contratos de dados ou procedimentos operacionais.

Valide a documentação antes de concluir:

```sh
poetry run mkdocs build --strict
```

Resolva erros e avisos; não desative o modo estrito para ocultar problemas.

## Definition of Done

Antes de entregar qualquer alteração:

- [ ] O projeto preserva o layout `src/projeto` e a separação modular de responsabilidades.
- [ ] Dependências e ferramentas foram declaradas e instaladas exclusivamente pelo Poetry; os comandos foram executados com `poetry run`.
- [ ] Testes unitários foram adicionados ou atualizados para o comportamento alterado.
- [ ] `poetry run ruff check --fix .` foi executado e imports foram organizados.
- [ ] `poetry run ruff format .` foi executado.
- [ ] `poetry run pytest` passou com cobertura de `src/projeto` igual ou superior a 50%.
- [ ] A documentação técnica relacionada foi atualizada.
- [ ] `poetry run mkdocs build --strict` passou sem avisos ou erros.
- [ ] Falhas ou verificações não executadas foram relatadas com clareza; não declare sucesso sem evidência.

## O que não fazer

- Não use `pip`, `pip install`, `python -m pip`, `pipx` ou outro gerenciador para instalar dependências do projeto.
- Não instale ferramentas do projeto globalmente; use `poetry add --group dev` e `poetry run`.
- Não mantenha lógica central de produção somente em notebooks, scripts monolíticos ou comandos de orquestração.
- Não misture responsabilidades de ingestão, transformação, validação, persistência e orquestração sem uma razão explícita.
- Não ignore erros, converta dados silenciosamente ou registre dados sensíveis.
- Não use ferramentas de lint/formatação concorrentes com Ruff.
- Não conclua uma tarefa de código sem rodar Ruff e pytest, nem aceite cobertura inferior a 50%.
- Não ignore a documentação correspondente nem contorne `mkdocs build --strict`.
