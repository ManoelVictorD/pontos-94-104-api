# Dicionário de dados

| Campo | Tipo | Significado |
| --- | --- | --- |
| `sexo` | texto | `feminino` ou `masculino`, para a exigência da regra |
| `data_nascimento` | data ISO | Nascimento de quem consulta, sem nome nem documento |
| `tempo_contribuicao_dias` | inteiro | Tempo de contribuição em dias na data de referência |
| `data_referencia` | data ISO | Data em que a conta é feita; padrão 2027-01-01 |
| `projeta_contribuicao` | booleano | Se a projeção supõe contribuição contínua |
| `pontos_atuais` | número | Idade mais contribuição, em anos com 4 casas |
| `pontos_exigidos_ano_referencia` | inteiro | Exigência do art. 15 no ano da referência |
| `regra_2026.fechada_ate_2026_12_31` | booleano | Se a exigência de 2026 fechou até o último dia |
| `regra_2027.data_fechamento` | data ISO ou null | Data em que a exigência de 2027 fecha; null se não fecha na projeção |
| `idade_progressiva.data_fechamento` | data ISO ou null | Data em que a via do art. 16 fecha |
| `fechamento_mais_cedo` | objeto | Via e data do fechamento mais cedo entre as duas |
| `fundamento` | texto | Norma que sustenta a resposta |
| `versao_dados` | texto | Versão dos dados no formato AAAA.MM.DD |
| `frescor.valido_ate` | data ISO | Data até a qual a conferência dos dados vale |

## Passada de dados (ESP-06)

Grão declarado: uma linha por exigência de sexo e ano, com vigência de início e fim. Camada semântica: pontos, exigência e recorte têm definição única neste dicionário; API, CLI e demo leem a mesma definição, sem recalculo local divergente, com contrato testado entre as três. Regra nova não apaga a anterior: cada versão carrega vigência e a consulta por data liga o fato à versão da data do fato.

Contrato de dados: campo novo ou renomeado atualiza este dicionário e o teste de contrato na mesma passada; divergência entre dado e definição reprova no CI.
