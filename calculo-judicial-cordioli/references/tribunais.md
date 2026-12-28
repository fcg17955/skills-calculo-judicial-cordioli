# Tribunais de justiça: ferramenta, norma, exigência e leituras

Lido nos sítios oficiais. Cada ficha diz quando foi lida, o que foi lido inteiro e o que não foi, e o que pode mudar; o que não foi lido não se cita no memorial como lido. As datas e as listas do que vigiar repetem-se em `vigencia.json`, de onde o programa as tira: quem relê uma ficha atualiza os dois arquivos.

**Lida em 26/12/2026. Vigiar:** a definição da taxa legal (Lei n.º 14.905/2024, Resolução CMN n.º 5.171/2024 e série 29543 do Banco Central); a modulação ou a revisão do Tema 1.368 do STJ, transitado em julgado em 12/11/2025 sem modulação; a revisão do Tema 677 do STJ, sobre o depósito em garantia, transitado em julgado em 05/08/2026 sem modulação.

**O que vale em todos.** O título vence a tabela do tribunal. O Tema 1.368 do STJ (REsp n.º 2.199.164/PR, Corte Especial, julgado em 15/10/2025, publicado em 20/10/2025, transitado em 12/11/2025, sem embargos e sem modulação; acórdão lido inteiro) fixou a Selic como taxa do art. 406 do Código Civil antes da Lei n.º 14.905/2024 e disse que ela engloba juros e correção, sem cumulação com outro índice. O acórdão não trata do trecho em que só correm juros nem do trecho em que só corre correção. Nenhuma corregedoria lida editou ato sobre o tema até 26/12/2026, de modo que quem o aplica é a decisão do juiz. As ferramentas divergem: a planilha de São Paulo segue com 12% ao ano como padrão até agosto de 2024, ao passo que a de Santa Catarina não traz padrão marcado e oferece a coluna "Legais", que as observações 4 e 5 da própria planilha dizem calculada "conforme o Tema 1.368/STJ".

**Taxa que o título fixou, depois de 30/08/2024, em todos.** O título que fixou 1% ao mês antes da Lei n.º 14.905/2024 admite duas contas. A primeira passa à taxa legal em 30/08/2024, com apoio no Tema 176 do STJ (REsp n.º 1.112.746/DF, Primeira Seção, 12/08/2009, relatório e voto lidos inteiros): os juros de mora renovam-se mês a mês e seguem a lei vigente no vencimento, sem ofensa à coisa julgada, salvo se o título for posterior à lei nova e fixar outra taxa. O Manual de Cálculos da Justiça Federal adota essa solução (item 4.1.3, nota 2). A segunda mantém o 1% até o pagamento, por força da coisa julgada (art. 502 do Código de Processo Civil), com apoio no AgInt no REsp n.º 2.042.830/RS (Quarta Turma, 16/12/2024, lido inteiro): a sentença, de 2016, fixara IGP-M e 1% ao mês, o devedor pedia a Selic ao menos desde a Lei n.º 14.905/2024, e a Turma a negou, porque o título era posterior à interpretação do art. 406 que o tribunal firmara em 2008. O programa calcula as duas nos quatro tribunais de justiça (`um_por_cento` ou, em São Paulo, `cc02`; e `um_por_cento_ate_o_corte`), e a nota ao patrono mostra a diferença. O mesmo acórdão da Quarta Turma responde ao devedor que invoque o Tema 1.368 para trocar pela Selic a taxa fixada em título posterior a 2008. **Visto só em ementa:** AREsp n.º 2.385.745/RS (Terceira Turma, 23/03/2026), no mesmo sentido. A pesquisa do STJ, em 26/12/2026, não trouxe acórdão que aplique o Tema 176 à Lei n.º 14.905/2024.

**Deflação, em todos.** O índice negativo entra na conta, mas o valor corrigido de cada parcela não fica abaixo do nominal: "Aplicam-se os índices de deflação na correção monetária de crédito oriundo de título executivo judicial, preservado o seu valor nominal" (Tema 678 do STJ, REsp n.º 1.361.191/RS, Corte Especial, 19/03/2014, relatório, voto e voto vencido lidos inteiros). O programa aplica essa regra em todos os foros, menos no trabalhista, em que avisa quando ela mudaria a conta. Havendo pagamento parcial, a parte que resta segue a mesma conta que teria sem ele, com o mesmo piso, porque o devedor que paga uma parte não pode ficar a dever mais, pelo resto, do que o devedor que nada pagou.

