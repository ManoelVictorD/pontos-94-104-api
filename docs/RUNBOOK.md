# Runbook de operação: pontos-94-104-api

O risco operacional aqui é exigência velha com aparência de nova: conta
feita com os 93 ou 103 pontos de 2026 depois da virada de 2027.

## Subida e conferência de entrada
Suba com `docker compose up` ou pela CLI em
`src/pontos_94_104_api/cli.py` para conferir uma conta isolada antes de
publicar. A demo estática sobe pelo workflow de Pages. Checklist de
subida: `pytest` verde, contrato demo igual API verde, `GET /health`
respondendo e um caso de 2027 calculado à mão conferindo com o
fundamento devolvido. O aviso de conferir o tempo no CNIS faz parte da
resposta e não pode sumir em refatoração.

## Saúde e validade do dado
O frescor em `data/frescor.json` reprova no CI quando a conferência
vence; exigência nova sem atualização do dado é o incidente clássico
deste produto. Uptime horário vigia demo e security.txt. Observe
contagens de erro por rota: pico de 422 indica vocabulário novo do
cliente ou dado incompleto, e a auditoria só com contagens existe para
esse diagnóstico sem guardar dado de quem consulta.

## Diagnóstico de valor divergente
Reproduza o caso na CLI, confira a base em
`src/pontos_94_104_api/core/pontos.py` e a vigência declarada. Se o
Meu INSS mostrar outra conta, a fonte oficial manda: registre a
divergência, corrija dado e fundamento juntos e rode a tabela de
decisão. Webhook de mudança falhando segue o retry limitado testado em
`tests/test_falha_rede.py`; não reenvie em laço manual.

## Rollback
Valor errado no ar: reverta o commit do dado na main, republique a
demo e avise pelo webhook de mudança. Rollback não apaga conta já
feita por quem consumiu; por isso a resposta carrega vigência e
fundamento, para o consumidor saber qual versão usou. Drill de
rollback do CI mede a reversão antes de ela ser necessária.

## Escalação e responsáveis
Segurança pelo relato privado; divergência de norma escala para a
fonte oficial citada, nunca para chute. Mantenedor único registra na
issue o que foi conferido, o commit da correção e o caso afetado, e só
fecha com a demo e a API concordando de novo.
