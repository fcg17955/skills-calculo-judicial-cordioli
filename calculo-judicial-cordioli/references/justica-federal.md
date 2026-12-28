# Justiça Federal: Manual de Cálculos

**Fonte lida inteira** (97 páginas, em 26/12/2026): Manual de Orientação de Procedimentos para os Cálculos na Justiça Federal, edição de dezembro de 2026, com a Resolução CJF n.º 1.005, de 23/11/2026, que só alterou o capítulo das custas.

https://portal.trf6.jus.br/wp-content/uploads/2026/12/dez-2026-Manual-Calculos-Res-CJF-1005-23nov2026.pdf

O título vence o manual ("A decisão judicial é o balizador do cálculo", item 4.1), salvo quanto ao índice e à taxa de juros quando a lei muda depois (notas dos itens 4.1.2 e 4.1.3; Tema 176 do STJ). O programa cobre as ações condenatórias em geral (item 4.2), pela leitura `manual`, a que se somam, contra a Fazenda Pública, as três do Tema 1.484, descritas adiante. O manual tem regras próprias, que o programa não aplica, para benefício previdenciário (item 4.3: INPC e, desde setembro de 2025, taxa legal com dedução do INPC), repetição de indébito tributário (4.4: Selic desde 1996, juros do trânsito em julgado), desapropriação (4.5 e 4.6), ação trabalhista remanescente (4.7), FGTS (4.8), poupança (4.9), dívida fiscal (capítulo 2) e requisição complementar (capítulo 5). Nessas, lê-se o item do manual e faz-se a conta por ele.

## Regras comuns

- A variação de um mês aplica-se no mês seguinte.
- O corrigido não fica abaixo do valor nominal no fim da conta.
- Pagamento parcial: o item 4.1.8 manda aplicar o art. 354 do Código Civil, que abate primeiro os juros, só ao crédito não sujeito a requisição, isto é, ao do devedor que não paga por precatório nem por requisição de pequeno valor. Na requisição complementar, a nota 5 do item 5.2 afasta o artigo, salvo decisão judicial em contrário, embora o STJ o aplique quando o depósito foi menor do que o valor requisitado (`tribunais.md`, "Pagamento parcial, em todos"). Por isso o programa recusa pagamento no foro `jf_fazenda`.
- Os honorários do cumprimento de sentença não incidem sobre a multa de 10%.
- O IPCA-E mensal é a variação do IPCA-15; usa-se a série 7478 do Banco Central.
- Os juros excluem o mês de início e incluem o mês da conta, e incidem também sobre as parcelas vencidas antes do termo inicial (item 4.1.3, notas 4 e 5).
- Custas e despesas adiantadas, multas e indenizações processuais: só correção, sem juros, pelo indexador do item 4.2.1, que contra a Fazenda Pública é a Selic de dezembro de 2021 a agosto de 2025 (itens 4.1.5 a 4.1.7).
- Honorários contra a Fazenda Pública fixam-se por faixas de valor (item 4.1.4.2; art. 85, §§ 3º e 5º, do CPC). O programa aplica um só percentual e avisa.
- Honorários sobre o valor da causa: correção desde o ajuizamento e juros desde o trânsito em julgado; em valor certo, correção desde a decisão que os arbitrou (item 4.1.4).
- A forma da planilha é livre, "desde que seja observada a metodologia"; a que serve à requisição de pagamento traz todos os dados do ofício requisitório (item 4.2.1.1, nota 6).

## Devedor que não é Fazenda Pública (`jf_civil`)

**Lida em 26/12/2026. Vigiar:** edição do Manual de Cálculos posterior à de dezembro de 2026.

IPCA-E até o início dos juros; Selic, sem correção, do mês seguinte ao termo inicial até agosto de 2024; IPCA-E e taxa legal desde então. Quando os juros começam antes da correção, como no dano moral de responsabilidade extracontratual, corre a Selic inteira desde o início deles, pela letra do item 4.2.2, e o programa avisa que o devedor pode pedir a dedução da inflação.

## Fazenda Pública (`jf_fazenda`)

**Lida em 26/12/2026. Vigiar:** edição do Manual de Cálculos posterior à de dezembro de 2026; o julgamento do Tema 1.484 do STF, de que depende o índice posterior a agosto de 2025, e a Emenda Constitucional n.º 136/2025; a orientação do STJ que afasta o art. 354 do Código Civil das dívidas da Fazenda Pública.