**Pagamento parcial, em todos.** O pagamento imputa-se primeiro nos juros vencidos e depois no capital, salvo estipulação em contrário ou quitação dada por conta do capital (art. 354 do Código Civil), e, entre dívidas líquidas e vencidas, na que venceu primeiro ou, vencidas todas ao mesmo tempo, na mais onerosa (art. 355); os dois artigos foram lidos no texto compilado do Planalto, onde não trazem alteração posterior. O programa trata a condenação como uma só dívida e quita os juros de todas as parcelas antes do principal, ao passo que a forma que toma cada parcela como dívida separada vai à nota como alternativa. Os acórdãos do STJ citados abaixo foram lidos inteiros, no sítio do tribunal, em 26/12/2026.

- **A regra vale no cumprimento de sentença, ainda que o título não a mencione**, e só a lei ou a estipulação das partes a afasta (AREsp n.º 2.993.990/RS, Quarta Turma, julgado em 31/08/2026; REsp n.º 1.518.005/PR, Terceira Turma, julgado em 13/10/2015). O Tema 426 (REsp n.º 1.194.402/RS, Corte Especial, julgado em 21/09/2011) manda aplicá-la também aos contratos do Sistema Financeiro da Habitação que não disponham de outro modo.
- **A regra não é capitalização**, porque os juros que sobram ficam separados do principal (REsp n.º 1.518.005/PR). O título que vedou a capitalização pode, no entanto, ser lido como contrário a ela: o TJSC assim decidiu, e a Terceira Turma manteve o acórdão por óbice processual, sem examinar o mérito (AgInt no REsp n.º 2.196.557/SC, julgado em 22/04/2026).
- **A indicação feita pelo devedor afasta a regra** (art. 352). Em um cumprimento de sentença de São Paulo, os devedores destinaram os depósitos à amortização da dívida inteira atualizada, razão por que o TJSP aceitou a conta que os rateou, e a Quarta Turma a manteve sem rever a prova (AREsp n.º 2.540.905/SP, julgado em 09/03/2026). Por isso se lê a petição que acompanhou cada depósito.
- **Só os juros de mora se quitam primeiro**, ao passo que os remuneratórios contam como capital (REsp n.º 1.810.639/PR, Segunda Turma, julgado em 16/06/2020, e AgInt no REsp n.º 2.170.733/RS, Primeira Turma, julgado em 11/05/2026, os dois sobre a devolução do empréstimo compulsório de energia elétrica).
- **As dívidas da Fazenda Pública ficam fora da regra** (AgInt no REsp n.º 1.602.366/PE, Primeira Turma, julgado em 18/02/2019), salvo no precatório complementar, quando o depósito foi menor do que o valor requisitado ou houve erro material na primeira conta (AgInt no REsp n.º 2.076.476/RJ, Primeira Turma, julgado em 30/06/2025). Por isso o programa recusa pagamento no foro `jf_fazenda`.
- **Nenhum desses acórdãos decide se os juros de todas as parcelas vêm antes do principal da primeira.** A doutrina de Hamid Charaf Bdine Júnior, que o TJSP transcreveu no caso do AREsp n.º 2.540.905/SP, diz que o art. 354 rege o capital e os juros dele, e que só por analogia alcança os juros de uma dívida e o capital de outra. É o argumento do devedor a favor da conta parcela por parcela, e a nota ao patrono o traz.

**Depósito em garantia do juízo ou por penhora, em todos.** A tese revista do Tema 677 do STJ (REsp n.º 1.820.963/SP, Corte Especial, julgado em 19/10/2022, publicado em 16/12/2022, transitado em julgado em 05/08/2026) diz: "Na execução, o depósito efetuado a título de garantia do juízo ou decorrente da penhora de ativos financeiros não isenta o devedor do pagamento dos consectários de sua mora, conforme previstos no título executivo, devendo-se, quando da efetiva entrega do dinheiro ao credor, deduzir do montante final devido o saldo da conta judicial". O acórdão e os quatro acórdãos de embargos de declaração foram lidos inteiros em 26/12/2026.

