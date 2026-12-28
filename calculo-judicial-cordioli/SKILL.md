---
name: "calculo-judicial-cordioli"
description: "Atualização de dívida judicial e memorial de cálculo em Word e PDF, pela ferramenta e pela norma do órgão: TJSC, TJSP, TJPR, TJRS, Justiça Federal (devedor privado e Fazenda Pública) e Justiça do Trabalho (crédito líquido, com a exigência de cada TRT). Acionar em: atualizar valores, atualização monetária, juros, Selic, taxa legal, Tema 1.368, Lei 14.905/2024, memorial de cálculo, cumprimento de sentença, liquidação, repetição de indébito, dano moral, honorários, art. 523."
---

# Atualização de valores judiciais e memorial de cálculo

## Lide desta skill: o que decide se o cálculo e o memorial prestam

Estas sete ordens resumem o que decide a qualidade da atualização e do memorial de cálculo e são desenvolvidas pelo resto do arquivo: quando só este bloco estiver à vista, ele basta para não errar o essencial, ao passo que, no pormenor, vale o texto da seção indicada em cada uma.

1. **Saber em que órgão a conta será apresentada antes de fazê-la**, porque a ferramenta, o índice e a exigência de forma mudam de tribunal para tribunal (§ 2; `references/tribunais.md`).
2. **Ler a fundamentação inteira do título, e não só o dispositivo, antes de escolher qualquer índice**, porque o critério de correção e de juros costuma morar na fundamentação, à qual o dispositivo apenas remete, e o que o título diz vence a tabela do tribunal (§ 3).
3. **Classificar cada verba, trecho a trecho, entre correção isolada, juros isolados e os dois correndo juntos**, porque a hipótese decide a coluna e o índice, de modo que a classificação errada muda o resultado em dezenas de por cento (§ 3).
4. **Calcular pelo programa, sobre a ferramenta oficial baixada no mês, e conferir por fonte independente**, porque o tribunal muda a planilha sem aviso e a conta feita de memória não se confere (§§ 4 e 5).
5. **Mostrar ao patrono, na nota que não vai aos autos, o que cada leitura do título e cada outra forma de fazer a conta dariam, com o fundamento, a diferença em reais e o risco de impugnação**, porque a escolha é dele, e entregar a conta rival dentro do memorial ajuda o devedor (§ 6).
6. **Gerar o memorial completo pelo programa e olhar cada página**, porque a forma, as notações e as referências são requisito do documento, e não acabamento (§ 7; `references/memorial.md`).
7. **Dizer o que a skill não cobre em vez de improvisar, e ler inteira a norma do órgão antes de escrever ficha, programa ou conta nova**, porque a regra tirada de trecho, de busca ou de página de terceiro costuma sair errada (§ 8).

**O que esta skill não cobre.** Fazenda Pública na Justiça Estadual e na Justiça do Trabalho; pagamento parcial feito pela Fazenda Pública, em qualquer foro; crédito previdenciário e tributário; juros contratuais de banco; alimentos; e os tribunais de justiça sem ficha: a skill atende, por ora, só os de Santa Catarina, São Paulo, Paraná e Rio Grande do Sul. Nesses casos, a resposta diz que a conta não está pronta e por quê (§ 8). Em todos os casos, a conta feita aqui não substitui a do juízo nem o trabalho de contador registrado.

Dado de caso concreto fica na pasta do caso, nunca aqui.

## 1. Ordem de trabalho, do pedido à entrega