De janeiro de 2003 a junho de 2009, Selic sem o IPCA-E, porque o manual não soma os dois (item 4.2.1.1, nota 2); depois, IPCA-E e juros da poupança até dezembro de 2021, com consolidação nesse mês; Selic simples até agosto de 2025; desde setembro de 2025, IPCA-E sobre o consolidado e taxa legal só sobre o principal corrigido. Crédito de servidor público rende 0,5% ao mês até junho de 2009 (item 4.2.2, nota 3), conta que o programa faz com `"natureza": "servidor_publico"`. De dezembro de 2021 a agosto de 2025, a Selic é índice único e corre desde o início da correção, ainda que os juros só comecem depois: a data deles não muda a conta nesse trecho, e o programa avisa, porque a Fazenda pode alegar que não havia mora. O art. 523 do CPC não se aplica (arts. 534, § 2º, e 85, §§ 3º e 7º).

**O que o caso tem de dizer.** `"natureza"`, com `"condenacao_em_geral"` ou `"servidor_publico"`, porque as demais espécies têm outro item no manual, e `"requisitorio_expedido": false`, porque o programa só faz a conta anterior à expedição. Os juros não podem começar antes da correção nem um dos dois ser excluído: o manual não traz essa conta, e o programa a recusa.

**O índice desde setembro de 2025 está em aberto.** O art. 3º da Emenda Constitucional n.º 113/2021 mandava aplicar a Selic em toda condenação da Fazenda. A Emenda n.º 136, publicada em 10/09/2025, trocou o artigo, que passou a tratar só do requisitório federal, da expedição ao pagamento: IPCA e juros simples de 2% ao ano, limitados à Selic. Para a fase anterior, não ficou regra escrita. O manual manda aplicar o IPCA-15 e a taxa legal e invoca o Tema 1.419 do STF, mas o Supremo esclareceu, nos embargos de declaração, que a tese desse tema vale só para a redação original do artigo (ARE n.º 1.557.312, Plenário, 18/05/2026, acórdão lido inteiro; trânsito em 16/09/2026). A lacuna é o objeto do Tema 1.484 (RE n.º 1.620.626 e RE n.º 1.623.818), com repercussão geral reconhecida em 26/09/2026 e sem julgamento do mérito em 26/12/2026 (acórdão da repercussão geral lido inteiro). O programa calcula por isso quatro leituras, que só diferem desde setembro de 2025:

- `manual`: IPCA-E e taxa legal, como manda o Conselho da Justiça Federal;
- `selic_mantida`: a Selic segue como índice único, solução da 15ª Turma Recursal de São Paulo no primeiro recurso;
- `poupanca_retomada`: volta o IPCA-E com juros da poupança, solução da 7ª Turma Recursal de Fazenda Pública do TJSP no segundo;
- `ipca_2_ao_ano`: a regra da Emenda n.º 136/2025 estende-se à fase anterior, tese da Fazenda do Estado de São Paulo.

O manual sustenta a primeira, que é a que a contadoria da Justiça Federal aplica, e a nota ao patrono mostra o total das quatro.

## Limites e prova do programa

Recusa correção anterior a janeiro de 2001 e juros anteriores a janeiro de 2003, em que valem os indexadores antigos da tabela do manual, e, no foro `jf_fazenda`, data-base anterior a setembro de 2024. No foro `jf_civil`, o pagamento anterior a essa data segue o item 4.2.2, nota 1, *b*: Selic até o mês anterior e 1% no mês do pagamento. O principal que resta segue com os mesmos encargos, de modo que o IPCA-E não volta a correr ao lado da Selic. O 1% vale para o que se pagou: a parte que resta segue a conta que teria sem o pagamento, com a Selic verdadeira daquele mês, e por isso o percentual de juros posterior ao pagamento traz a diferença entre as duas taxas. Refez os exemplos do manual: R$ 4.779,25 contra R$ 4.778,98 e R$ 5.218,89 contra R$ 5.218,27, na Fazenda; R$ 5.773,09 contra R$ 5.772,95, no devedor civil. A origem das diferenças está provada nos testes: os fatores de correção coincidem até a décima casa, ao passo que o manual corta em duas casas os percentuais e os valores intermediários. Com os mesmos cortes, os três totais saem no centavo.