- **Não houve modulação**, de modo que a tese alcança o depósito anterior a ela. A Corte Especial mudou a tese por sete votos a seis e, entre os sete, negou a modulação por quatro a três, vencidos os Ministros Og Fernandes, Laurita Vaz e Herman Benjamin. Rejeitou depois os embargos que a pediam, em dois acórdãos de 03/04/2024 e em um de 16/04/2025, vencidos neste os Ministros Raul Araújo, Sebastião Reis Júnior, João Otávio de Noronha e Og Fernandes. O quarto acórdão de embargos, de 17/06/2026, trata só do recurso extraordinário interposto contra a revisão da tese. No próprio caso julgado, o depósito era de 2009.
- **Só um depósito faz cessar a mora na data em que é feito**: o voluntário, destinado à satisfação imediata do credor e sem que o levantamento dependa da discussão da dívida (item 14 do voto da Ministra Nancy Andrighi, relatora). A espécie do depósito lê-se na petição que o acompanhou.
- **O depósito em garantia não afasta a multa do art. 523 do Código de Processo Civil**, porque não é pagamento voluntário (itens 5 e 6 do mesmo voto). Com o último dia do prazo informado em `"vencimento"`, o programa põe na base o que se pagou ou se entregou ao credor depois dele, pelo valor pago; sem a data, recusa a conta.

A tese anterior, de 2014, dava o depósito por pagamento, nos limites da quantia depositada, e é o que a planilha de São Paulo ainda faz por padrão. **Não lido:** os acórdãos do STJ que afastam o art. 354 da compensação tributária, vistos só em ementa, matéria que o programa não cobre.

## TJSC: a planilha da Contadoria Judicial Estadual traz as colunas prontas

**Lida em 26/12/2026. Vigiar:** o leiaute e as observações da planilha da Contadoria, que muda todo mês; ato da Corregedoria sobre o Tema 1.368 do STJ.

**Onde.** Página da Contadoria, com a planilha "Atualização monetária", que muda todo mês. O endereço do arquivo muda junto; entra-se pela página:

https://www.tjsc.jus.br/web/processo-eletronico-eproc/contadoria-judicial-estadual

**Norma, lida inteira.** O Provimento n.º 13/1995 mandava corrigir pelo INPC desde 01/07/1995, salvo lei, contrato ou decisão do juiz. O Provimento CGJ n.º 24, de 21/08/2024, tem dois artigos: revoga o de 1995 e entra em vigor em 30/08/2024. Ele não institui o IPCA; o IPCA vem do art. 389, parágrafo único, do Código Civil, e a passagem do INPC ao IPCA em 30/08/2024 é prática da Contadoria (nota de 05/09/2024), porque a Corregedoria não acolheu a sugestão de escrevê-la. A Circular n.º 345/2024 recomenda aos juízes "fixarem de maneira explícita os parâmetros de correção monetária e juros". No memorial, cita-se o Código Civil para o IPCA, e não o provimento. O Código de Normas (lido inteiro, até o Provimento n.º 45/2026) só trata da Contadoria nos arts. 96 a 101: ela não calcula sem ordem judicial e remessa, e discrimina índices, percentuais de juros e forma de aplicação. A página da Contadoria diz que a planilha é "SUGESTÃO", de uso opcional, e que "sempre prevalecerá o entendimento do(a) magistrado(a)".

**Leiaute desde dezembro de 2026.** Aba `FCM`, tabelas `FatoresDiáriosCorreção` e `FatoresDiáriosJuros`. Células da aba `Preenchimento`: H28 corrigido, que nunca fica abaixo do original; J28 juros; L28 soma; L31 multa e L32 honorários do art. 523, cada um 10% de L30.

**Colunas de juros.** São tabelas de pontos: o percentual do período é a diferença entre dois pontos, nunca a razão.

| Coluna | De 11/01/2003 a 29/08/2024 | Leitura no programa |
|---|---|---|
| Legais | Selic integral, sem índice de correção | `selic_integral`; trecho em que os dois encargos correm |
| 0,5% / Selic menos INPC (ou IPCA, IGP-M, IPCA-E) / Taxa legal | Selic do mês menos o índice do mesmo mês | `selic_deduzida`; trecho em que só correm juros |
| 0,5% / 1% / Taxa legal | 1% ao mês | `um_por_cento` |

Antes de 11/01/2003, as três dão 0,5% ao mês; desde 30/08/2024, a taxa legal. Na coluna deduzida, o mês nunca fica negativo, e a inflação negativa não aumenta a Selic.

**Leitura `trecho_a_trecho`.** Aplica a coluna de cada trecho conforme a pergunta do § 3 do SKILL.md. Com "Legais", a correção só começa em 30/08/2024.

