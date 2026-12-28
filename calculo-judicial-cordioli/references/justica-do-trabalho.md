# Justiça do Trabalho: critério nacional, o que o programa calcula e a exigência de cada tribunal

**Lida em 26/12/2026. Vigiar:** a versão do PJe-Calc, que era a 2.16.0 em 26/12/2026, e a série que ela usa para a taxa legal; ato do CSJT que adapte a Resolução n.º 380/2024 à Lei n.º 14.905/2024; a exigência do tribunal regional do caso e o despacho que abriu o prazo.

A leitura foi feita nos sítios oficiais. Em cada ponto está dito o que foi lido inteiro e o que não foi.

## 1. O critério nacional de correção e de juros (devedor que não é Fazenda Pública)

Fontes lidas: ementa e decisão das ADC n.º 58 e 59 do STF, com os embargos de declaração; ementa, mérito e dispositivo do acórdão da SBDI-1 do TST no E-ED-RR-713-03.2010.5.04.0029 (julgado em 17/10/2024, publicado em 25/10/2024, embargos rejeitados em 13/11/2025); art. 39 da Lei n.º 8.177/1991; arts. 879, 883 e 899 da CLT; arts. 389 e 406 do Código Civil; Resolução CMN n.º 5.171/2024 e Resolução CSJT n.º 380/2024, inteiras.

| Período | Encargo | Fonte |
|---|---|---|
| do vencimento de cada parcela à véspera do ajuizamento | IPCA-E mais juros "equivalentes à TRD acumulada" | ADC 58, item 6 da ementa; Lei n.º 8.177, art. 39, *caput* |
| do ajuizamento a 29/08/2024 | só a Selic, que vale por correção e juros | ADC 58, item 7 e embargos; SBDI-1, alínea *b* |
| desde 30/08/2024 | IPCA mais juros pela "subtração SELIC - IPCA", com taxa zero se o resultado for negativo | SBDI-1, alínea *c*; Código Civil, arts. 389 e 406 |

Regras que acompanham a tabela:

- **Coisa julgada.** A sentença transitada que adotou expressamente TR ou IPCA-E e juros de 1% ao mês mantém-se; a omissa, ou a que remete "aos critérios legais", segue a tabela (modulação da ADC 58, itens i e iii). Os pagamentos já feitos não se recalculam.
- **Marco.** É o ajuizamento, e não a citação (erro material corrigido nos embargos); o dia do ajuizamento já é fase judicial.
- **Época própria.** Salário pago até o quinto dia útil do mês seguinte não sofre correção; passado esse dia, corrige-se desde o dia 1º do mês seguinte ao da prestação (Súmula n.º 381 do TST). A data de cada parcela, em `caso.json`, é esse vencimento.
- **Juros sobre o valor corrigido** (Súmula n.º 200) e devidos mesmo sem pedido (Súmula n.º 211).
- **Dano moral.** A Súmula n.º 439 do TST foi cancelada pela Resolução n.º 225/2025; vale o regime geral, desde o ajuizamento.
- **Empresa em liquidação extrajudicial:** correção sem juros de mora (Súmula n.º 304).
- **Imposto de renda:** os juros de mora ficam fora da base (OJ n.º 400 da SBDI-1). **Contribuição previdenciária e imposto de renda:** Súmula n.º 368, apuração mês a mês.
- **Fazenda Pública:** regime próprio (OJ n.º 7 do Tribunal Pleno, Tema 810 do STF, Emenda n.º 113/2021, tabela do art. 3º da Resolução CSJT n.º 380/2024). O programa recusa.

## 2. O que as normas nacionais não dizem, e o programa mostra

Nenhum texto nacional lido responde a três perguntas, e, nas duas primeiras, o PJe-Calc oferece mais de uma opção:

