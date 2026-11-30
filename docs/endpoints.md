# Endpoints suportados no MVP

- `meetings`: calendário e eventos;
- `sessions`: sessões de uma temporada ou evento;
- `drivers`: pilotos participantes;
- `laps`: voltas e segmentos;
- `session_result`: resultado final;
- `weather`: condições da sessão;
- `pit`: entradas e paradas;
- `stints`: períodos e compostos de pneus.

Os campos `pit_duration` e `country_code` não são tratados como contratos
dependentes no fluxo normalizado. Dados históricos podem conter `null`,
datas ISO 8601 UTC e valores especiais como `+1 LAP`, preservados sem
coerção silenciosa.