**Limite.** O título que fixa índice próprio ao lado dos juros não tem conta aqui: o programa só o admite no trecho em que a correção corre sozinha, pelo campo `indice_isolado`, na leitura `trecho_a_trecho`.

**Índice da dedução.** O campo `indice_deducao` é INPC quando o título remete ao índice do tribunal e IPCA quando o título fixa IPCA. Onde o título cala, a nota ao patrono mostra os dois.

**Não lido:** o tutorial do módulo de cálculos do eproc e o glossário da Contadoria.

## TJSP: Tabela Prática e planilha cível

**Lida em 26/12/2026. Vigiar:** o padrão de juros da planilha, que é de 12% ao ano até 29/08/2024; o índice da Tabela Prática desde setembro de 2024 e o art. 945-A das Normas de Serviço.

**Onde.** Página de cálculos judiciais, com a planilha, o roteiro e as tabelas:

https://www.tjsp.jus.br/PrimeiraInstancia/CalculosJudiciais/Comunicado?codigoComunicado=339

**Norma, lida inteira.** O Provimento CG n.º 54, de 04/11/2024 (DJE de 11/11/2024), inseriu o art. 945-A nas Normas de Serviço da Corregedoria: nas ações cíveis em geral, "que não envolvam cálculos de natureza fazendária", usa-se a Tabela Prática, "ressalvadas as determinações judiciais em contrário". O provimento não nomeia índice; a tabela diz que é o INPC até o fator de agosto de 2024 e o IPCA-15, e não o IPCA, desde o de setembro. O fator de um mês carrega o índice do mês anterior. A tabela só corrige; os juros estão na planilha.

**Leituras, que são as opções da célula I20.**

- `cc02`, o padrão da planilha: 6% ao ano até 10/01/2003, 12% ao ano até 29/08/2024 e Selic menos correção depois.
- `selic_menos_correcao`: Selic menos a Tabela Prática desde janeiro de 2003. É a que aplica o Tema 1.368 onde os juros começam depois da correção.
- `selic_linearizada`: Selic simples desde o início dos juros, sem correção no mesmo período. É a que aplica o Tema 1.368 onde os dois encargos correm juntos desde o começo.
- `um_por_cento_ate_o_corte`: 12% ao ano também depois de 29/08/2024.
- Outra taxa ou outro índice fixado no título: o programa não faz a conta; preenche-se a própria planilha, que tem a opção "Fixados" para os juros.

**Defeito medido na planilha.** Na Selic linearizada, quando os juros começam antes da correção (dano moral com juros desde o evento), a célula L40 soma a Selic cheia de todo o período e, de novo, a Selic menos correção do trecho anterior, de modo que o trecho entra duas vezes. O programa não repete a soma e avisa.

**Dias que a planilha deixa sem juros.** A célula R40 só conta o resto do mês em que os juros começam quando eles começam de 30/08/2024 em diante. Por isso ficam sem juros, no padrão `cc02`, os dias 30 e 31 de agosto de 2024, e, na leitura `selic_menos_correcao`, o resto do mês em que os juros começam, de modo que começar em 01/08 ou em 01/09/2024 dá o mesmo número (fórmula lida na planilha de dezembro de 2026, em 28/12/2026). O programa repete o número do tribunal e diz, na nota ao patrono, quanto daria a conta com esses dias, que o credor pode pedir.

**Prova do programa.** Dezoito contas comparadas com a planilha recalculada, três leituras em seis combinações de datas: dezessete iguais na quarta casa e a décima oitava é o defeito acima.

**Roteiro, lido inteiro.** O padrão da planilha é 6% ao ano até 10/01/2003, 12% ao ano depois e, desde a lei nova, a "diferença entre Selic e índice de correção monetária aplicável"; o roteiro não cita o Tema 1.368. Depósito judicial abate na data; saldo negativo não se atualiza, porque o depósito rende por outro critério; há campos para o art. 523 e para honorários, cujos juros correm do trânsito em julgado.

**Não lido:** as Normas de Serviço fora do art. 945-A e os roteiros das planilhas antigas.

## TJPR: a exigência de forma está escrita; o índice vem da jurisprudência

**Lida em 26/12/2026. Vigiar:** norma da Corregedoria que fixe o índice, inexistente em 26/12/2026; a divergência entre as câmaras sobre a média do INPC e do IGP-DI ao lado da Selic; conta de contadoria posterior a 30/08/2024, que mostre como ela conta o mês em que o índice muda.