1. se os juros pela TR, antes do ajuizamento, somam-se ou se capitalizam (o sistema tem "TRD Juros Simples" e "TRD Juros Compostos"; o relatório-exemplo de 2022 da Escola Judicial do TRT da 12ª Região imprime juros simples);
2. como a Selic se acumula (o sistema tem "SELIC (Receita Federal)", "SELIC Simples" e "SELIC Composta"; a primeira é a soma simples com 1% no mês do pagamento, e é a que o mesmo relatório-exemplo imprime);
3. se a taxa legal, desde 30/08/2024, é a série do Banco Central (Selic e IPCA-15 do mês anterior, Resolução CMN n.º 5.171), que é a que as tabelas do PJe-Calc trazem, ou a Selic do mês menos o IPCA do mesmo mês, que é o que o TST escreveu.

Outros dois pontos ficam sem resposta nas fontes lidas, e o programa os avisa na nota ao patrono. O primeiro é a base dos juros desde 30/08/2024: a conta os aplica ao valor corrigido sem a Selic da fase judicial, que trata como juros, ao passo que quem a tomar por correção a põe na base, e o total cresce (R$ 17.690,59 e R$ 18.456,06, em parcela de R$ 10.000,00 de março de 2020, com ação de 05/01/2021 e corte em 30/11/2026). O segundo é a deflação na leitura `selic_menos_ipca`: a subtração literal do acórdão soma o IPCA negativo e dá, no mês, juros acima da Selic.

A Resolução CSJT n.º 380/2024, anterior à Lei n.º 14.905/2024, não foi adaptada por ato achado; o manual oficial do PJe-Calc parou em 11/01/2024, e as notas de versão não falam da lei. A versão atual do sistema é a 2.16.0, de 25/06/2026; a tela dela não foi vista.

O programa (`"foro": "trabalho"`, com `"ajuizamento"`) calcula por isso seis leituras, e a nota ao patrono mostra a diferença em reais: `padrao` (TR simples, Selic simples, taxa legal do Banco Central), `selic_composta`, `selic_menos_ipca`, `trd_composta`, `titulo_tr_1` e `titulo_ipcae_1` (as duas últimas para a coisa julgada). A Selic "Receita Federal" não está no programa, porque o 1% que a distingue da soma simples pertence ao mês do pagamento: na conta com corte posterior a 29/08/2024, esse mês já está na fase do IPCA e da taxa legal. Antes de assinar, refaz-se uma parcela no PJe-Calc Cidadão, e prevalece o relatório dele.

**Prova externa, até setembro de 2022.** A Escola Judicial do TRT da 12ª Região publicou uma tabela de testes feitos no próprio PJe-Calc (página 84 da apresentação de 16/09/2022, conferida no portal do tribunal em 26/12/2026): verba salarial de R$ 1.000,00 não paga em fevereiro de 2016, ação ajuizada em 05/01/2021, conta de 09/09/2022.

https://portal.trt12.jus.br/sites/default/files/2025-11/Apresenta%C3%A7%C3%A3o%20do%20Encontro%20S%C3%ADncrono%20(3)%20(1).pdf

| Opção do PJe-Calc | PJe-Calc (R$) | Programa (R$) | Leitura do programa |
|---|---|---|---|
| IPCA-E, TRD simples e Selic simples | 1.378,26 | 1.378,28 | `padrao` |
| IPCA-E, TRD simples e Selic composta | 1.386,47 | 1.386,46 | `selic_composta` |
| IPCA-E, TRD simples e Selic da Receita Federal | 1.390,33 | 1.390,35 | `padrao`, mais 1 ponto percentual |
| IPCA-E, TRD composta e Selic da Receita Federal | 1.390,67 | 1.390,67 | `trd_composta`, mais 1 ponto percentual |
| só Selic simples, do ajuizamento em diante | 1.118,31 | 1.118,31 | `padrao`, com a parcela na data do ajuizamento |
| só Selic composta, do ajuizamento em diante | 1.125,11 | 1.125,08 | `selic_composta`, com a parcela na data do ajuizamento |