1. **Reunir o material.** Título (sentença, acórdão, acordo) inteiro, com os recursos que o mudaram e a data do trânsito; documentos que provam valor e data de cada parcela; citação; pagamentos e depósitos; custas adiantadas; nome completo e CPF ou CNPJ das partes. O que faltar vai à nota ao patrono, e não se inventa.
2. **Identificar o órgão** e abrir a ficha dele em `references/tribunais.md`, `references/justica-federal.md` ou `references/justica-do-trabalho.md` (§ 2).
3. **Transcrever o critério do título** e classificar as verbas (§ 3).
4. **Baixar a ferramenta do mês** e fixar o corte (§ 4).
5. **Escrever `caso.json` e rodar `scripts/calcular.py`** (§ 5).
6. **Conferir** o resultado e as leituras alternativas (§ 6).
7. **Gerar o memorial e a nota ao patrono** com `scripts/gerar_memorial.py`, rodar `scripts/conferir_memorial.py` e olhar as páginas (§ 7).
8. **Fazer as leituras de revisão**, a começar pela de quem nada sabe, e responder às perguntas do fecho.

## 2. O órgão decide a ferramenta e a forma

| Órgão | Ferramenta | Índice sem critério no título | Exigência de forma |
|---|---|---|---|
| TJSC | planilha da Contadoria Judicial Estadual, de uso opcional | INPC até 29/08/2024; IPCA depois | art. 524 do CPC; código de normas, arts. 96 a 101 |
| TJSP | planilha cível e Tabela Prática | INPC até o fator de agosto de 2024; IPCA-15 desde o de setembro | art. 524 do CPC; roteiro da planilha |
| TJPR | sem ferramenta aberta ao público para dívida entre particulares; conta por séries oficiais, com a correção em meses cheios, como faz a contadoria | sem norma: as câmaras usam a média do INPC e do IGP-DI até a mora ou até 29/08/2024, e o IPCA depois | art. 130 do Código de Normas do Foro Judicial |
| TJRS | ferramenta de cálculo do tribunal, quando no ar; conta por séries oficiais | IPCA (art. 507), contado por dia (art. 508); o art. 512, do IGP-M, segue no texto | Consolidação Normativa Judicial, arts. 507 a 512 |
| Justiça Federal | Manual de Cálculos do Conselho da Justiça Federal | IPCA-E; regras próprias para a Fazenda Pública | Manual, capítulo 4 |
| Justiça do Trabalho | PJe-Calc para liquidar verbas; o programa atualiza crédito já líquido | IPCA-E e juros pela TR até o ajuizamento; Selic até 29/08/2024; IPCA e taxa legal depois (STF e SBDI-1 do TST) | PDF pela regra nacional; cinco TRTs exigem o PJe-Calc da parte |

A ficha de cada órgão traz a norma, o endereço, as leituras possíveis e o que não foi lido na fonte. Nenhuma corregedoria estadual lida editou ato sobre o Tema 1.368 do STJ, embora a planilha de Santa Catarina já ofereça uma coluna calculada por ele: quem o aplica é a decisão do juiz, e é dela que sai a leitura. Norma de corregedoria muda, de modo que cada ficha traz a data da leitura e a lista do que vigiar, que se confere em toda conta; passados seis meses da leitura, o programa avisa, e a norma se relê inteira antes de a conta ser usada.

## 3. O critério do título

**Regra de precedência.** Vale o que o título fixou, ainda que a tabela do tribunal diga outra coisa; a tabela só completa o que ele calou. O índice e os juros fixados em decisão transitada não se trocam sem fundamento dito ao patrono.

**A pergunta que classifica.** Para cada verba, desenha-se a linha do tempo e pergunta-se, em cada trecho, se correção e juros correm ao mesmo tempo:

| Trecho até 29/08/2024 | Encargo, pelo Tema 1.368 do STJ | Desde 30/08/2024 (Lei n.º 14.905/2024) |
|---|---|---|
| só corre correção | índice do título ou do tribunal | IPCA |
| só correm juros | Selic deduzida da inflação | taxa legal |
| correm os dois | Selic integral, sem índice de correção | IPCA e taxa legal |

