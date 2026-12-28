# Registro de versões

Cada versão diz a data, o que mudou e a data em que as normas foram relidas. O número tem três partes: a primeira muda quando o método muda a ponto de a conta feita pela versão anterior precisar de revisão; a segunda, quando entra foro, regra ou programa novo; a terceira, quando se corrige erro ou texto.

## Versão 1.0.1, de 28/12/2026

Correções e avisos que saíram de uma auditoria externa da versão 1.0.0. Nenhum total das contas de teste mudou, e as normas não foram relidas, salvo a fórmula dos juros na planilha de São Paulo.

- **Conta e art. 523.** O pagamento anterior a toda a dívida é recusado, com a explicação do que fazer, em vez de sair como excesso a devolver. A descrição do pagamento já não o faz passar por depósito em garantia. O que se pagou no prazo do art. 523, mas abateu verba que a intimação não alcançou, já não aparece no memorial como redução da base, e a nota o diz.
- **Avisos novos na nota ao patrono.** Em São Paulo, os dias que a planilha do tribunal deixa sem juros, com o valor que dariam; na Justiça do Trabalho, a base dos juros desde 30/08/2024, com o valor da outra conta, e a deflação na leitura da Selic menos o IPCA; contra a Fazenda Pública federal, a Selic que corre antes do início dos juros; no Paraná, os dois efeitos da contagem em meses cheios nas leituras do Tema 1.368.
- **Conferidor do memorial.** Aceita a inscrição suplementar na OAB, o colchete na transcrição do título e a palavra "apêndice" fora do sentido de anexo; acusa nota de fim, trecho movido e campo automático do Word.
- **Programas.** Dado inválido em `caso.json` é recusado com mensagem, e não com erro do Python; a série diária do Banco Central baixa-se em blocos de dez anos, sem data que vença em 2029, e só se grava inteira; a conversão pelo LibreOffice não deixa pasta temporária.

## Versão 1.0.0, de 28/12/2026

Primeira versão pública. Traz a skill, as fichas dos órgãos com a data da leitura de cada norma, o programa de cálculo, o gerador do memorial e da nota ao patrono, o conferidor do memorial e os testes, com dez contas inventadas e as provas externas. O pagamento parcial imputa-se pelo art. 354 do Código Civil, o depósito em garantia abate na entrega ao credor (Tema 677 do Superior Tribunal de Justiça) e, no Tribunal de Justiça do Paraná, a correção conta meses cheios, como a contadoria; em cada um desses pontos, a nota ao patrono mostra a outra conta. As normas foram lidas em 26/12/2026. Antes da publicação, a versão passou por duas revisões adversárias, e os defeitos que elas acharam estão corrigidos e viraram testes, descritos em `testes/LEIA.md`.