A conta do programa parte do dia 1º de março de 2016, como manda a Súmula n.º 381, e vai até 31/08/2022, porque a Selic de setembro ainda não estava publicada em 09/09/2022. A coincidência prova a série da TR, o rateio por dias corridos no mês do ajuizamento e a soma simples das taxas. A fase posterior a 29/08/2024 foi comparada, em 26/12/2026, com as tabelas nacionais que o PJe-Calc importa, publicadas pelo TRT da 12ª Região em 11/12/2026 (arquivo TABELASNACIONAISREGIONAIS202612110329.idc, SHA-256 1177ce097e1c55598a9639ee368978e302b635411d9e3ad9b037b617a8409f1b). De janeiro de 2016 a novembro de 2026, a TR, o IPCA-E e a Selic do mês são iguais aos do Banco Central, assim como o IPCA desde janeiro de 2024. A taxa legal é a série 29543, repartida por dia corrido e com os dias 30 e 31 em agosto de 2024, salvo em abril de 2026, em que a tabela do sistema traz 0,895770%, e o Banco Central, 0,768672%: a conta do sistema dá, por esse mês, cerca de R$ 1,27 a mais em cada mil reais corrigidos. Os fatores que o próprio Banco Central publica confirmam o número dele (Selic de março, 1,01212054, dividida pelo IPCA-15 de março, 1,0044), ao passo que o número do sistema não se reproduz com nenhum deles, e não se achou ato que explique a diferença. Falta comparar um relatório inteiro impresso pelo sistema com atualização posterior a agosto de 2024.

https://portal.trt12.jus.br/pjecalccidadao/tabelasauxiliares

## 3. O que o programa não faz

Atualiza crédito já líquido: conta homologada, acordo descumprido, indenização em valor certo, honorários. Não apura verbas, reflexos, contribuição previdenciária, imposto de renda, FGTS nem custas, que são do PJe-Calc; os valores apurados lá entram no memorial pelo campo `itens_pje_calc`, como informados. Recusa a multa do art. 523 do CPC, as custas e a Fazenda Pública.

## 4. A ferramenta e a regra nacional de forma

O PJe-Calc é a ferramenta padrão da Justiça do Trabalho, e o PJe-Calc Cidadão, a versão para advogados (página do TRT da 8ª Região, que o desenvolve). A Resolução CSJT n.º 185/2017, na republicação de 06/05/2022, art. 22: usuários internos e peritos juntam "obrigatoriamente em PDF e com o arquivo 'pjc'" (§ 6º); os demais usuários externos apresentam os cálculos "em PDF e, a critério dos interessados, preferencialmente acompanhados do arquivo 'pjc'" (§ 7º); nesse caso a secretaria lança os valores homologados (§ 8º). Impugnação: prazo comum de oito dias, com itens e valores, sob pena de preclusão (CLT, art. 879, § 2º).

## 5. A exigência de cada tribunal regional para a conta da parte

Nenhuma norma regional lida fixa índice ou juros próprios. O despacho que abre o prazo pode pedir mais do que a norma e se cumpre.

