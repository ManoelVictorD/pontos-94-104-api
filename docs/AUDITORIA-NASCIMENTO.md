# Auditoria de nascimento, 01/01/2027

Verificação local antes da publicação, com números medidos:

- 85 testes passando (unidade, integração HTTP, webhook e cache,
  contrato demo igual API igual CLI, snapshot, adversariais, dados,
  configuração e contrato de dados).
- Cobertura com branch de 95 por cento, travada em fail_under 95.
- Mutação dirigida 4 de 4 mortos, break 100.
- Fuzz do parser e da URL de webhook: 6000 entradas, nenhuma
  exceção fora do contrato.
- Lint e formatação ruff limpos; tipos com mypy limpos; design-lint
  com baseline da identidade nova registrada.
- Performance: demo inteira abaixo do teto de 60.000 bytes gzip no
  orçamento executável; núcleo p95 medido no script de performance.
- Frescor dos dados válido até 28/02/2027, com script que falha ao
  vencer.
- Detector de semelhança contra o repo modelo do mesmo tipo: 0,64,
  abaixo de 0,70; varredura de sinais de padrão de IA sem reprovação
  no README e na demo.
- Canário de integridade novo plantado no README e no
  THREAT-MODEL, idêntico nos dois, URL nunca acessada.
- Grep de resíduo do modelo e de travessão nos materiais: limpo.
- Capturas desktop, tablet e mobile olhadas, sem sobreposição, corte
  ou rolagem horizontal nas 8 larguras da matriz; axe sem violações
  critical ou serious nas três capturas.

Ressalvas honestas: a conta usa o tempo de contribuição informado por
quem chama e não acessa o CNIS; pedágio, tempo especial, professor e
valor do benefício ficam fora do recorte declarado; webhook local em
memória, sem persistência, combinado com polling de mudanças.
