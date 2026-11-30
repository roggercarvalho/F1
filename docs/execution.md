# Execução

Colete por sessão:

```sh
poetry run f1 collect --session-key 9161
```

Colete por evento ou ano:

```sh
poetry run f1 collect --meeting-key 1234
poetry run f1 collect --year 2024 --output data
```

Use `--driver-number` para limitar os dados compatíveis com o filtro.
Os identificadores encontrados são registrados no diretório de saída.

Falhas HTTP, transporte e JSON são representadas por exceções específicas,
com contexto do endpoint. Não são necessários credenciais ou dados reais nos
testes unitários.

## Dashboard Streamlit

Inicie o dashboard de resultados:

```sh
poetry run streamlit run src/f1/dashboard.py
```

O dashboard busca na API as temporadas disponíveis, permite filtrar o país
sede e selecionar um Grande Prêmio. Para cada corrida selecionada, combina
`session_result` com `drivers` e mostra posição, piloto, acrônimo, equipe,
voltas e tempo. Os resultados da API ficam em cache por uma hora para reduzir
requisições repetidas.
