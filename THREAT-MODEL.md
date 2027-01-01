# Modelo de ameaças: pontos-94-104-api

## Ativos e superfícies

API HTTP local, CLI, demo estática, dados versionados da regra e webhook de mudança. Nenhum dado pessoal é coletado ou persistido: a consulta usa sexo, nascimento e tempo de contribuição informados na requisição e a auditoria guarda só contagens por rota e status.

## Catálogo A57 a A64

- A57, cobertura por catálogo: as ameaças e controles acima são a matriz
  viva deste repo; ameaça nova entra com controle e evidência na mesma
  passada, sem declarar cobertura absoluta.
- A58, ASVS por risco: API pública de consulta sem dado pessoal, com
  validação estrita de entrada, limite de requisições e erro genérico.
- A59, LLM e agente: sem LLM, agente ou MCP neste produto; a entrada é
  dado estruturado validado por esquema fechado, nunca instrução.
- A60, KEV e inventário: Dependabot, pip-audit, Socket e Scorecard no CI
  cruzam dependências pinadas com hashes contra vulnerabilidade conhecida.
- A61, SLSA e proveniência: SBOM CycloneDX, Actions fixadas por SHA com
  `actions.lock` e release pelo workflow `release.yml`.
- A62, superfícies: API local em contêiner (`Dockerfile` e
  `docker-compose.yml`), CLI e demo estática; sem Kubernetes, IoT ou mobile.
- A63, humano: segredo de webhook fora do repositório e nunca devolvido,
  CODEOWNERS em workflows e revisão de mudança de regra com fonte e data.
- A64, detecção e resposta exercitada: runbook em `docs/RUNBOOK.md`,
  drill em `docs/DRILL-ROLLBACK.md`, gate de frescor da regra e suíte
  adversária de API e webhook em `tests/`.

Tripwire de deteccao (A49): https://canarytokens.com/traffic/lmmbe8zkyktpxh1g1twokp9su/post.jsp

## Ameaças e controles

- **Entrada adversária:** campos fechados com `extra=forbid`, tipos estritos, booleano recusado como número, datas ISO validadas, intervalos limitados e erro genérico sem eco do valor recebido. Provado na suíte adversária.
- **SSRF pelo webhook:** URL só HTTPS público, sem credencial, sem porta estranha, resolução conferida contra endereço privado, redirecionamento recusado e entrega com timeout e retry limitado.
- **Esgotamento:** limite de requisições por minuto, teto de corpo, teto de assinaturas e projeção dia a dia com horizonte limitado de 45 anos.
- **Cache indevido:** resposta de consulta com `no-store`; cache público com ETag só na regra, fontes e mudanças, sem dado de quem chama.
- **Dado de regra adulterado ou velho:** carga valida exigências contra o núcleo, fontes com data obrigatória e gate de frescor que falha ao vencer em 28/02/2027.
- **Segredo vazado:** segredo de webhook nunca devolvido nem registrado, secret scanning com push protection, gitleaks e trufflehog no CI.
- **XSS na demo:** sem innerHTML com dado externo, texto via textContent, CSP restritiva e console silencioso conferido no gate visual.
- **Cadeia de suprimentos:** dependências pinadas com hashes, pip-audit, Dependabot, SBOM CycloneDX, CodeQL, Semgrep e Scorecard.

## Fora de escopo declarado

Valor do benefício, pedágio, tempo especial e qualquer acesso ao CNIS ou ao Meu INSS. A ferramenta não protocola pedido nem guarda documento de ninguém.
