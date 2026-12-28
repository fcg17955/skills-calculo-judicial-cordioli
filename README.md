# Atualização de valores judiciais: conta e memorial de cálculo conferíveis

Esta skill é uma pasta de instruções e programas que ensina um assistente de inteligência artificial, como o Claude, a atualizar dívida judicial, a gerar o memorial de cálculo em Word e PDF e a conferir o documento pronto. Segue o formato aberto Agent Skills (https://agentskills.io/specification), de modo que serve ao Claude e aos demais assistentes que adotam o formato. Versão 1.0.1.

## Aviso de responsabilidade

A conta feita com esta skill não substitui a do juízo, a da contadoria judicial nem o trabalho de contador registrado, a quem a lei reserva o laudo e o parecer de assistente técnico (Decreto-Lei n.º 9.295/1946, art. 25, *c*). A skill também não é parecer jurídico, de modo que quem assina a conta responde por ela: lê o título inteiro, escolhe a leitura, confere cada parcela no documento dos autos e refaz ao menos uma delas na ferramenta do tribunal. O material é oferecido como está, sem garantia de que a norma lida continue em vigor.

## Órgãos que a skill atende, por ora

| Onde corre o processo | De onde saem os índices |
|---|---|
| Tribunal de Justiça de Santa Catarina — TJSC | planilha da Contadoria Judicial Estadual, baixada no mês |
| Tribunal de Justiça de São Paulo — TJSP | planilha cível e Tabela Prática, baixadas no mês |
| Tribunal de Justiça do Paraná — TJPR e Tribunal de Justiça do Rio Grande do Sul — TJRS | séries do Banco Central, na regra das câmaras e da Consolidação Normativa Judicial |
| Justiça Federal, contra devedor privado e contra a Fazenda Pública | Manual de Cálculos do Conselho da Justiça Federal, com as séries do Banco Central |
| Justiça do Trabalho, para o crédito já líquido | critério do Supremo Tribunal Federal — STF e do Tribunal Superior do Trabalho — TST, com as séries do Banco Central |

Os Tribunais de Justiça dos outros Estados e o do Distrito Federal ainda não são atendidos, porque cada um entra depois de a sua norma ser lida inteira e posta em ficha, pela ordem descrita no fim de `calculo-judicial-cordioli/references/tribunais.md`.

## O que fica de fora nos órgãos atendidos

- a Fazenda Pública na Justiça Estadual e na Justiça do Trabalho, e o pagamento parcial feito por ela, em qualquer foro;
- o precatório e a requisição de pequeno valor já expedidos;
- o crédito previdenciário e o tributário, os juros contratuais de banco e os alimentos;
- o título que fixa índice próprio de correção ao lado dos juros, no TJSC e no TJSP;
- a liquidação de verbas trabalhistas, que se faz no PJe-Calc, porque o programa só atualiza o crédito já líquido.

## O que ela faz

A skill parte do título executivo, e não da tabela: o critério que a sentença ou o acórdão fixou vence o índice do tribunal. O assistente transcreve esse critério, classifica cada verba conforme correção e juros corram juntos ou separados e escreve um arquivo com as datas e os valores, do qual três programas tiram a conta e os documentos:

- `calcular.py` calcula várias leituras do título (leitura é cada modo de aplicar à conta o critério de correção e de juros), que são as que o programa traz para cada órgão, e não todas as que a jurisprudência admite. Põe em destaque a adotada, soma honorários, custas e os encargos do art. 523 do Código de Processo Civil e abate os pagamentos primeiro nos juros vencidos e depois no principal, como manda o art. 354 do Código Civil, ao passo que o depósito feito em garantia do juízo só é abatido quando o dinheiro é entregue ao credor (Tema 677 do Superior Tribunal de Justiça — STJ);
- `gerar_memorial.py` grava o memorial, que vai aos autos, e a nota ao patrono, que é o advogado da parte. A nota não vai aos autos e mostra quanto daria cada leitura do título e cada outra forma de fazer a conta (a imputação do pagamento, a data em que o depósito abate, a contagem da correção), com o fundamento, a diferença em reais e o que falta conferir;
- `conferir_memorial.py` gera de novo o memorial e o compara com o documento pronto, texto a texto e célula a célula, soma de novo as tabelas e acusa citação sem referência, campo por completar e falta de assinatura. O que o advogado narra (a síntese do caso e a transcrição do critério) confere-se por leitura, com o título.

## O que foi conferido, e o que não foi

- **Contas de teste.** Dez contas inventadas acompanham a skill com os valores esperados: sete, uma por foro, cujas somas outro programa, escrito à parte, refez no centavo, e três de pagamento, que se conferem à mão.
- **Justiça do Trabalho.** Seis testes feitos no próprio PJe-Calc e publicados em 2022 pela Escola Judicial do Tribunal Regional do Trabalho — TRT da 12ª Região coincidem com o programa, com diferença de até três centavos em mil reais. Depois de 29/08/2024, o IPCA e a taxa legal das tabelas do sistema, publicadas em 11/12/2026, são os do Banco Central, salvo a taxa legal de abril de 2026 (0,895770% no sistema e 0,768672% no Banco Central). Falta comparar um relatório inteiro impresso pelo sistema.
- **Justiça Federal.** Os três exemplos do manual de dezembro de 2026 saem no centavo quando o programa faz os cortes de casas decimais que o manual faz, ao passo que, sem esses cortes, a diferença chega a 62 centavos em cinco mil reais. O índice das condenações da Fazenda Pública federal desde setembro de 2025 está em aberto no STF (Tema 1.484), de modo que a nota ao patrono mostra as quatro contas em disputa.
- **TJPR.** A correção em meses cheios, que é o padrão do programa, repete no centavo uma conta de contadoria judicial transcrita em acórdão (R$ 8.099,47 sobre R$ 5.670,00, em seis anos), ao passo que a contagem por dia, que o programa também oferece, dá 0,05% a mais nesse caso.
- **TJRS.** A contagem por dia repete no centavo três contas que a Desembargadora Maria Isabel de Azevedo Souza fez na ferramenta do tribunal e transcreveu em processos de 2020 e 2021, ao passo que outras duas contas dela não coincidiram com nenhum dos cinco índices testados, sem que as decisões digam qual foi usado. A ferramenta estava em manutenção em 26/12/2026, e essas contas, como a do TJPR, são anteriores à Lei n.º 14.905/2024.
- **Pagamentos e depósito.** Nenhum dos nove acórdãos do STJ sobre o art. 354 do Código Civil, lidos inteiros, decide se os juros de todas as parcelas vêm antes do principal da primeira, de modo que a nota ao patrono mostra as duas contas. Do Tema 677 foram lidos inteiros o acórdão, que negou a modulação dos efeitos, e os quatro acórdãos de embargos de declaração.
- **Revisão adversária.** Cada defeito que a revisão adversária achou antes da publicação, ao tentar fazer o programa errar, foi corrigido e virou teste permanente, descrito em `testes/LEIA.md`. No fim, seiscentas contas sorteadas em cinco foros, refeitas por programa escrito à parte, coincidiram com diferença de até dois centavos, salvo as dezoito que o programa recusa. A auditoria externa da versão 1.0.0, feita depois da publicação, levou às correções e aos avisos da versão 1.0.1, listados em `CHANGELOG.md`.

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

No aplicativo do Claude (claude.ai e aplicativo de computador), baixa-se, na página da versão mais recente, https://github.com/fcg17955/skills-calculo-judicial-cordioli/releases/latest, o arquivo `calculo-judicial-cordioli.zip`, já montado com a pasta e o `SKILL.md` dentro dela, e envia-se esse arquivo pela página de envio da conta, https://claude.ai/plugins/new/upload, com a execução de código ligada na conta. O passo a passo oficial está em https://support.claude.com/en/articles/12512180-using-skills-in-claude.

No Codex, da OpenAI, copia-se a pasta para `$HOME/.agents/skills`, que vale para todos os projetos do usuário, ou para a pasta `.agents/skills` do projeto (https://learn.chatgpt.com/docs/build-skills, página lida em 07/12/2026). Em outro assistente compatível com o formato Agent Skills, a pasta vai para o diretório de skills que ele indicar.

O aplicativo do Claude já traz o Python. Para rodar os programas no próprio computador, instala-se o Python 3.9 ou mais novo (https://www.python.org/downloads/), abre-se o terminal na pasta da skill e digitam-se os comandos abaixo, que instalam os pacotes openpyxl e python-docx e refazem as contas de teste, com os documentos:

```
python -m pip install -r requirements.txt
python testes/rodar_testes.py --memorial
```

O PDF sai pelo Word, no Windows, ou pelo LibreOffice (https://www.libreoffice.org/), em qualquer sistema, e a fonte dos documentos é a EB Garamond, livre (https://fonts.google.com/specimen/EB+Garamond), cuja falta o programa avisa. Os testes não usam a internet e ficam dentro da pasta da skill, para acompanharem a skill instalada sozinha, ao passo que a conta verdadeira baixa do Banco Central as tabelas mensais de índices, chamadas de séries. Se o assistente não alcançar esse endereço, o programa diz que arquivo baixar e onde pô-lo.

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

Fernando Cordioli Garcia é Bacharel em Direito pela Universidade do Planalto Catarinense — UNIPLAC (2003). É Especialista em Direito Material e Processual Civil pela Faculdade de Ciências Sociais de Florianópolis, do Complexo de Ensino Superior de Santa Catarina — CESUSC (2007), e em Direito e Gestão Judiciária para Magistrados pela Universidade Federal de Santa Catarina — UFSC (2008), em convênio com a Academia Judicial do Tribunal de Justiça de Santa Catarina — TJSC. Foi Advogado inscrito na OAB/SC de 2004 a 2007 e, depois, Juiz de Direito do TJSC, de 2007 a 2016, aposentado compulsoriamente. Pesquisa os Direitos Humanos dos magistrados, a Lei Orgânica da Magistratura Nacional — LOMAN e o Assédio Moral dentro das instituições. É autor também das skills de recurso extraordinário e de agravo em recurso extraordinário ao Supremo Tribunal Federal, publicadas em https://github.com/fcg17955/skills-recursos-stf-cordioli, e da skill de petição individual à Comissão Interamericana de Direitos Humanos, publicada em https://github.com/fcg17955/skills-direitos-humanos-cordioli.

Currículo Lattes: https://lattes.cnpq.br/9630173863817943

ORCID: https://orcid.org/0009-0005-8207-3581

LinkedIn: https://www.linkedin.com/in/fernando-cordioli-garcia-5a773629b/

## Licença e crédito

Copyright (c) 2026 Fernando Cordioli Garcia. Os arquivos deste repositório estão sob a licença Creative Commons Atribuição 4.0 Internacional (CC BY 4.0), cujo texto integral está no arquivo `LICENSE`, salvo os dados e as obras de terceiros, que seguem a licença da fonte e estão em `THIRD_PARTY_NOTICES.md`, com a fonte, a licença e o endereço de cada um. Qualquer pessoa pode copiar, distribuir e adaptar o material, inclusive para fim comercial, desde que dê o crédito ao autor, indique a licença e diga se fez alterações. Forma de crédito: "Fernando Cordioli Garcia, skill calculo-judicial-cordioli, licença CC BY 4.0", seguida do endereço https://github.com/fcg17955/skills-calculo-judicial-cordioli.
