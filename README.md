# Atualização de valores judiciais: conta e memorial de cálculo conferíveis

Esta skill é uma pasta de instruções e programas que ensina um assistente de inteligência artificial, como o Claude, a atualizar dívida judicial, a gerar o memorial de cálculo em Word e PDF e a conferir o documento pronto. Segue o formato aberto Agent Skills (https://agentskills.io/specification), de modo que serve ao Claude e aos demais assistentes que adotam o formato. Versão 1.0.0.

## Aviso de responsabilidade

A conta feita com esta skill não substitui a do juízo, a da contadoria judicial nem o trabalho de contador registrado, a quem a lei reserva o laudo e o parecer de assistente técnico (Decreto-Lei n.º 9.295/1946, art. 25, *c*). A skill também não é parecer jurídico, de modo que quem assina a conta responde por ela: lê o título inteiro, escolhe a leitura, confere cada parcela no documento dos autos e refaz ao menos uma delas na ferramenta do tribunal. O material é oferecido como está, sem garantia de que a norma lida continue em vigor.

## O que ela não cobre

- Fazenda Pública na Justiça Estadual e na Justiça do Trabalho;
- pagamento parcial feito pela Fazenda Pública, em qualquer foro;
- precatório ou requisição de pequeno valor já expedidos;
- crédito previdenciário e tributário;
- título que fixa índice próprio de correção ao lado dos juros, no TJSC e no TJSP;
- juros contratuais de banco;
- alimentos;
- os tribunais de justiça cuja norma a skill não traz, que são todos, menos os de Santa Catarina, São Paulo, Paraná e Rio Grande do Sul;
- liquidação de verbas trabalhistas, que se faz no PJe-Calc: o programa só atualiza o crédito já líquido.

## O que ela faz

A skill parte do título executivo, e não da tabela: o critério que a sentença ou o acórdão fixou vence o índice do tribunal. O assistente transcreve esse critério, classifica cada verba conforme correção e juros corram juntos ou separados e escreve um arquivo com as datas e os valores. A partir dele:

- `calcular.py` calcula várias leituras do título (leitura é cada modo de aplicar à conta o critério de correção e de juros), põe em destaque a adotada e soma honorários, custas e os encargos do art. 523 do Código de Processo Civil; abate os pagamentos como manda o art. 354 do Código Civil, primeiro nos juros vencidos e depois no principal, e só abate o depósito feito em garantia do juízo quando o dinheiro é entregue ao credor (Tema 677 do Superior Tribunal de Justiça). As leituras são as que o programa traz para cada tribunal, e não todas as que a jurisprudência admite;
- `gerar_memorial.py` grava o memorial, que vai aos autos, e a nota ao patrono, que é o advogado da parte, a qual não vai aos autos e mostra quanto daria cada leitura do título e cada outra forma de fazer a conta (a imputação do pagamento, a data em que o depósito abate, a contagem da correção), com o fundamento, a diferença em reais e o que falta conferir;
- `conferir_memorial.py` gera de novo o memorial e o compara com o documento pronto, texto a texto e célula a célula, soma de novo as tabelas e acusa citação sem referência, campo por completar e falta de assinatura. O que o advogado narra (a síntese do caso e a transcrição do critério) confere-se por leitura, com o título.

| Onde corre o processo | De onde saem os índices |
|---|---|
| TJSC | planilha da Contadoria Judicial Estadual, baixada no mês |
| TJSP | planilha cível e Tabela Prática, baixadas no mês |
| TJPR e TJRS | séries do Banco Central, na regra das câmaras e da Consolidação Normativa Judicial |
| Justiça Federal | Manual de Cálculos do Conselho da Justiça Federal, com as séries do Banco Central |
| Justiça do Trabalho | critério do STF e do TST, com as séries do Banco Central |

## O que foi conferido, e o que não foi

- Dez contas inventadas acompanham a skill com os valores esperados: sete, uma por foro, e três de pagamento, cujos resultados se conferem à mão, pela conta escrita no próprio programa de testes. As somas por leitura das sete primeiras foram refeitas por outro programa, escrito à parte, com o mesmo resultado no centavo.
- Na Justiça do Trabalho, seis testes feitos no próprio PJe-Calc, publicados pela Escola Judicial do TRT da 12ª Região em 2022, coincidem com o programa, com diferença de até três centavos em mil reais. A fase posterior a 29/08/2024 foi comparada, índice por índice, com as tabelas oficiais que o PJe-Calc usa, publicadas pelo TRT da 12ª Região em 11/12/2026: o IPCA e a taxa legal são os mesmos do Banco Central, salvo a taxa legal de abril de 2026, em que a tabela do sistema traz 0,895770%, e o Banco Central, 0,768672%. Falta comparar um relatório inteiro impresso pelo sistema.
- Na Justiça Federal, os exemplos do manual de dezembro de 2026 coincidem, com diferença de até 62 centavos em cinco mil reais, que vem das casas decimais que ele corta: feitos os mesmos cortes, os três totais saem no centavo. O índice das condenações da Fazenda Pública federal desde setembro de 2025 está em aberto no Supremo Tribunal Federal (Tema 1.484), de modo que a nota ao patrono mostra as quatro contas em disputa.
- No TJPR, a correção em meses cheios, que é o padrão do programa, repete, centavo por centavo, uma conta de contadoria judicial transcrita em acórdão (R$ 8.099,47 sobre R$ 5.670,00, em seis anos), ao passo que a contagem por dia, que o programa também oferece, dá 0,05% a mais nesse caso. As contas comparadas são anteriores à Lei n.º 14.905/2024.
- A regra dos pagamentos sai do texto dos arts. 354 e 355 do Código Civil e de nove acórdãos do Superior Tribunal de Justiça sobre o primeiro deles, lidos inteiros. Nenhum decide se os juros de todas as parcelas vêm antes do principal da primeira, de modo que a nota ao patrono mostra as duas contas. Do Tema 677, sobre o depósito em garantia, foram lidos inteiros o acórdão, que negou a modulação dos efeitos, e os quatro acórdãos de embargos de declaração.
- Antes da publicação, a skill passou por revisão adversária, que tentou fazer o programa errar. Cada defeito achado foi corrigido e virou teste permanente, descrito em `testes/LEIA.md`. No fim, seiscentas contas sorteadas em cinco foros, refeitas por programa escrito à parte, coincidiram com diferença de até dois centavos, salvo as dezoito que o programa recusa.
- No TJRS, a contagem por dia repete, no centavo, três contas que a Desembargadora Maria Isabel de Azevedo Souza fez na ferramenta do tribunal e transcreveu em processos de 2020 e 2021, com o IPCA-E desde janeiro de 2001. Outras duas contas dela não coincidiram com nenhum dos cinco índices testados, e as decisões não dizem qual foi usado. As cinco são anteriores à Lei n.º 14.905/2024, e a ferramenta estava em manutenção em 26/12/2026.

Cada ficha traz a data em que a norma foi lida e a lista do que pode mudar. Passados seis meses da leitura, o programa avisa que a norma tem de ser relida antes de a conta ser usada.

## Como usar

Com a skill instalada, pede-se a conta em linguagem comum e entrega-se ao assistente o título inteiro, com os documentos das parcelas. Por exemplo:

> Atualize esta condenação até o último mês com índice publicado. O processo corre no TJPR; a sentença e o acórdão estão em anexo, a citação foi em 20/06/2023 e houve um depósito de R$ 2.000,00 em 10/02/2026. Quero o memorial e a nota com as leituras.

O assistente escreve o arquivo do caso (`caso.json`), roda os programas e devolve o memorial e a nota. Quem preferir pode escrever o arquivo e rodar os programas sem assistente algum, pelas instruções de `calculo-judicial-cordioli/SKILL.md`, partes 5 e 7.

## Como instalar

No Claude Code, que é a versão para programadores, registra-se este repositório como marketplace (catálogo de plugins, que são pacotes de extensão) e instala-se o plugin da skill:

```
/plugin marketplace add fcg17955/skills-calculo-judicial-cordioli
/plugin install calculo-judicial-cordioli@skills-calculo-judicial-cordioli
```

Sem o sistema de plugins, basta copiar a pasta `calculo-judicial-cordioli` para `~/.claude/skills/`.

No aplicativo do Claude (claude.ai e aplicativo de computador), compacta-se a pasta `calculo-judicial-cordioli` em um arquivo `.zip`, com a pasta e o `SKILL.md` dentro dela, e envia-se o arquivo pela página de envio da conta, https://claude.ai/plugins/new/upload; a execução de código precisa estar ligada na conta. O passo a passo oficial está em https://support.claude.com/en/articles/12512180-using-skills-in-claude.

No Codex, da OpenAI, copia-se a pasta para `$HOME/.agents/skills`, que vale para todos os projetos do usuário, ou para a pasta `.agents/skills` do projeto, conforme https://learn.chatgpt.com/docs/build-skills, página lida em 07/12/2026. Em outro assistente compatível com o formato Agent Skills, copia-se a pasta para o diretório de skills que o assistente indicar.

O aplicativo do Claude já traz o Python. Para rodar os programas no próprio computador, instala-se o Python 3.9 ou mais novo (https://www.python.org/downloads/), abre-se o terminal na pasta da skill e digitam-se os comandos abaixo, que instalam os pacotes openpyxl e python-docx e refazem as contas de teste, com os documentos:

```
python -m pip install -r requirements.txt
python testes/rodar_testes.py --memorial
```

O PDF sai pelo Word, no Windows, ou pelo LibreOffice (https://www.libreoffice.org/), em qualquer sistema. A fonte dos documentos é a EB Garamond, livre, que se baixa em https://fonts.google.com/specimen/EB+Garamond; se ela faltar, o programa avisa. Os testes não usam a internet, ao passo que a conta verdadeira baixa do Banco Central as tabelas mensais de índices, chamadas de séries. Se o assistente não alcançar esse endereço, o programa diz que arquivo baixar e onde pô-lo. Os testes ficam dentro da pasta da skill, e não na raiz do repositório, para acompanharem a skill instalada sozinha.

## Versões

O arquivo `CHANGELOG.md` registra, por versão, a data, o que mudou na skill e nos programas e a data em que as normas foram relidas.

## Por que a grafia é a anterior ao Acordo de 1990

Os textos, o memorial e a nota escrevem "freqüente", "idéia" e "contra-razões" de propósito. O autor conserva a ortografia que vigorou no Brasil de 1971 a 2008, porque a tem por mais bonita e mais clara e porque estudiosos da língua, como Pasquale Cipro Neto e Sérgio de Carvalho Pachá, reprovaram as mudanças do Acordo de 1990. O documento sai também em Word, onde quem preferir a grafia oficial pode editá-lo.

## Dados pessoais e sigilo

A pasta não traz nome de parte nem dado de processo em teste ou exemplo: os casos são inventados. As fichas citam acórdãos pelo número, como jurisprudência. O arquivo do caso, com nome e CPF, fica no computador de quem calcula, e autos sob Segredo de Justiça não se enviam a serviço externo.

## Elaboração

A skill foi redigida com o Claude, assistente de inteligência artificial da Anthropic, que também leu as normas nos sítios oficiais. O que ficou sem ler está dito em cada ficha. O autor dirigiu o trabalho, decide a publicação e responde pelo conteúdo.

## Colaboradores

Relatos de erro e propostas de alteração são bem-vindos, nas condições do arquivo `CONTRIBUTING.md`. Cada proposta aceita será creditada aqui, abaixo do autor, com o nome de quem a escreveu. Ainda não há colaboradores.

## Sobre o autor

Fernando Cordioli Garcia é Bacharel em Direito pela Universidade do Planalto Catarinense — UNIPLAC (2003). É Especialista em Direito Material e Processual Civil pela Faculdade de Ciências Sociais de Florianópolis, do Complexo de Ensino Superior de Santa Catarina — CESUSC (2007), e em Direito e Gestão Judiciária para Magistrados pela Universidade Federal de Santa Catarina — UFSC (2008), em convênio com a Academia Judicial do Tribunal de Justiça de Santa Catarina — TJSC. Foi Advogado inscrito na OAB/SC de 2004 a 2007 e, depois, Juiz de Direito do TJSC, de 2007 a 2016, aposentado compulsoriamente. Pesquisa os Direitos Humanos dos magistrados, a Lei Orgânica da Magistratura Nacional — LOMAN e o Assédio Moral dentro das instituições. É autor também das skills de recurso extraordinário e de agravo em recurso extraordinário ao Supremo Tribunal Federal, publicadas em https://github.com/fcg17955/skills-recursos-stf, e da skill de petição individual à Comissão Interamericana de Direitos Humanos, publicada em https://github.com/fcg17955/skills-direitos-humanos.

Currículo Lattes: https://lattes.cnpq.br/9630173863817943

ORCID: https://orcid.org/0009-0005-8207-3581

LinkedIn: https://www.linkedin.com/in/fernando-cordioli-garcia-5a773629b/

## Licença e crédito

Copyright (c) 2026 Fernando Cordioli Garcia. Os arquivos deste repositório estão sob a licença Creative Commons Atribuição 4.0 Internacional (CC BY 4.0), cujo texto integral está no arquivo `LICENSE`, salvo os dados de terceiros indicados em `THIRD_PARTY_NOTICES.md`, que seguem a licença da fonte. Qualquer pessoa pode copiar, distribuir e adaptar o material, inclusive para fim comercial, desde que dê o crédito ao autor, indique a licença e diga se fez alterações. Forma de crédito: "Fernando Cordioli Garcia, skill calculo-judicial-cordioli, licença CC BY 4.0", seguida do endereço https://github.com/fcg17955/skills-calculo-judicial-cordioli.

Os dados e as obras de terceiros, com a fonte, a licença e o endereço de cada um, estão em `THIRD_PARTY_NOTICES.md`.
