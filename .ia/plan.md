# Plano de criação do projeto F1 Data Engineering

## 1. Objetivo

Construir um projeto Python modular para coletar, validar, transformar e disponibilizar dados históricos da OpenF1 API, com execução reproduzível, testes automatizados e documentação técnica.

O documento [doc_api.md](./doc_api.md) é a referência inicial dos endpoints e campos. Antes de implementar cada integração, confira a documentação oficial da API para validar disponibilidade e comportamento atuais.

## 2. Escopo inicial

### Incluído no MVP

- Consumir dados históricos em JSON da OpenF1 API (`https://api.openf1.org/v1`).
- Permitir selecionar ano, evento (`meeting_key`), sessão (`session_key`) e piloto (`driver_number`) quando aplicável.
- Implementar um cliente HTTP reutilizável e integrações modulares por domínio de dados.
- Preservar os dados recebidos e produzir dados validados e transformados em um destino configurável.
- Disponibilizar uma forma documentada de executar a coleta e observar seus resultados.
- Testar transformações, validações e comportamento do cliente sem depender da API real.

### Fora do MVP

- Dados em tempo real, que exigem assinatura paga segundo a referência atual.
- Persistência em banco, data warehouse ou cloud específicos antes de uma decisão arquitetural.
- Dashboards, modelos preditivos e análises de negócio que não estejam definidos.
- Cobertura de todos os endpoints antes de validar o fluxo ponta a ponta com um conjunto prioritário.

### Endpoints candidatos ao primeiro fluxo

Começar pelos dados de referência e resultados que permitem identificar e contextualizar uma sessão:

1. `/meetings` e `/sessions` — calendário, eventos e sessões.
2. `/drivers` — pilotos participantes.
3. `/laps` e `/session_result` — voltas e resultados.
4. `/weather`, `/pit` e `/stints` — contexto da sessão, paradas e pneus.

Adicionar `/car_data`, `/location`, `/position`, `/race_control` e os demais endpoints em etapas, considerando seu volume, granularidade e utilidade para os casos de uso acordados.

## 3. Arquitetura proposta

Aplicar o layout `src/` definido em [SKILL.md](./SKILL.md). Neste repositório, o pacote existente é `f1`, portanto usar `src/f1/` (o nome `projeto` no skill é um placeholder, não motivo para renomear o pacote).

```text
src/f1/
├── config/           # configuração e validação de parâmetros
├── clients/          # transporte HTTP e cliente OpenF1
├── ingestion/        # coleta por domínio/endpoint
├── schemas/          # contratos e validação de estruturas de dados
├── transformations/  # normalização e regras de transformação
├── storage/          # interfaces e implementação do destino escolhido
├── pipelines/        # composição das etapas de coleta e processamento
└── cli.py            # comandos de execução, se necessários
tests/
docs/
```

Separar responsabilidades para manter o cliente HTTP independente das integrações de endpoint; as integrações independentes da persistência; e as transformações testáveis sem rede ou armazenamento externo.

## 4. Fases de implementação

### Fase 0 — Alinhamento e decisões técnicas

- [ ] Confirmar os casos de uso prioritários e os endpoints necessários ao MVP.
- [ ] Definir intervalo histórico inicial, parâmetros obrigatórios e forma de execução (CLI, chamada programática ou ambas).
- [ ] Escolher o destino e os formatos para dados brutos e transformados; avaliar volume, custo, consulta e reprocessamento antes da decisão.
- [ ] Confirmar se a ingestão usará apenas JSON no MVP; CSV fica como alternativa a avaliar.
- [ ] Registrar decisões e pressupostos em `docs/architecture.md`.

**Saída:** escopo do MVP, endpoints prioritários e decisões de armazenamento/formato documentados.

### Fase 1 — Fundação do projeto

- [ ] Preservar Poetry como único gerenciador de dependências e ambiente virtual dentro do projeto.
- [ ] Revisar `pyproject.toml` para refletir o pacote real (`f1`) e declarar Ruff, pytest, pytest-cov e MkDocs Material no grupo de desenvolvimento.
- [ ] Configurar Ruff, ordenação de imports, formatação e pytest com cobertura mínima de 50% sobre `src/f1`.
- [ ] Criar a estrutura modular em `src/f1/`, `tests/` e `docs/`.
- [ ] Criar `mkdocs.yml` e a página inicial da documentação.

**Critério de aceite:** `poetry install` configura o projeto; Ruff, pytest e `mkdocs build --strict` podem ser executados via `poetry run`.

### Fase 2 — Cliente OpenF1 e contratos

- [ ] Implementar configuração da URL base, timeout e parâmetros de consulta.
- [ ] Criar cliente HTTP centralizado que trate respostas JSON, códigos de erro e falhas de transporte de forma explícita.
- [ ] Implementar comportamento controlado para falhas transitórias, sem ocultar erros nem repetir indefinidamente.
- [ ] Construir parâmetros de filtro com codificação correta de operadores (`>`, `<`, `>=`, `<=`) e caracteres especiais.
- [ ] Definir contratos e validações de resposta para os endpoints do MVP, preservando campos desconhecidos quando necessário.
- [ ] Tratar `null`, datas ISO 8601 em UTC e unidades conforme descritas em `doc_api.md`.

**Critério de aceite:** cliente testado com respostas e erros simulados; nenhum teste unitário exige acesso externo.

### Fase 3 — Ingestão e persistência

