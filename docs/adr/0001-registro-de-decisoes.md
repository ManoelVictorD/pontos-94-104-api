# ADR 0001: decisões de nascimento

- Pontos em dias sobre 365,2425 no núcleo, com a mesma conta na demo;
  a data de fechamento sai de projeção dia a dia, nunca de estimativa
  solta.
- Sexo, nascimento e tempo de contribuição informados por quem chama,
  sem nome, CPF ou senha: a API responde a regra, não o caso concreto
  no CNIS.
- Fora do recorte, null com motivo: data que não fecha na projeção
  volta null, nunca uma data inventada.
- Webhook local em memória com defesa contra SSRF e HMAC, combinado
  com polling de mudanças; persistência é de quem integra.
- Cache de 300 segundos com ETag forte nas respostas da regra, porque
  norma muda por publicação, não por segundo.
- Sem banco, sem autenticação e sem estado persistido: a consulta é
  pública e a entrada não precisa persistir.
- Demo em HTML, CSS e JS puros com núcleo espelhado e contrato
  testado, pelo orçamento de celular registrado em docs/DESIGN.md.
