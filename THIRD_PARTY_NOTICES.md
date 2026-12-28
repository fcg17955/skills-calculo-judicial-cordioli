# Dados e obras de terceiros

A skill e os programas são do autor. Este arquivo reúne o que vem de terceiro, com a fonte, a licença e o lugar em que está no repositório.

## Séries do Banco Central do Brasil, sob a licença ODbL

Os arquivos `serie_188.json`, `serie_190.json`, `serie_432.json`, `serie_433.json`, `serie_4390.json`, `serie_7478.json`, `serie_7811.json` e `serie_29543.json`, da pasta `calculo-judicial-cordioli/testes/dados`, são extratos, sem alteração de valor, das séries de mesmo número do Sistema Gerenciador de Séries Temporais do Banco Central do Brasil, de janeiro de 2001 ao último mês publicado em dezembro de 2026 (a da taxa legal começa em agosto de 2024), baixados em dezembro de 2026 do endereço abaixo, em que o número depois de "sgs." é o código da série:

https://api.bcb.gov.br/dados/serie/bcdata.sgs.4390/dados?formato=json

O Portal de Dados Abertos do Banco Central (https://dadosabertos.bcb.gov.br) publica essas séries sob a Open Data Commons Open Database License (ODbL), cujo texto está em https://opendatacommons.org/licenses/odbl/1-0/. Esses oito arquivos continuam sob a ODbL, e não sob a licença do resto do repositório: quem os redistribui ou adapta credita o Banco Central do Brasil, mantém este aviso e oferece o extrato adaptado sob a mesma licença. Crédito: Banco Central do Brasil, Sistema Gerenciador de Séries Temporais.

Os arquivos da pasta `calculo-judicial-cordioli/testes/dados_de_mao` não vêm do Banco Central: são séries inventadas (inflação zero e taxa de 1% ao mês), escritas para que as contas de pagamento dos testes se confiram à mão.

## Recortes de planilhas de tribunal

Os arquivos `tjsc_planilha_2026-12_recorte.xlsx` e `tjsp_planilha_2026-12_recorte.xlsx`, da mesma pasta `testes/dados`, trazem só as colunas e as datas de índices que os testes usam, copiadas sem alteração de valor das planilhas de dezembro de 2026 que os tribunais oferecem ao público para o cálculo de débitos judiciais:

- Tribunal de Justiça de Santa Catarina, Contadoria Judicial Estadual, planilha de atualização monetária simples: https://www.tjsc.jus.br/web/processo-eletronico-eproc/contadoria-judicial-estadual
- Tribunal de Justiça de São Paulo, Secretaria de Primeira Instância, planilha de atualização monetária e juros moratórios: https://www.tjsp.jus.br/PrimeiraInstancia/CalculosJudiciais/Comunicado?codigoComunicado=339

As duas páginas, lidas em 26/12/2026, oferecem as planilhas gratuitamente para o cálculo do débito e não trazem licença, termo de uso nem aviso de reserva de direitos sobre elas. Os tribunais publicam as planilhas para que o público faça com elas o cálculo do débito, e os recortes servem a esse mesmo fim. Eles copiam só datas, índices e nomes de coluna, sem as fórmulas, o desenho nem as instruções da planilha, e a lei de direitos autorais não protege os dados em si mesmos, ainda que tirados de base de dados protegida (Lei n.º 9.610/1998, art. 7º, § 2º). Os recortes servem só aos testes: a conta verdadeira baixa a planilha do mês na página do tribunal. O crédito dos índices é de cada tribunal, e o tribunal que entender que o recorte não deve ficar aqui pode pedi-lo pela aba Issues, caso em que o arquivo sai e o teste passa a pedir a planilha do mês.

## Números publicados por terceiro, usados como prova

O programa de testes compara os seus resultados com números publicados por órgãos públicos, citados com a fonte em `calculo-judicial-cordioli/references`: seis testes feitos no sistema PJe-Calc, publicados pela Escola Judicial do Tribunal Regional do Trabalho da 12ª Região em 2022; três totais dos exemplos do Manual de Orientação de Procedimentos para os Cálculos na Justiça Federal, do Conselho da Justiça Federal, edição de dezembro de 2026; e uma conta de contadoria judicial transcrita em acórdão do Tribunal de Justiça do Paraná. São valores de conta, citados como fato, sem cópia do texto da fonte.

## Atos oficiais

As leis, as resoluções, os provimentos, os códigos de normas, as teses de tema repetitivo, as súmulas e os acórdãos citados e transcritos nas fichas são atos oficiais, sem direito autoral (Lei n.º 9.610/1998, art. 8º, IV), e se citam com a fonte e a data da leitura.

## Normas técnicas citadas, e não reproduzidas

O memorial segue, por analogia, a estrutura do item 58 da NBC TP 01 (R2), do Conselho Federal de Contabilidade, e a forma de citação e de referência das normas NBR 10520 e NBR 6023, da Associação Brasileira de Normas Técnicas. O repositório não reproduz o texto dessas normas.

## Programas e fonte que a skill usa, e não distribui

Os programas pedem os pacotes openpyxl e python-docx, de licença MIT, que cada pessoa instala do repositório oficial do Python pelo arquivo `requirements.txt`. Os documentos usam a fonte EB Garamond, de licença SIL Open Font License, que cada pessoa baixa em https://fonts.google.com/specimen/EB+Garamond. Nenhum deles está copiado neste repositório.
