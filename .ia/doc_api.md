# OpenF1 API - Resumo

Este documento resume os principais tópicos da documentacao oficial da [OpenF1 API](https://openf1.org/docs/#api-endpoints).

## Visao geral

A OpenF1 fornece dados de Formula 1 em JSON e CSV, incluindo telemetria, cronometragem, posicoes, voltas, clima e informacoes de sessoes.

- Base URL: `https://api.openf1.org/v1`
- Dados historicos, a partir de 2023, sao gratuitos e nao exigem autenticacao.
- Dados em tempo real exigem uma assinatura paga.
- O formato de resposta padrao e JSON.
- Use `csv=true` para obter resultados em CSV.

Exemplo:

```text
https://api.openf1.org/v1/drivers?session_key=9158&driver_number=1
```

## Identificadores principais

| Parametro | Uso |
| --- | --- |
| `meeting_key` | Identifica um fim de semana de corrida ou evento de testes. |
| `session_key` | Identifica uma sessao especifica, como treino, classificacao ou corrida. |
| `driver_number` | Identifica o piloto. |
| `year` | Filtra dados pelo ano do evento. |
| `latest` | Pode ser usado em `meeting_key` ou `session_key` para obter o evento ou sessao mais recente. |

## Filtragem

Qualquer atributo da resposta pode ser usado como parametro de consulta, exceto campos que sejam arrays.

```text
https://api.openf1.org/v1/laps?session_key=9222&driver_number=55&is_pit_out_lap=true&lap_duration>=120
```

Operadores comuns em URLs:

- `=`: igualdade
- `>=`: maior ou igual
- `<=`: menor ou igual
- `>`: maior que
- `<`: menor que

Ao usar operadores em HTML ou clientes HTTP, codifique os caracteres quando necessario:

```text
position%3C=3
lap_duration%3E=120
```

Datas tambem podem ser filtradas por intervalo e aceitam diversos formatos, como `2023-09-16`, `2023-09-16T14:30:20+00:00` e `Sep 10, 2023`.

## Formato CSV

Adicione `csv=true` ao endpoint:

```text
https://api.openf1.org/v1/sessions?year=2023&csv=true
```

## Endpoints

### `GET /car_data`

Dados de telemetria dos carros, com aproximadamente 3,7 amostras por segundo.

Campos principais: `date`, `driver_number`, `meeting_key`, `session_key`, `brake`, `throttle`, `rpm`, `speed`, `n_gear` e `drs`.

Exemplo:

```text
https://api.openf1.org/v1/car_data?driver_number=55&session_key=9159&speed>=315
```

`brake` vale `0` (solto) ou `100` (pressionado). `n_gear` varia de `1` a `8`, e `0` indica neutro.

### `GET /championship_drivers` (beta)

Classificacao do campeonato de pilotos. Disponivel somente para sessoes de corrida.

Campos principais: `session_key`, `meeting_key`, `driver_number`, `position_start`, `position_current`, `points_start` e `points_current`.

```text
https://api.openf1.org/v1/championship_drivers?session_key=9839&driver_number=4
```

### `GET /championship_teams` (beta)

Classificacao do campeonato de construtores. Disponivel somente para sessoes de corrida.

Campos principais: `session_key`, `meeting_key`, `team_name`, `position_start`, `position_current`, `points_start` e `points_current`.

```text
https://api.openf1.org/v1/championship_teams?session_key=9839&team_name=McLaren
```

### `GET /drivers`

Informacoes dos pilotos em uma sessao.

Campos principais: `first_name`, `last_name`, `full_name`, `broadcast_name`, `name_acronym`, `driver_number`, `team_name`, `team_colour`, `headshot_url`, `meeting_key` e `session_key`.

```text
https://api.openf1.org/v1/drivers?driver_number=1&session_key=9158
```

### `GET /intervals`

Intervalos em tempo real entre pilotos e a diferenca para o lider. Disponivel durante corridas e atualizado aproximadamente a cada 4 segundos.

Campos principais: `date`, `driver_number`, `meeting_key`, `session_key`, `interval` e `gap_to_leader`.

```text
https://api.openf1.org/v1/intervals?session_key=9165&interval>0&interval<0.005
```

### `GET /laps`

Informacoes detalhadas sobre voltas individuais.

Campos principais: `date_start`, `lap_number`, `lap_duration`, `driver_number`, `is_pit_out_lap`, duracoes dos tres setores, velocidades em pontos intermediarios e traps, e segmentos dos setores.

```text
https://api.openf1.org/v1/laps?session_key=9161&driver_number=63&lap_number=8
```

Segmentos de setor usam valores que representam cores ou situacoes como 2048 (setor amarelo), 2049 (setor verde), 2051 (setor roxo) e 2064 (pit lane). Esses segmentos nao estao disponiveis em corridas.

### `GET /location`

Posicao aproximada dos carros no circuito, com aproximadamente 3,7 amostras por segundo.

Campos principais: `date`, `driver_number`, `meeting_key`, `session_key`, `x`, `y` e `z`.

```text
https://api.openf1.org/v1/location?session_key=9161&driver_number=81
```

As coordenadas sao relativas a um sistema cartesiano 3D; o ponto de origem nao corresponde a uma posicao fixa conhecida da pista.

### `GET /meetings`

Informacoes sobre fins de semana de corrida ou eventos de testes.

Campos principais: circuito, pais, cidade, datas, offset GMT, nome oficial do evento, status de cancelamento e `meeting_key`.

```text
https://api.openf1.org/v1/meetings?year=2026&country_name=Singapore
```

### `GET /overtakes`

Ultrapassagens registradas. Tambem inclui mudancas de posicao relacionadas a pit stops ou penalidades pos-corrida. Disponivel em corridas e pode estar incompleto.

Campos principais: `date`, `meeting_key`, `session_key`, `overtaking_driver_number`, `overtaken_driver_number` e `position`.

```text
https://api.openf1.org/v1/overtakes?session_key=9636&overtaking_driver_number=63
```

### `GET /pit`

Informacoes sobre entradas e paradas no pit lane.

Campos principais: `date`, `driver_number`, `lap_number`, `lane_duration`, `stop_duration`, `meeting_key` e `session_key`.

```text
https://api.openf1.org/v1/pit?session_key=9877&stop_duration<2.3
```

`pit_duration` esta obsoleto e sera removido no fim da temporada de 2026; use `lane_duration`.

### `GET /position`

Posicoes dos pilotos ao longo de uma sessao.

Campos principais: `date`, `driver_number`, `position`, `meeting_key` e `session_key`.

```text
https://api.openf1.org/v1/position?meeting_key=1217&driver_number=40&position<=3
```

### `GET /race_control`

Eventos de controle de corrida: bandeiras, status da sessao, incidentes, safety car e outros avisos.

Campos principais: `category`, `date`, `flag`, `message`, `scope`, `sector`, `lap_number`, `qualifying_phase`, `driver_number`, `meeting_key` e `session_key`.

```text
https://api.openf1.org/v1/race_control?flag=GREEN&session_key=9165
```

### `GET /sessions`

Informacoes sobre sessoes distintas dentro de um evento: treino, classificacao, sprint ou corrida.

Campos principais: datas de inicio/fim, circuito, pais, local, tipo e nome da sessao, ano, `meeting_key` e `session_key`.

```text
https://api.openf1.org/v1/sessions?country_name=Belgium&session_name=Race&year=2023
```

### `GET /session_result`

Resultados finais de uma sessao, publicados alguns minutos apos os resultados oficiais.

Campos principais: `position`, `driver_number`, `duration`, `gap_to_leader`, `number_of_laps`, `dnf`, `dns`, `dsq`, `meeting_key` e `session_key`.

```text
https://api.openf1.org/v1/session_result?session_key=7782&position<=3
```

Em classificacoes, `duration` e `gap_to_leader` podem conter tres valores, correspondentes a Q1, Q2 e Q3.

### `GET /starting_grid`

Grid de largada de uma corrida.

Campos principais: `position`, `driver_number`, `lap_duration`, `meeting_key` e `session_key`.

```text
https://api.openf1.org/v1/starting_grid?session_key=7783&position<=3
```

### `GET /stints`

Periodos continuos de conducao e uso de pneus por piloto.

Campos principais: `compound`, `driver_number`, `lap_start`, `lap_end`, `stint_number`, `tyre_age_at_start`, `meeting_key` e `session_key`.

```text
https://api.openf1.org/v1/stints?session_key=9165&tyre_age_at_start>=3
```

### `GET /team_radio`

Uma selecao limitada de comunicacoes de radio entre pilotos e suas equipes.

Campos principais: `date`, `driver_number`, `recording_url`, `meeting_key` e `session_key`.

```text
https://api.openf1.org/v1/team_radio?session_key=9158&driver_number=11
```

### `GET /weather`

Condicoes meteorologicas da pista, atualizadas a cada minuto.

Campos principais: `date`, `air_temperature`, `track_temperature`, `humidity`, `pressure`, `rainfall`, `wind_direction`, `wind_speed`, `meeting_key` e `session_key`.

```text
https://api.openf1.org/v1/weather?meeting_key=1208&wind_direction>=130&track_temperature>=52
```

## Convencoes de dados

- Datas sao retornadas em UTC no formato ISO 8601.
- Temperaturas sao fornecidas em graus Celsius.
- Velocidades sao fornecidas em km/h.
- Velocidade do vento e fornecida em m/s.
- Pressao e fornecida em milibares.
- Lacunas em dados de corrida podem ser representadas por `null`, e diferencas com pilotos retardatarios podem usar valores como `+1 LAP`.
- O campo `country_code` em `drivers` esta obsoleto e sera removido no fim da temporada de 2026.

## Clientes HTTP

Exemplos oficiais podem ser feitos com:

- `curl`
- Python com `urllib.request`
- R com `httr` e `jsonlite`
- JavaScript `fetch`

Para processamento em Python, a resposta JSON pode ser convertida diretamente em uma lista/dicionario e, opcionalmente, em um `pandas.DataFrame`.

## Suporte e comunidade

- Duvidas gerais e feedback da comunidade: GitHub Discussions.
- Relatos de bugs: GitHub Issues.
- Contribuicoes: consulte as orientacoes oficiais de contribuicao.