O acórdão do Tema 1.368 diz que a Selic engloba juros e correção e não se soma a outro índice; não trata do trecho em que só correm juros nem do trecho em que só corre correção, de modo que a primeira e a segunda linhas da tabela são leitura, e não letra do precedente, e se dizem assim ao patrono. O tema cuida da dívida civil em que o título não fixou outra taxa. Se o título fixou 1% ao mês, a leitura é `um_por_cento`, que passa à taxa legal em 30/08/2024 por força da Lei n.º 14.905/2024, ou `um_por_cento_ate_o_corte`, que mantém a taxa do título até o fim: a nota mostra as duas, com os acórdãos que apóiam cada uma, e o patrono escolhe (`references/tribunais.md`). Nas duas, a troca pela Selic no tempo anterior só se faz com fundamento expresso, porque a Quarta Turma do STJ a negou quando a sentença, de 2016, fixara IGP-M e 1% ao mês.

**Termos iniciais, quando o título cala.** Correção do dano material desde o prejuízo (Súmula n.º 43 do STJ) e do dano moral desde o arbitramento (Súmula n.º 362); juros desde o evento na responsabilidade extracontratual (Súmula n.º 54) e desde a citação na contratual (art. 405 do Código Civil). O programa não presume termo inicial: exige que se escreva cada um, e recusa a combinação que não sabe calcular, em vez de a trocar por outra. Na prestação mensal, a correção e os juros correm do vencimento de cada parcela, ainda que o título os conte da citação, porque não há mora antes dele. Na verba de várias parcelas com data fixa anterior ao vencimento de alguma, escreve-se em `"encargos_antes_do_vencimento"` se o encargo a alcança antes de vencer.

**Taxa legal.** Desde 30/08/2024, é a série 29543 do Banco Central. A Resolução CMN n.º 5.171/2024 divide a Selic pela variação do IPCA-15, as duas do mês anterior ao de referência, com resultado negativo igual a zero e soma simples dos meses. A mesma resolução não rege o tempo anterior: ali, quando só correm juros, cada tribunal tem o seu modo de deduzir a inflação, e vale o da ferramenta dele. A soma do IPCA com a taxa legal aproxima-se da Selic, mas não a reproduz, porque o índice deduzido e o mês são outros; é vedado escrever que a "devolve inteira".

## 4. Ferramenta, séries e corte

- **Baixar de novo a cada mês**, da página oficial indicada na ficha, e guardar com o mês no nome.
- **Ler as observações e as fórmulas da versão baixada.** O programa procura as tabelas e as colunas pelo nome e recusa a planilha que não as tiver. Recusa quer dizer leiaute novo: relê-se a planilha e corrige-se o programa, nunca se força a coluna.
- **Séries do Banco Central** (o programa baixa as que faltarem): 4390, Selic do mês; 433, IPCA; 7478, IPCA-15; 188, INPC; 190, IGP-DI; 189, IGP-M; 7811, TR; 29543, taxa legal; 432, meta Selic. Endereço:

`https://api.bcb.gov.br/dados/serie/bcdata.sgs.4390/dados?formato=json`

- **Corte**: último dia do último mês com índice publicado. A conta refaz-se na data do pagamento ou do protocolo.

## 5. O programa de cálculo

```
python -m pip install -r requirements.txt
python testes/rodar_testes.py
python scripts/calcular.py caso.json --saida <pasta do caso>
```

Os dois primeiros comandos rodam uma vez em cada computador; o de testes, também depois de cada alteração do programa. Ele refaz dez contas fictícias (sete, uma por foro, e três de pagamento, conferíveis à mão) e acusa diferença de um centavo (`testes/LEIA.md`).

O cabeçalho do programa descreve cada campo de `caso.json`, e a pasta `exemplo` traz dois casos fictícios completos: `caso_trabalhista.json`, que roda como está, e `caso.json`, que pede na mesma pasta a planilha do mês do TJSC, com o nome `planilha_do_tribunal.xlsx`. O programa calcula todas as leituras que traz para o foro, põe em destaque a adotada, arredonda cada parcela em duas casas e soma as parcelas exibidas, de modo que tabela e total fecham. Código 2 é recusa, cuja causa se corrige; código 3 é resultado com aviso que muda o uso da conta, sobre o qual o memorial não se gera enquanto a causa não for resolvida ou `"avisos_conferidos"` não disser o que se conferiu; o aviso que sai com código 0 vai para a nota ao patrono. Onde a internet não alcança o Banco Central, a mensagem de recusa diz que arquivo baixar e onde pô-lo.