**Norma.** Código de Normas do Foro Judicial, Provimento n.º 316/2022, arts. 128 a 132, lidos no texto atualizado:

https://www.tjpr.jus.br/documents/d/sedoc/codigo-de-normas-do-foro-judicial-cnfj-texto-atualizado

O contador só faz cálculos simples (art. 129). O demonstrativo discrimina índices, percentuais de juros e forma de aplicação, com notas explicativas, e traz número do processo, nomes das partes, responsável pelo cálculo e data da atualização (art. 130 e parágrafo único). O memorial gerado traz todos esses campos.

**Índice.** O código (lido inteiro, até o Provimento n.º 366, de 04/12/2026) não fixa índice nem juros para condenação entre particulares, e não se achou ato da Corregedoria sobre a Lei n.º 14.905/2024. A regra vem das câmaras, que divergem (acórdãos lidos no portal do tribunal): a 19ª Câmara Cível (Apelação n.º 0013459-85.2019.8.16.0033, dezembro de 2026) aplica a média do INPC e do IGP-DI do desembolso à citação, só a Selic da citação a 29/08/2024 e, depois, IPCA com taxa legal; a 10ª (Apelação n.º 0007004-42.2023.8.16.0170, fevereiro de 2026) aplica só a Selic desde o evento danoso; a 9ª, em ementa citada, mantém a média em separado ao lado da Selic. O Decreto n.º 1.544/1995, da média, é federal. Antes de citar câmara no memorial, lê-se o acórdão dela.

**Índice do título.** Quando o título fixa INPC, IPCA ou IGP-M, escreve-se o índice em `indice_ate_2024`, e ele toma o lugar da média até 29/08/2024.

**Leituras.** `um_por_cento`: 1% ao mês até 29/08/2024. `um_por_cento_ate_o_corte`: a mesma taxa em todo o período. `tema1368`: Selic integral desde o início dos juros, sem índice no mesmo período. Antes de 11/01/2003, a taxa legal era de 0,5% ao mês, e a correção corre ao lado dela em todas, menos na que mantém a taxa do título. `um_por_cento` é o que as sentenças anteriores ao tema fixavam, `tema1368` é o modelo da 19ª Câmara, e a Selic desde o evento danoso, da 10ª, é a leitura `tema1368_selic_cheia`. Onde só correm juros (dano moral com juros desde o evento), a leitura `tema1368` deduz da Selic o índice do tribunal no mesmo mês, com piso zero, para não corrigir o valor antes do termo inicial da correção: é o modo do TJSC, aplicado por falta de regra local conhecida, e o programa avisa. A leitura `tema1368_selic_cheia`, que só aparece quando há trecho assim, aplica a Selic inteira, como diz a letra do tema, e a nota mostra a diferença.

**Contagem: meses cheios por padrão, como a contadoria, e por dia como alternativa.** Na Apelação Cível n.º 1.173.947-4 (9ª Câmara Cível, 27/03/2014; lido o trecho da conta), o contador judicial levou R$ 5.670,00 de 29/12/2006 a 20/12/2012 e achou R$ 8.099,47. O programa, com `"contagem": "meses_cheios"`, que é o padrão, aplica a média do INPC e do IGP-DI do mês do termo inicial ao mês anterior ao do termo final e dá o mesmo valor, centavo por centavo; com `"contagem": "por_dia"`, rateia o primeiro e o último mês e dá R$ 8.103,86, ou 0,05% a mais. No Agravo de Instrumento n.º 0052836-31.2020.8.16.0000 (8ª Câmara Cível, 08/02/2021; lido o trecho da conta), o INPC de 01/10/2016 a 01/10/2019, também em meses cheios, repete a conta da contadoria com dois centavos de diferença em R$ 120.328,84. O código de normas não escreve a regra, de modo que a nota ao patrono mostra as duas contagens; os juros contam-se por dia nas duas. Os dois acórdãos são anteriores à Lei n.º 14.905/2024: não se viu conta de contadoria que mostre o mês de agosto de 2024, em que o índice muda no dia 30, e o programa, em meses cheios, aplica a média até julho e o IPCA a agosto inteiro. Nas leituras do Tema 1.368, a contagem em meses cheios tem dois efeitos, que o programa avisa: os dias do mês em que os juros começam, anteriores ao começo deles, ficam sem índice, e o IPCA de agosto de 2024, de -0,02%, corre inteiro ao lado de 29 dias da Selic do mesmo mês. A contagem por dia não tem nenhum dos dois.

