# Resposta a incidente

1. Confirmar o sintoma com caso concreto reproduzível.
2. Se for erro de cálculo publicado, corrigir, testar e publicar na
   mesma passada; registrar no CHANGELOG o caso e a correção.
3. Se for vulnerabilidade, seguir SECURITY.md pelo canal privado.
4. Se for dado vencido, seguir o runbook de frescor.

## Comunicacao de incidente com dado pessoal (ESP-13, 2026-12-23)

Criterio do catalogo inserido em 2026-12-22. Fonte: LGPD, Lei
13.709/2018, artigo 48, e Resolucao CD/ANPD 15/2024.

1. Ao conhecer incidente de seguranca, avaliar na mesma passada se ha
   dado pessoal envolvido e risco ou dano relevante aos titulares.
   Neste produto: nenhum dado pessoal persistido; a consulta traz regime, documento, operacao, data e valor na requisicao.
2. Se o criterio legal se aplicar, comunicar a ANPD e os titulares em
   ate tres dias uteis do conhecimento, com a natureza dos dados, os
   titulares afetados, as medidas adotadas e o canal de contato;
   complemento fundamentado entra depois, sem esperar o fechamento.
3. Registrar todo incidente, comunicado ou nao, com data, avaliacao,
   decisao e prova, e guardar o registro por no minimo cinco anos.
4. Sem dado pessoal envolvido, o registro declara isso com a prova da
   avaliacao, em vez de silenciar o incidente.

## Comando de incidente (ESP-10, 2026-12-25)

Esta API conta os pontos da aposentadoria na virada de 2027, com
vigência e fonte da norma, cache com ETag e webhook de mudança de
regra. O incidente típico é exigência errada publicada: conta feita
com os pontos de 2026 em janeiro porque o sistema não virou o ano.
Também contam API fora do ar, cache servindo regra velha depois da
troca e segredo de webhook vazado. Papéis nomeados na linha do Google
SRE Workbook.

O limiar de declaração é um caso dourado que não fecha. Mulher
nascida em 01/01/1967, com 12410 dias de contribuição em 01/01/2027,
precisa devolver 93,9787 pontos, regra de 2026 fechada e fechamento
da regra de 2027 em 05/01/2027. Se devolver exigência de 93 em 2027,
se o ETag não mudar quando a regra muda ou se assinatura de webhook
falhar em sequência, o incidente está declarado. Relato de
vulnerabilidade entra pelo canal privado do GitHub; erro de conta com
caso concreto e sem dado pessoal pode vir pela issue pública de
modelo próprio.

Comandante do incidente: Manoel Victor Duarte, que decide reverter a
regra, suspender o webhook, trocar segredo ou declarar o fim.
Operações: o mantenedor com apoio da Pôti, congelando a publicação de
regra nova, revertendo o contêiner e os dados da regra para o estado
íntegro anterior, limpando o cache para nenhum cliente seguir com ETag
velho e rodando a suíte com o caso dourado antes de reabrir.
Comunicação: o mantenedor, com resposta inicial em até sete dias no
canal privado e aviso aos integradores dizendo a janela em que a
resposta esteve errada, para que contas feitas nela sejam conferidas
com o tempo do CNIS, sem prometer resultado de pedido por eles.

Reversão só se declara com três leituras concordando: caso dourado de
2027 e regra de 2026 corretos, ETag novo após a troca de regra e
webhook de mudança entregue e assinado para quem assina. Auditoria do
período continua sem dado pessoal, como o produto promete.

Documento vivo do estado: nota única com regime, documento, operação e
data do caso que falhou, resposta errada e certa, horários, HEAD e
versão da regra, decisão do comandante, destino do cache e do webhook e
as três leituras de prova, atualizada até o encerramento.