- [ ] Implementar um módulo de ingestão por endpoint ou domínio prioritário.
- [ ] Usar `meeting_key`, `session_key`, `driver_number` e `year` de forma consistente, conforme aplicável.
- [ ] Persistir a resposta bruta antes ou junto ao processamento, de acordo com o destino definido na Fase 0.
- [ ] Definir particionamento, nomes de arquivos/tabelas, metadados de coleta e política de sobrescrita ou deduplicação.
- [ ] Considerar o volume de telemetria de `/car_data` e `/location` (cerca de 3,7 amostras por segundo, conforme `doc_api.md`) antes de incluí-los no fluxo padrão.
- [ ] Expor erros de endpoint e contexto suficiente para diagnosticar falhas sem registrar dados sensíveis.

**Critério de aceite:** executar uma coleta histórica pequena, identificar a origem e os parâmetros utilizados e reexecutá-la de forma previsível.

### Fase 4 — Transformações e qualidade dos dados

- [ ] Normalizar nomes, tipos e datas sem perder a possibilidade de rastrear os registros à resposta de origem.
- [ ] Preservar valores ausentes e tratar explicitamente strings especiais, como `+1 LAP`, sem coerções silenciosas.
- [ ] Validar chaves e relações entre eventos, sessões, pilotos e registros associados.
- [ ] Implementar verificações de esquema, campos essenciais, duplicatas e intervalos plausíveis onde houver regras acordadas.
- [ ] Documentar regras e limitações específicas: segmentos de setores indisponíveis em corridas; campeonatos beta disponíveis somente em corridas; intervalos e dados de tempo real sujeitos à disponibilidade do endpoint.
- [ ] Evitar campos obsoletos. A referência indica que `pit_duration` e `country_code` devem ser removidos no fim da temporada de 2026; preferir `lane_duration` e não depender de `country_code`.

**Critério de aceite:** transformações determinísticas, cobertas por testes com dados sintéticos e com validações que falham explicitamente para dados inválidos.

### Fase 5 — Pipeline e interface de execução

- [ ] Compor configuração, ingestão, validação, transformação e persistência em um fluxo explícito.
- [ ] Disponibilizar CLI ou API programática conforme a decisão da Fase 0.
- [ ] Validar argumentos e informar exemplos de uso e erros acionáveis.
- [ ] Definir logs de início/fim, endpoint, identificadores e contagens, sem expor credenciais ou dados sensíveis.
- [ ] Documentar como selecionar ano/evento/sessão, executar uma coleta e interpretar seu resultado.

**Critério de aceite:** uma execução do fluxo ponta a ponta funciona para o cenário histórico acordado e falhas são diagnosticáveis.

### Fase 6 — Testes, documentação e entrega

- [ ] Criar testes unitários para cliente, filtros, schemas, transformações, validações e pipeline.
- [ ] Usar mocks/fixtures sintéticos para APIs e serviços externos.
- [ ] Executar `poetry run ruff check --fix .` e `poetry run ruff format .`.
- [ ] Executar `poetry run pytest` e atingir cobertura mínima de 50% em `src/f1`.
- [ ] Atualizar a documentação de arquitetura, setup, configuração, execução, endpoints suportados e limitações.
- [ ] Executar `poetry run mkdocs build --strict` sem erros ou avisos.
- [ ] Revisar `pyproject.toml`, `poetry.lock` e alterações finais; não publicar artefatos sem autorização explícita.

**Critério de aceite:** checklist do Definition of Done de `SKILL.md` concluído e resultados de validação informados.

## 5. Requisitos de qualidade

- **Reprodutibilidade:** dependências fixadas pelo Poetry e `poetry.lock` versionado.
- **Modularidade:** cada módulo tem responsabilidade clara e dependências explícitas.
- **Confiabilidade:** timeouts, erros HTTP e dados inesperados tratados explicitamente.
- **Idempotência:** comportamento de reexecução e deduplicação definido para cada destino.
- **Rastreabilidade:** manter identificadores da OpenF1 e metadados suficientes para relacionar dados processados à coleta.
- **Qualidade:** Ruff para lint, imports e formatação; pytest para testes; pelo menos 50% de cobertura de `src/f1`.
- **Documentação:** instruções atualizadas e build estrito do MkDocs passando.
- **Segurança:** não armazenar credenciais no código nem registrar segredos ou dados sensíveis.

## 6. Dependências e riscos

| Risco | Mitigação |
| --- | --- |
| Mudanças ou limitações da API | Validar endpoints na documentação oficial e tratar respostas inesperadas com erros explícitos. |
| Grande volume de telemetria | Adiar endpoints de alta frequência até definir estratégia de consulta, armazenamento e processamento. |
| Dados incompletos, `null` ou formatos especiais | Criar schemas e regras explícitas; preservar ausências e evitar conversões silenciosas. |
| Restrições de acesso a dados em tempo real | Limitar o MVP a dados históricos gratuitos; não depender de endpoints pagos. |
| Sem decisão de armazenamento ou caso de uso | Resolver na Fase 0 antes de acoplar o pipeline a uma tecnologia específica. |
| Mudanças de campos obsoletos | Evitar dependência de campos marcados como obsoletos e cobrir contratos com testes. |

## 7. Decisões ainda pendentes

- Quais perguntas de negócio ou análises o primeiro pipeline precisa responder?
- Quais endpoints compõem o primeiro recorte funcional?
- Qual será o destino inicial (arquivos locais, object storage, banco ou warehouse)?
- O formato de saída será JSON, Parquet, outro formato ou uma combinação de raw e curated?
- Como o pipeline será agendado/executado e em qual ambiente?
- Há necessidade de autenticação, dados em tempo real ou ingestão contínua?
