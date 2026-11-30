# Arquitetura

Decisões do MVP:

- fonte: API OpenF1, dados históricos gratuitos a partir de 2023;
- destino inicial: arquivos locais JSON;
- dados brutos preservados em `data/raw`;
- dados normalizados em `data/curated`;
- particionamento por `meeting_key` e `session_key`;
- reexecução sobrescreve os mesmos arquivos de forma previsível;
- telemetria de alta frequência fica fora do fluxo inicial.

O projeto separa configuração, transporte HTTP, ingestão, contratos,
transformações, validação, armazenamento e composição do pipeline.