- **Pagamentos** imputam-se como manda o Código Civil: cada pagamento quita primeiro os juros vencidos de todas as parcelas, da mais antiga para a mais nova, e só depois o principal, na mesma ordem (art. 354, para os juros antes do capital, e art. 355, para a parcela que venceu primeiro). Da data do pagamento em diante, a parcela que recebeu abatimento segue pelo principal que restou, com o mesmo índice e a mesma taxa, ao passo que os juros que o pagamento não alcançou acompanham a correção e não rendem novos juros, e a parcela que o pagamento não alcança segue como estava. Entre parcelas vencidas no mesmo dia, o principal abate primeiro na mais onerosa, que é a que mais cresceria até o corte (art. 355). O programa calcula também a outra forma (`"imputacao": "parcela_a_parcela"`, que quita juros e principal de uma parcela antes de passar à seguinte), e a nota mostra o saldo das duas. O que o título, o acordo, a quitação ou a petição que acompanhou o depósito disserem sobre a imputação vence as duas, porque o art. 354 ressalva a estipulação em contrário e a quitação dada por conta do capital, e o art. 352 deixa ao devedor indicar a dívida que paga. O STJ aplica a regra ao cumprimento de sentença, mas nenhum acórdão lido decide se os juros de todas as parcelas vêm antes do principal da primeira, de modo que a escolha se mostra ao patrono (`references/tribunais.md`). O pagamento anterior a toda a dívida, como o adiantamento de dano moral que o acórdão majorou depois, é recusado, porque o modo de o descontar sai do título ou do acordo: escreve-se a parcela já líquida dele e explica-se na síntese.
- **Depósito em garantia do juízo ou por penhora** (`"garantia": true`) não abate a dívida na data do depósito: os encargos da mora correm até a entrega do dinheiro ao credor, quando se deduz do devido o saldo da conta judicial (Tema 677 do STJ, tese revista em 2022). Informam-se a data da entrega (`"entrega"`) e o saldo levantado (`"valor_entregue"`): sem a entrega, o programa não abate e avisa, ao passo que a entrega sem o saldo é recusada, porque a dívida ficaria sem número certo. O depósito feito para pagar, com liberação imediata ao credor, entra como pagamento comum. Em todo pagamento escreve-se `"garantia"`, com `true` ou `false`, conforme a petição ou o recibo, porque o nome dado ao lançamento não diz a natureza dele. A nota mostra o saldo que resultaria do abatimento na data do depósito, que é a tese anterior do tema e o padrão de algumas ferramentas de tribunal. A Corte Especial negou a modulação, de modo que a tese alcança também o depósito antigo. Esse depósito não afasta a multa do art. 523, porque não é pagamento voluntário.
- **Honorários de sucumbência** incidem sobre a condenação atualizada antes dos pagamentos; se o título fixou outra base, calcula-se à parte e explica-se. O pagamento maior do que a condenação abate, com o que sobra, as custas e depois os honorários, pelo valor deles na data em que foi feito, e a nota manda conferir se ele os incluía.
- **Art. 523, § 1º, do CPC**: multa de 10% e honorários de 10%, cada um sobre o débito, sem que a multa entre na base dos honorários; só depois de vencido o prazo de quinze dias, e nunca na conta que instrui o primeiro requerimento. Informa-se sempre o último dia do prazo (`"vencimento"`), sem o qual o programa recusa a conta, porque só o que se pagou dentro dele sai da base (art. 523, § 2º), ao passo que o pago depois, inclusive o depósito em garantia entregue ao credor, fica nela pelo valor pago, sem correção desde o pagamento, ponto que a nota diz ao patrono. A parcela que venceu depois do prazo e a custa paga depois dele ficam fora da base, porque a intimação não as alcançava, e a nota diz quanto somam. Se a intimação para pagar não alcançou uma verba, como no cumprimento só da parte incontroversa, escreve-se nela `"intimada_523": false`, e a verba fica fora da base. O depósito em garantia entregue ao credor dentro do prazo entra como pagamento no prazo, e a nota diz quanto o total sobe se o juízo não o tiver por pagamento voluntário. Contra a Fazenda Pública o artigo não se aplica: a multa está excluída (art. 534, § 2º), e os honorários da execução seguem o art. 85, §§ 3º e 7º, e calculam-se à parte.
- **Custas** corrigem-se desde cada desembolso, sem juros, salvo se o título disser outra coisa. Contra a Fazenda Pública federal, o índice delas é a Selic de dezembro de 2021 a agosto de 2025, como manda o manual.

