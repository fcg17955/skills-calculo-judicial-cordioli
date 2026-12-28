# O memorial: campos, estrutura, notações e desenho

## Campos de "memorial" em caso.json

| Campo | O que se escreve |
|---|---|
| `processo`, `juizo` | número do Conselho Nacional de Justiça; juízo com artigo ("a 1ª Vara Cível da Comarca de...") |
| `credor`, `devedor` | `nome` completo e `documento` ("CPF n.º ...", "CNPJ n.º ..."); sem o documento, o memorial sai com campo a completar |
| `patrono` | `nome` e `oab`, na forma `OAB/UF n.º N.NNN` |
| `titulo_executivo`, `titulo_referencia` | espécie, data e evento; referência completa pela NBR 6023 |
| `versao_ferramenta` | mês da planilha do TJSC ou do TJSP |
| `sintese` | lista de parágrafos: quem pediu o quê, o que aconteceu, o que cada decisão mudou e se há trânsito |
| `criterio_local` | "no item 3 da fundamentação da sentença" |
| `criterio_transcricao` | palavras exatas do título, com `[...]` e `[sic]` onde couber |
| `analise_criterio` | lista de parágrafos: em cada verba, onde os encargos correm juntos e onde correm sós, e por isso qual leitura se aplica |
| `local`, `data` | "Exemplo/SC"; "AAAA-MM-DD" |

Na conta trabalhista, `caso.json` leva `ajuizamento`, a data de cada parcela é o vencimento, e o quadro do art. 524 dá lugar ao quadro dos elementos da conta (art. 879 da CLT), em que os valores apurados no PJe-Calc entram por `itens_pje_calc` (lista de `descricao` e `valor`).

Facultativos: `identificacao`, `diligencias`, `ressalvas`, `descontos_obrigatorios`, `bens_penhora`, `pendencias` (só na nota), `subtitulo` e `referencias_extras`. Nos textos, `[[titulo]]` cita o título, e as demais chaves citam a fonte correspondente: `[[cc]]` (Código Civil), `[[cpc]]`, `[[cmn]]` (resolução da taxa legal), `[[t1368]]` e `[[t677]]` (temas do STJ), `[[sumulas]]`, `[[sgs]]` (séries do Banco Central), `[[clt]]`, `[[lei8177]]`, `[[adc58]]` e `[[tst713]]` (critério trabalhista), `[[csjt185]]`, `[[cjf]]` (Manual de Cálculos da Justiça Federal), `[[dec1544]]` e as da norma de cada tribunal (`[[tjsc_plan]]`, `[[tjsc_nota]]`, `[[tjsp_plan]]`, `[[tjsp_tab]]`, `[[tjpr_cn]]`, `[[tjrs_cn]]`); o programa numera pela ordem de entrada. A norma do tribunal que não foi aberta não se cita como lida.

## Estrutura, por analogia ao item 58 da NBC TP 01 (R2)

Primeira página com quadro de identificação, aviso de que não é laudo e tabela de resumo. Seguem: identificação; síntese; objeto e objetivo; critério do título; metodologia e fontes; diligências; cálculo por verba, pagamentos, honorários, custas e encargos do art. 523; conferência independente, quando há; requisitos do art. 524 do CPC; ressalvas; conclusão; termo de encerramento; data e assinatura do patrono; referências.

## Notações contábeis

- Valores em reais com duas casas; fator com seis; percentual de juros com quatro.
- Valor a deduzir entre parênteses; D para débito do devedor e C para crédito a favor dele, na conta corrente.
- Cada tabela traz a data-base no título, a unidade no cabeçalho, a linha de total em destaque e a fonte embaixo.
- A soma das células impressas é igual ao total; o conferidor soma cada coluna.
- Equações numeradas à direita, com cada letra explicada depois de "em que:".
- Regime de capitalização dito em palavras.

## Notações jurídicas

- Quadro do art. 524 do CPC, inciso por inciso. No TJPR, os dados do art. 130 do código de normas ficam na primeira página e no item 1.
- Citação numérica da NBR 10520, em colchetes, e referências pela NBR 6023. Só entra na lista o que foi citado.
- Cada decisão com o nome do ato, o órgão, a data e o evento.
- Assinatura do patrono, sem contador, sem autor do cálculo e sem nome de programa.
- Nenhuma linha de versão, nome de arquivo, apêndice ou anexo que não exista. As leituras alternativas e as outras formas de fazer a conta (imputação do pagamento, data em que o depósito em garantia abate, contagem da correção no TJPR) ficam na nota ao patrono.

## Desenho

Folha A4, margens de 3 cm à esquerda e em cima e de 2 cm à direita e embaixo; EB Garamond 13, transcrição em 12 com recuo de 4 cm, tabelas em 9,5; entrelinha de 1,5 no texto e simples nas tabelas; tabelas abertas dos lados, com cabeçalho cinza repetido em cada página; siglas em versalete e capitular de duas linhas no primeiro parágrafo; número da página no alto, a partir da segunda; número do processo no rodapé. A EB Garamond é livre (https://fonts.google.com/specimen/EB+Garamond) e instala-se antes da primeira conta; se faltar, o programa usa a Garamond, e, sem nenhuma das duas, avisa. Com `--fonte`, escolhe-se outra.

## Grafia

O texto fixo do memorial e da nota segue a grafia anterior ao Acordo Ortográfico de 1990, que é a assinatura do autor desta skill; o README.md do repositório diz por quê. Não se troca pela oficial nem se oferece a troca como opção; os campos narrativos saem como o patrono os escrever.

## Depois de gerar

1. Rodar `scripts/conferir_memorial.py`.
2. Abrir o PDF que o gerador gravou e olhar cada página: tabela partida, título sozinho no pé, assinatura separada do termo, capitular fora do lugar.
3. Ler o texto como quem nada sabe do caso e, depois, como o devedor que quer impugnar.
4. Corrigir em `caso.json`, rodar `calcular.py` se mudou o número do processo ou algum dado da conta, e gerar de novo; não emendar o .docx à mão antes de o patrono recebê-lo.
