# pontos-94-104-api

API local e CLI que contam os pontos da aposentadoria na virada de 2027: 94 pontos para mulheres e 104 para homens, com a data exata de fechamento e a idade mínima progressiva ao lado.

**Demo:** https://manoelvictord.github.io/pontos-94-104-api/

## A dor

A exigência da regra de pontos sobe todo 1º de janeiro e a pessoa não sabe se fechou a regra de 2026, quanto falta na de 2027 nem quando a conta fecha. Quem não fechou até 31/12/2026 pode trabalhar meses a mais sem ter planejado.

Fonte e data: Emenda Constitucional 103/2019, arts. 15 e 16, com a virada de 2027 repercutida em 27 a 30/12/2026 e conferida em 31/12/2026. Em 01/01/2027 os pontos vão a 94 (mulheres) e 104 (homens) e a idade mínima progressiva a 60 e 65 anos.

## O que faz

API FastAPI e CLI: recebe sexo, data de nascimento e tempo de contribuição em dias (sem nome, CPF nem senha) e devolve pontos atuais, se a regra de 2026 fechou até 31/12/2026, a data exata em que fecha a regra de 2027, a data da idade progressiva, o fechamento mais cedo, norma e vigência, com OpenAPI, cache com ETag, webhook de mudança assinado e demo com núcleo espelhado e contrato testado.

## Como usar

```bash
pontos-94-104-api consultar --sexo feminino --data-nascimento 1967-01-01 --tempo-contribuicao-dias 12410 --data-referencia 2027-01-01
pontos-94-104-api servir
```

Rotas: `POST /v1/pontos`, `GET /v1/pontos`, `GET /v1/regra`, `GET /v1/fontes`, `GET /v1/metodologia`, `GET /v1/mudancas`, `POST /v1/webhooks` e `GET /health`, com OpenAPI em `/docs`.

## Limites honestos

Não acessa o CNIS nem o Meu INSS e não substitui orientação previdenciária. Fora do recorte: pedágio, aposentadoria especial, professor, tempo rural, conversão de tempo especial e valor do benefício. A projeção supõe contribuição contínua, salvo pedido contrário, e o tempo informado precisa ser o tempo reconhecido.

Ferramenta educativa e gratuita, sem vínculo com órgão público. Não coleta dados, não pede senha e não substitui orientação profissional do caso concreto. Fatos conferidos em 31/12/2026; frescor dos dados até 28/02/2027, com gate que falha ao vencer.

## Segurança

Baseline de segurança do programa aplicada integralmente: CSP restritiva, sem innerHTML com dado externo, testes unitários, de integração, fuzz, mutação, gate visual com console silencioso e axe, CodeQL, Semgrep, gitleaks, trufflehog, Scorecard, SBOM e proteção da branch main com checks obrigatórios. Modelo de ameaças em `THREAT-MODEL.md`.

Tripwire de deteccao (A49): https://canarytokens.com/traffic/lmmbe8zkyktpxh1g1twokp9su/post.jsp

## Licença

MIT. Autor: Manoel Victor Duarte.

Matriz de testes: docs/MATRIZ-TESTES.md