| TRT | Regra regional para a parte | Norma e leitura |
|---|---|---|
| 1ª (RJ) | sem regra na norma lida | Consolidação, Prov. CR 3/2024; lido o capítulo geral da execução, o resto por busca |
| 2ª (SP) | planilha "elaborada e atualizada por meio do PJeCalc", em 8 dias, com a contribuição previdenciária; despesas e tributos separados do crédito | Consolidação, Prov. GP/CR 4/2026, arts. 680 a 684; lida inteira |
| 3ª (MG) | prazo comum de 10 dias; conta "sempre com memória e com resumo", com oito itens na memória e resumo de *a* a *k*; não menciona o PJe-Calc | Provimento Geral Consolidado, arts. 104 a 107; lidos inteiros |
| 4ª (RS) | sem regra | Consolidação, Prov. 267/2019; lida inteira |
| 5ª (BA) | PJe-Calc preferencial; com ele, PDF e .PJC; com outro sistema, arquivo editável com as fórmulas à secretaria | Ato Conjunto GP/CR 7/2021, alterado pelo 9/2022; lido inteiro |
| 6ª (PE) | PDF e, a critério do interessado, .pjc; o art. 1º, § 1º, que veda outro sistema, segue no texto | Ato Conjunto GP-CRT 2/2018, alterado; lido inteiro |
| 7ª (CE) | sem regra | Consolidação de 2009, atualizada em 2016; lido o capítulo |
| 8ª (PA/AP) | sem regra regional vigente | provimento consolidado revogado pela Resolução 17/2021 |
| 9ª (PR) | PJe-Calc recomendado; em outra plataforma, PDF e, a critério, resumo em .pjc; a conta inclui previdência, imposto de renda, honorários, custas e os meses do rendimento acumulado | Provimento Geral de 17/03/2023, arts. 174 a 182; lidos inteiros |
| 10ª (DF/TO) | PJe-Calc preferencial; em outra plataforma, "necessária juntada" do PDF com o resumo em .pjc | Provimento 1/2021, arts. 130 a 136; lidos inteiros |
| 11ª (AM/RR) | PDF; .pjc a critério; despesas e tributos separados; quem impugna apresenta a própria conta | Provimento 03/SCR, de 13/12/2024, arts. 231 a 237; lidos inteiros |
| 12ª (SC) | sem regra para a parte | Consolidação (republicada em 2025), lida inteira; Recomendação CR 4/2018 dirige-se a juízos e peritos |
| 13ª (PB) | sem regra | Consolidação; lido o que trata de cálculo |
| 14ª (RO/AC) | "Para elaboração dos cálculos pelas partes ou pelo juízo será utilizada a ferramenta PJe-Calc"; impugnação em 8 dias | Provimento Geral Consolidado de 2024, arts. 153 a 159, lidos em PDF de fonte embaralhada: conferir os números dos artigos no original |
| 15ª (Campinas) | "quaisquer cálculos" em PDF e com o .pjc; sem ele e sem justificativa técnica, perícia ou presunção a favor da conta contrária | Prov. GP-VPJ-CR 5/2012, art. 34; Ordem de Serviço 1/2026-CR; lidos. As portarias locais de parametrização não foram lidas |
| 16ª (MA) | sem regra | Provimento Geral Consolidado; lido |
| 17ª (ES) | PJe-Calc "preferencialmente"; não sendo possível, PDF | Provimento Consolidado, art. 86, § 1º, redação do Prov. 3/2024; lido |
| 18ª (GO) | "Quando apresentados pelas partes, os cálculos deverão utilizar o sistema PJe-Calc"; memória, resumo e notas explicativas; impugnação em 8 dias | Provimento Geral Consolidado até o Prov. SCR 3/2026, arts. 76 a 87; lido inteiro |
| 19ª (AL) | não se admitem cálculos de sistema diverso do PJe-Calc; planilhas do PJe-Calc Cidadão nos autos e .PJC à unidade | Provimento 1/2018; lido. Regra anterior à mudança nacional de 2021: conferir a prática da vara |
| 20ª (SE) | sem regra | Consolidação; lido o capítulo |
| 21ª (RN) | sem regra na norma lida; o PJe-Calc Cidadão pede a tabela mensal do próprio tribunal | Ato GP 72/2026, lido; a Recomendação CR 9/2021, digitalizada, não foi lida |
| 22ª (PI) | sem regra para a parte; a recomendação lista o conteúdo mínimo da planilha dos calculistas das varas (taxa e termo inicial dos juros, índices com fundamento legal, histórico salarial, divisores, alíquotas) | Recomendação CR 2/2024, lida; o tribunal usa a consolidação nacional |
| 23ª (MT) | sem regra; usa tabelas auxiliares próprias no PJe-Calc | Consolidação; lido o capítulo |
| 24ª (MS) | conta com "demonstrativo analítico, com indicação dos critérios ou do método" | Provimento Geral Consolidado, arts. 134 a 138; lidos |

Onde a norma regional é mais rigorosa do que a nacional (2ª, 14ª, 15ª, 18ª e 19ª Regiões), a conta da parte faz-se no PJe-Calc, e o programa desta skill serve de conferência.

## 6. Ordem de trabalho

1. Transcrever do título as verbas, os índices e os juros; ver se há coisa julgada sobre eles.
2. Ver, na tabela do item 5, o que o tribunal pede, e ler o despacho.
3. Liquidação de verbas: PJe-Calc Cidadão, com a tabela do mês; exportar PDF e .pjc.
4. Atualização de valor líquido: `scripts/calcular.py`, conferida em uma parcela no PJe-Calc.
5. Memorial em PDF pelo gerador; no tribunal que exige o PJe-Calc, o memorial acompanha o relatório do sistema, e não o substitui.