**Ferramenta.** Não há calculadora pública para dívida entre particulares. A calculadora Agnesi pede senha do tribunal, e o manual dela (2019, lido inteiro) cobre só condenação da Fazenda Pública, com uso facultativo. Outras regras do código: intimação para pagamento expressa o valor (art. 235); o alvará sai com a remuneração do depósito (art. 386).

## TJRS: IPCA por dia, com ferramenta própria

**Lida em 26/12/2026. Vigiar:** o art. 512 da Consolidação Normativa Judicial, que ainda manda usar o IGP-M, ao lado do IPCA do art. 507; a volta da Ferramenta de Cálculo, em manutenção em 26/12/2026.

**Norma.** Consolidação Normativa Judicial, texto integral até o Provimento n.º 54/2026-CGJ (lidos inteiros os arts. 505 a 523 e o art. 234; o resto, por busca). Art. 507, na redação do Provimento n.º 014/2022-CGJ: "O Contador deverá utilizar o IPCA [...] quando não houver definição judicial no processo quanto ao índice de correção monetária". Art. 508: correção por dia no mês inicial. O art. 512, que manda usar o IGP-M desde 01/07/1994, continua no texto sem revogação. A consolidação não fala de juros, de Selic, de taxa legal nem da Lei n.º 14.905/2024. Em parcela anterior a 2022, o índice sai do título; o campo `indice_ate_2024` aceita IPCA, IGP-M ou INPC.

**Ferramenta.** A Ferramenta de Cálculo do tribunal, aberta ao público, estava em manutenção em 26/12/2026; a página diz que ela oferece IGP-M, IGP-DI, IPCA, IPC, TR e outros, com correção e juros separados. Quando voltar, refaz-se nela uma parcela e registra-se aqui a diferença.

https://www.tjrs.jus.br/novo/sistema/ferramenta-de-calculo/

**Leituras.** `um_por_cento`, `um_por_cento_ate_o_corte`, `tema1368` e `tema1368_selic_cheia`, com o mesmo sentido do TJPR.

**Conferência.** A ferramenta continuava em manutenção em 26/12/2026, mas decisões da Desembargadora Maria Isabel de Azevedo Souza transcrevem contas feitas nela, que corrigem R$ 328,27 pelo IPCA-E, de janeiro de 2001 à data do ajuizamento. O programa repete três delas no centavo, com a variação de cada mês na proporção dos dias e sem contar o último: R$ 996,45 em 23/11/2018 (processo n.º 0117283-39.2020.8.21.7000), R$ 996,64 em 26/11/2018 (n.º 5036225-89.2021.8.21.7000) e R$ 861,38 em 23/11/2015 (n.º 0020567-13.2021.8.21.7000). Outras duas, de R$ 791,15 em 21/02/2014 (n.º 0001014-77.2021.8.21.7000) e de R$ 765,15 em 06/06/2013 (n.º 0001214-84.2021.8.21.7000), não coincidem com o IPCA-E, o IPCA, o INPC, o IGP-M nem o IGP-DI, e as decisões não mostram o demonstrativo. As cinco são anteriores à Lei n.º 14.905/2024.

**O último dia.** A ferramenta não conta o dia final, ao passo que o programa o conta, de modo que a conta do programa até 30/11 corresponde, na ferramenta, à data de 01/12.

## Tribunal que a skill não cobre

1. Achar, no sítio do tribunal, a página de cálculos judiciais, o ato da corregedoria que fixa o índice e o capítulo da contadoria no código de normas.
2. Ler os três inteiros, no texto oficial, antes de escrever uma linha de ficha ou de programa (resumo de busca e página de terceiro não contam como leitura), e responder: qual índice antes e depois de 30/08/2024; quais juros; mês cheio ou por dia; o que o demonstrativo precisa conter; se a ferramenta é obrigatória; se a tabela exclui a Fazenda.
3. Fazer a conta na ferramenta do tribunal, guardar a planilha preenchida e refazer uma parcela com as séries do Banco Central.
4. Escrever a ficha neste arquivo, com a data da leitura e o que vigiar, repeti-los em `vigencia.json` e acrescentar o foro ao programa e aos testes, com a prova que o comparou à ferramenta.
5. Sem os passos 1 a 3, a resposta ao patrono é que a conta não está pronta e por quê.
