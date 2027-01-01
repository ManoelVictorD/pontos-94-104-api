# Design: pontos-94-104-api

Identidade de trilho de contagem: ameixa profunda no topo, creme quente no corpo, coral de sinal e trilho lateral fixo com 93, 94 e 104 marcando a virada. O medidor circular de pontos é a peça central do resultado. Estrutura, paleta e tipografia próprias, diferentes do modelo e sem a paleta da Armadaine.

Dor: a exigência sobe todo 1º de janeiro e a pessoa não sabe se fechou a regra de 2026, quanto falta na de 2027 nem quando fecha.

Fonte e data: EC 103/2019, arts. 15 e 16, virada de 2027 repercutida em 27 a 30/12/2026 e conferida em 31/12/2026.

Limites: não acessa o CNIS nem o Meu INSS, não calcula valor de benefício e não cobre pedágio nem tempo especial.

## Jornada da tarefa principal
Blueprint de serviço, percurso cognitivo, divulgação progressiva e tree testing como práticas de UX da jornada. Estados vazio, erro, carregando e sucesso, foco visível e movimento reduzido. Exemplos prontos mostram fechou em 2026, quase lá, homem nos 104 e sem contribuir mais.

## Arsenal aplicado (referência, decisão, evidência)

- Referência estudada: fastapi/fastapi (arsenal, API e OpenAPI). Decisão sustentada: API pequena com validação por tipos e OpenAPI automático, rotas claras e ETag na regra pública. Evidência no produto: `app.py` com OpenAPI, ETag e webhook assinado; demo espelhada com contrato testado.
- Referência estudada: OpenAPITools/openapi-generator (arsenal, contrato único). Decisão sustentada: um contrato só para API, CLI e demo, sem recalculo divergente. Evidência no produto: teste de contrato demo igual API campo a campo.
- Referência estudada: Orange-OpenSource/hurl e keploy/keploy (arsenal, testes de API). Decisão sustentada: contrato de API executável e teste nascido do uso real, incluindo suíte adversária. Evidência no produto: `tests/test_api.py`, `tests/test_adversario_api.py` e fuzz do parser no CI.