## 6. Conferência e leituras alternativas

No TJSC, o programa refaz a conta só com as séries do Banco Central, na mesma convenção: a diferença esperada é de centésimos de por cento, e a de meio por cento ou mais é coluna, data ou leitura errada, nunca "oscilação do índice". Nos demais foros, confere-se uma parcela na ferramenta oficial ou refaz-se uma parcela em planilha, com as mesmas séries, mês a mês.

**Alternativas ao patrono, sempre.** Onde a lei, o título ou a jurisprudência admitem mais de uma conta, o programa calcula todas, adota a que a lei manda e entrega as demais ao advogado, na nota que não vai aos autos, cada uma com o fundamento, a diferença em reais e o risco de impugnação. Hoje a nota traz as leituras do título, as duas formas de imputar o pagamento, a data em que o depósito em garantia abate, no TJPR, as duas contagens da correção e, no TJSC, a dedução pelo INPC e pelo IPCA, com o efeito de cada uma no total do crédito. O memorial traz só a conta adotada e a razão dela, porque é documento da parte. O programa não resolve controvérsia: quando duas contas têm apoio, a nota diz o fundamento de cada uma e o patrono escolhe, ao passo que a alternativa que o programa ainda não calcula se diz na nota, em palavras, e não se cala. O defeito achado na ferramenta oficial segue o mesmo caminho: a conta repete o número do tribunal, e a nota diz o defeito e quanto daria sem ele, como nos dias que a planilha de São Paulo deixa sem juros.

**Fontes oficiais que divergem.** Quando duas fontes oficiais dão números diferentes para o mesmo índice ou para a mesma taxa, como o Banco Central e a tabela de um tribunal, a nota ao patrono diz os dois números, a fonte e a data de cada um, a diferença em reais e qual deles a conta usou. A divergência não se resolve em silêncio nem se esconde no arredondamento.

Antes de redigir, procura-se o erro como o devedor procuraria: critério transcrito com o que o título diz; termo inicial de cada verba; parcela repetida, prescrita ou fora da condenação; pagamento esquecido, imputado fora do que o título ou a quitação dizem, ou depósito em garantia abatido antes da entrega ao credor; dobra aplicada uma só vez; honorários sobre a base certa; percentual do texto igual ao da tabela. Revisão por outro modelo de inteligência artificial, fora desta conta, só com nomes, CPF e número do processo retirados.

## 7. O memorial

```
python scripts/gerar_memorial.py caso.json --saida <pasta do caso>
python scripts/conferir_memorial.py <pasta do caso>/memorial_de_calculo.docx <pasta do caso>/resultado.json
```

O conferidor só termina com o código 0 quando acha `caso.json` ao lado do resultado e compara o documento inteiro; sem ele, termina com o código 3, de conferência parcial.

