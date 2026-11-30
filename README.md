# F1 Data Engineering

Pipeline Python modular para coletar dados históricos da OpenF1 API.

## Instalacao

```sh
poetry config virtualenvs.in-project true --local
poetry install
```

## Uso

```sh
poetry run f1 collect --session-key 9161
poetry run f1 collect --meeting-key 1234 --output data
poetry run f1 collect --year 2024 --output data
```

Os resultados sao gravados em `data/raw` e `data/curated`, separados por
`meeting_key` e `session_key`.

Para abrir o dashboard de resultados históricos:

```sh
poetry run streamlit run src/f1/dashboard.py
```

Escolha um ano disponível na API, filtre pelo país sede e selecione o Grande
Prêmio. O dashboard mostra a classificação, piloto, acrônimo, equipe, voltas
e tempo. A consulta é feita diretamente na OpenF1 e os resultados ficam em
cache por uma hora.

## Comandos de desenvolvimento

```sh
poetry run task test
poetry run task lint
poetry run task format
poetry run task doc
poetry run mkdocs serve
poetry run pre-commit install
```

O comando `test` executa a suite e cobertura. `lint` verifica o projeto,
`format` aplica a formatacao e `doc` gera a documentacao em modo strict.
O `pre-commit install` configura os hooks locais, que verificam e formatam
arquivos antes de cada commit. O GitHub Actions repete as verificacoes em
pull requests e pushes.

O `mkdocs serve` inicia a documentação local em http://127.0.0.1:8000.

Consulte `docs/` para a documentacao do projeto.