O programa grava dois documentos, cada um em Word e em PDF: o memorial de cálculo, que vai aos autos, e a nota ao patrono, que não vai. O PDF sai pelo Word ou, onde ele faltar, pelo LibreOffice; se nenhum dos dois converter, o programa avisa, e a entrega só se faz com o PDF. Os campos narrativos de `caso.json`, a estrutura, as notações contábeis e jurídicas e o desenho estão em `references/memorial.md`, que se lê antes de escrever os campos.

O gerador recusa o `resultado.json` que não tenha saído do mesmo `caso.json`, inclusive com o mesmo número de processo: mudou um dado, roda-se `calcular.py` de novo. Recusa também o resultado alterado à mão. O conferidor gera de novo o memorial, em pasta temporária, a partir do `caso.json` que estiver ao lado do resultado, e compara os dois texto a texto e célula a célula, de modo que acusa data, fator, percentual ou valor trocado, assim como alteração controlada, texto oculto e caixa de texto; o que o patrono narra nos itens 2 e 4 confere-se por leitura, com o título.

Depois: olhar todas as páginas do PDF; reler em voz alta os campos narrativos, porque o conferidor do memorial não lê a língua; entregar com número (§ 9). A petição que leva a conta ao juízo é outro documento: diz o pedido, junta o memorial, indica bens à penhora quando possível e, na Justiça do Trabalho, segue a exigência do TRT.

## 8. O que esta skill não cobre

- **Liquidação trabalhista de verbas, reflexos, contribuição previdenciária, imposto de renda e FGTS**: faz-se no PJe-Calc. O programa atualiza o crédito trabalhista já líquido, em seis leituras, porque as normas nacionais não dizem como os juros se acumulam (`references/justica-do-trabalho.md`); devedor Fazenda Pública fica fora.
- **Outros tribunais de justiça**: a ordem para abrir ficha nova está no fim de `references/tribunais.md`, e começa pela leitura integral da norma, no texto oficial. Página de tribunal que a ferramenta de busca não lê abre-se em navegador comum.
- **Fazenda Pública na Justiça Estadual**: Estado e Município devedores têm índice e juros próprios (Tema 810 do STF, Emendas Constitucionais n.º 113/2021 e n.º 136/2025) e tabela em cada tribunal. O programa recusa a conta quando `caso.json` traz `"fazenda_publica": true`; na Justiça Federal, a conta contra a Fazenda faz-se pelo foro `jf_fazenda`.
- **Pagamento parcial feito pela Fazenda Pública**: o Manual de Cálculos da Justiça Federal reserva o art. 354 do Código Civil ao crédito que não se paga por precatório ou requisição, ao passo que o STJ o afasta das dívidas da Fazenda, com exceções no precatório complementar. O programa recusa o pagamento no foro `jf_fazenda`, porque não traz a conta desses abatimentos.
- **Fazenda Pública federal desde setembro de 2025**: o Supremo Tribunal Federal ainda não disse que índice vale entre a condenação e a expedição do precatório ou da requisição (Tema 1.484). O programa segue o Manual de Cálculos da Justiça Federal e calcula, para a nota ao patrono, as outras três contas em disputa (`references/justica-federal.md`).
- **Título que fixa índice próprio de correção** no TJSC e no TJSP, como IPCA ou IGP-M ao lado de juros de 1% ao mês: o programa só traz ali o índice da planilha ou da Tabela Prática. No TJRS e no TJPR, o índice do título informa-se em `"indice_ate_2024"` (IPCA, IGP-M ou INPC).
- **Prestação que vence depois do corte**: não entra no saldo, e o programa recusa a conta que a traga; o pedido das vincendas (art. 323 do CPC) faz-se na petição.
- **Pagamento feito enquanto os juros se capitalizam**, nas leituras trabalhistas `selic_composta` e `trd_composta`: faz-se no PJe-Calc.
- **Precatório já expedido, dívida tributária, benefício previdenciário, FGTS e desapropriação**: têm índice ou lei própria; a dívida federal dessas espécies está em outros itens do Manual de Cálculos, que o programa não aplica.
- **Juros contratuais de banco**: a taxa, a capitalização e os encargos da mora saem do contrato e da decisão que o reviu, e não da tabela do tribunal.
- **Alimentos**: seguem o índice do título ou o do art. 1.710 do Código Civil, com reajuste por salário mínimo ou por rendimento do devedor e rito próprio de cobrança, que o programa não traz.
- **Laudo e parecer de assistente técnico**: reservados a contador registrado (Decreto-Lei n.º 9.295/1946, art. 25, *c*).

## 9. Versões da entrega

Cada entrega sai em arquivo novo, com número seqüencial no nome (`_v01`, `_v02`), que não regride nem se reaproveita, e nunca por cima da anterior. O gerador grava sempre com os mesmos nomes, por cima do que houver na pasta de saída, de modo que a numeração se faz ao copiar os documentos para a pasta da entrega. Guardam-se com cada entrega o `caso.json`, o `resultado.json` e a planilha do mês, porque são eles que permitem refazer a conta.

## Primeira leitura: a de quem nada sabe

**Quando se aplica:** a todo texto que sai para leitor de fora, em toda versão entregue, a começar pela primeira, e antes de qualquer outra revisão.

**Ação exigida:** lê-se o texto na ordem em que o destinatário o lerá, sem recorrer ao que o redator sabe do caso. No memorial e na petição, o leitor presumido é o julgador que nunca viu os autos; na nota ao patrono, o advogado que não acompanhou a conta. A cada frase perguntam-se quem, o quê, qual, onde e quando. Marca-se cada termo de ofício, sigla, pessoa, órgão, documento ou fato usado antes de ser explicado, e cada artigo definido ou pronome sem referente já apresentado. Cada marca se corrige no ponto da primeira menção, com a explicação na própria frase. Quando há agente auxiliar, a leitura é feita por um agente que recebe só o texto, sem contexto algum do caso, e devolve a lista do que não entendeu.

**Por quê:** quem redigiu a conta já não vê o que falta ao leitor que a recebe pronta.

## A petição que leva a conta ao juízo abre por "Dos fatos"

O memorial segue por analogia a NBC TP 01, com a síntese do caso como segundo item. A petição que o junta é outro documento, e a sua primeira seção, depois do endereçamento, da qualificação e do vocativo, chama-se "Dos fatos". Os primeiros parágrafos dela, sem remissão a evento ou folha, contam o caso (o que aconteceu, com quem, onde e quando), a fase em que o processo está, com o que a decisão mandou pagar, e, em uma ou duas frases, a providência principal que se pede. São vedados o item separado de "Síntese" ou "Breve relato" e a lista dos pedidos antes do fim. O julgador que não se lembra dos autos precisa saber, por esses parágrafos, de que processo se trata, o que foi decidido e o que se pede.

## Fecho desta skill: sete perguntas sobre o memorial pronto, antes de entregar

São as ordens do lide desta skill, ditas como perguntas: a resposta "não" a qualquer uma manda o memorial de volta ao cálculo.

1. A ferramenta, o índice e a forma são os do órgão em que a conta será apresentada, com a ficha dele lida nesta sessão?
2. O critério está transcrito do título, com o lugar exato, e é ele que a conta segue?
3. Cada verba traz a resposta sobre se correção e juros correm ao mesmo tempo, com os termos iniciais que o título fixou?
4. A ferramenta é a do mês, os totais fecham pela soma dos valores impressos e a conferência independente bate?
5. O patrono recebeu a nota com as leituras e as outras formas de fazer a conta, o fundamento e a diferença em reais de cada uma e o que falta conferir, e o memorial não traz nada disso?
6. O conferidor passou, o PDF existe, todas as páginas foram olhadas e o documento tem o aviso da primeira página, o quadro do art. 524, as referências numeradas e a assinatura do patrono?
7. A norma do órgão foi lida inteira no texto oficial, e o que não está coberto foi dito ao patrono?
