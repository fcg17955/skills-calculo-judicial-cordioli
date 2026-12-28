#!/usr/bin/env python3
"""Atualiza condenação, dívida ou valor da causa pela ferramenta ou norma do tribunal do caso.

Uso: python calcular.py caso.json [--saida pasta] [--hoje AAAA-MM-DD]

O método está em SKILL.md e em references/; quem escolhe a leitura é quem redige, a partir do título, e o
patrono confere. O programa calcula todas as leituras que traz para o foro (LEITURAS, abaixo) e põe a adotada em destaque. Avisa também quando a
ficha do órgão foi lida há mais de seis meses (references/vigencia.json); --hoje troca a data usada nessa conta.

caso.json (campos do cálculo; os do memorial estão em references/memorial.md):
{
  "foro": "tjsc" | "tjsp" | "tjpr" | "tjrs" | "jf_civil" | "jf_fazenda" | "trabalho",
  "ajuizamento": "2021-01-05",       trabalho: data do ajuizamento; cada parcela leva a data do vencimento (época própria)
  "corte": "2026-11-30",             último dia do último mês com índice fechado
  "leitura": "...",                  chave da leitura adotada (lista em LEITURAS, por foro)
  "ferramenta": "planilha.xlsx",     tjsc e tjsp: planilha oficial do tribunal
  "pasta_series": "series",          séries do Banco Central (baixam-se se faltarem)
  "indice_deducao": "INPC",          tjsc: índice que a taxa legal deduz antes de 30/08/2024 (INPC, IPCA, IGP-M, IPCA-E)
  "indice_ate_2024": "IPCA",         tjrs e tjpr: índice da correção até 29/08/2024 que o título fixou (IPCA, IGP-M ou INPC); no tjpr,
                                     sem o campo, a média do INPC e do IGP-DI
  "indice_isolado": "ICGJ",          tjsc: índice da correção que corre sozinha
  "contagem": "meses_cheios",        tjpr: "meses_cheios" (padrão, o modo da contadoria) ou "por_dia"
  "imputacao": "art354",             pagamentos: "art354" (padrão) ou "parcela_a_parcela" (lista em IMPUTACOES)
  "verbas": [{"nome": "...", "parcelas": [{"data": "2015-01-01", "valor": 1.0}]
                             ou "mensal": {"inicio": "2015-01", "fim": "2020-12", "valor": 1.0, "dia": 1},
              "intimada_523": false,                   só com art523: a intimação para pagar não alcançou esta verba, que fica fora da base da multa
              "encargos_antes_do_vencimento": false,   só com várias parcelas e data fixa: diz se o encargo corre antes de a parcela vencer
              "inicio_juros": "parcela" | "AAAA-MM-DD" | "nenhum",
              "inicio_correcao": "parcela" | "AAAA-MM-DD" | "nenhum",
              "leitura": "..."       opcional: leitura própria desta verba
            }],
  "pagamentos": [{"data": "...", "valor": 1.0, "descricao": "...",
                  "garantia": true,                depósito em garantia do juízo ou por penhora (Tema 677 do STJ); em todo
                                                   depósito, escreve-se true ou false, conforme a petição que o acompanhou;
                  "entrega": "AAAA-MM-DD",         só abate na data em que o dinheiro foi entregue ao credor,
                  "valor_entregue": 1.0}],         pelo saldo da conta judicial levantado
  "fazenda_publica": true,           devedor Fazenda Pública: o programa recusa fora do foro jf_fazenda
  "honorarios": {"percentual": 15},
  "art523": {"multa": true, "honorarios": true,
             "vencimento": "AAAA-MM-DD"},          obrigatório: último dia do prazo de quinze dias; o que se pagou depois entra na base
  "natureza": "condenacao_em_geral" | "servidor_publico",     jf_fazenda: obrigatório
  "requisitorio_expedido": false,    jf_fazenda: obrigatório; depois da expedição, a conta é outra, e o programa a recusa
  "avisos_conferidos": "...",        o que se conferiu nos avisos que saem com código 3; sem isso, o memorial não se gera
  "custas": [{"data": "...", "valor": 1.0, "descricao": "..."}]
}
Saída: resultado.json. Código: 0 feito; 2 recusado; 3 feito com aviso que muda o uso do resultado.
"""
import argparse, bisect, calendar, datetime as dt, hashlib, json, math, os, re, sys, time, urllib.request

for s in (sys.stdout, sys.stderr):
    if hasattr(s, "reconfigure"):
        s.reconfigure(encoding="utf-8", errors="replace")

B = dt.date(2024, 8, 30)
CC02 = dt.date(2003, 1, 11)
UM = dt.timedelta(days=1)
SERIES = {"4390": "Selic acumulada no mês", "433": "IPCA", "7478": "IPCA-15", "188": "INPC", "190": "IGP-DI",
          "29543": "taxa legal", "432": "meta Selic", "7811": "TR", "189": "IGP-M"}
LEITURAS = {
    "tjsc": {
        "trecho_a_trecho": "Selic integral onde juros e correção correm juntos; Selic menos {ded} onde só correm juros; índice onde só corre correção; IPCA e taxa legal desde 30/08/2024",
        "selic_deduzida": "iCGJ desde o início da correção, com juros pela Selic menos {ded} até 29/08/2024 e taxa legal depois",
        "selic_integral": "Selic integral até 29/08/2024, sem índice de correção, e IPCA com taxa legal depois",
        "um_por_cento": "iCGJ com juros de 1% ao mês até 29/08/2024 e taxa legal depois",
        "um_por_cento_ate_o_corte": "iCGJ com juros de 1% ao mês em todo o período, como taxa que o título fixou"},
    "tjsp": {
        "cc02": "Tabela Prática com juros de 12% ao ano até 29/08/2024 e taxa legal depois (padrão da planilha do tribunal)",
        "um_por_cento_ate_o_corte": "Tabela Prática com juros de 12% ao ano em todo o período, como taxa que o título fixou",
        "selic_menos_correcao": "Tabela Prática com juros pela Selic menos a correção em todo o período",
        "selic_linearizada": "Selic simples desde o início dos juros até o corte, com Tabela Prática só antes dele"},
    "tjpr": {
        "um_por_cento": "média do INPC e do IGP-DI com juros de 1% ao mês até 29/08/2024; IPCA e taxa legal depois",
        "um_por_cento_ate_o_corte": "média do INPC e do IGP-DI até 29/08/2024 e IPCA depois, com juros de 1% ao mês em todo o período, como taxa que o título fixou",
        "tema1368": "média do INPC e do IGP-DI até o início dos juros; Selic integral, sem índice, até 29/08/2024 (onde só correm juros, Selic do mês menos a média do mesmo mês, nunca abaixo de zero); IPCA e taxa legal depois",
        "tema1368_selic_cheia": "média do INPC e do IGP-DI até o início dos juros; Selic integral, sem índice, até 29/08/2024, também onde só correm juros; IPCA e taxa legal depois"},
    "tjrs": {
        "um_por_cento": "{ind} com juros de 1% ao mês até 29/08/2024; IPCA e taxa legal depois",
        "um_por_cento_ate_o_corte": "{ind} até 29/08/2024 e IPCA depois, com juros de 1% ao mês em todo o período, como taxa que o título fixou",
        "tema1368": "{ind} até o início dos juros; Selic integral, sem índice, até 29/08/2024 (onde só correm juros, Selic do mês menos o índice do mesmo mês, nunca abaixo de zero); IPCA e taxa legal depois",
        "tema1368_selic_cheia": "{ind} até o início dos juros; Selic integral, sem índice, até 29/08/2024, também onde só correm juros; IPCA e taxa legal depois"},
    "trabalho": {
        "padrao": "IPCA-E e juros simples pela TR até a véspera do ajuizamento; Selic simples do ajuizamento a 29/08/2024; IPCA e taxa legal do Banco Central depois",
        "selic_composta": "IPCA-E e juros simples pela TR até a véspera do ajuizamento; Selic capitalizada mês a mês do ajuizamento a 29/08/2024; IPCA e taxa legal do Banco Central depois",
        "selic_menos_ipca": "IPCA-E e juros simples pela TR até a véspera do ajuizamento; Selic simples do ajuizamento a 29/08/2024; depois, IPCA e juros pela Selic do mês menos o IPCA do mesmo mês, nunca abaixo de zero",
        "trd_composta": "IPCA-E e juros pela TR, capitalizados, até a véspera do ajuizamento; Selic simples do ajuizamento a 29/08/2024; IPCA e taxa legal do Banco Central depois",
        "titulo_tr_1": "título transitado em julgado que fixou TR e juros de 1% ao mês desde o ajuizamento",
        "titulo_ipcae_1": "título transitado em julgado que fixou IPCA-E e juros de 1% ao mês desde o ajuizamento"},
    "jf_civil": {"manual": "Manual de Cálculos da Justiça Federal, itens 4.2.1.1 e 4.2.2, devedor que não é Fazenda Pública"},
    "jf_fazenda": {
        "manual": "Manual de Cálculos da Justiça Federal, itens 4.2.1.1 e 4.2.2: IPCA-E e taxa legal desde setembro de 2025",
        "selic_mantida": "Manual de Cálculos da Justiça Federal até agosto de 2025 (item 4.2) e, desde setembro, ainda a Selic",
        "poupanca_retomada": "Manual de Cálculos da Justiça Federal até agosto de 2025 (item 4.2) e, desde setembro, IPCA-E com juros da poupança",
        "ipca_2_ao_ano": "Manual de Cálculos da Justiça Federal até agosto de 2025 (item 4.2) e, desde setembro, IPCA com juros de 2% ao ano, limitados à Selic"},
}
IMPUTACOES = {
    "art354": "primeiro os juros vencidos de todas as parcelas, da mais antiga para a mais nova, e depois o principal, na mesma ordem (arts. 354 e 355 do Código Civil)",
    "parcela_a_parcela": "parcela por parcela, da mais antiga para a mais nova, e em cada uma primeiro os juros e depois o principal, como se cada parcela fosse dívida separada (art. 355 do Código Civil)"}
CONTAGENS = {
    "meses_cheios": "índice do mês inteiro, do mês do termo inicial ao mês anterior ao do termo final, como a contadoria do tribunal conta",
    "por_dia": "índice na proporção dos dias no primeiro e no último mês"}
T1368 = ("tema1368", "tema1368_selic_cheia")
CONTAGEM_PR = "meses_cheios"
DIAS_SP = False             # TJSP: True conta também os dias que a planilha do tribunal deixa de fora (só para o aviso)
SELIC_NA_BASE = False       # trabalho: True põe a Selic da fase judicial na base da taxa legal (só para o aviso)
avisos, graves = [], []


def recusar(m):
    print("RECUSADO: " + m, file=sys.stderr); sys.exit(2)


def avisar(m, grave=False):
    if m not in avisos:
        avisos.append(m)
        if grave:
            graves.append(m)


def data(s, campo):
    try:
        d = dt.date.fromisoformat(s)
    except (TypeError, ValueError):
        recusar(f'{campo}: "{s}" não é data no formato AAAA-MM-DD')
    if d.year < 1950:
        recusar(f'{campo}: o ano de "{s}" parece erro de digitação')
    return d


def positivo(x, campo):
    """Valor em reais: número finito e maior que zero. Pagamento negativo ou parcela negativa não existe nesta conta."""
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or x <= 0:
        recusar(f"{campo}: {x!r} não é valor em reais maior que zero")
    return float(x)


def impressao(cfg):
    """SHA-256 do que decide a conta, com o número do processo: o memorial só se gera do resultado desta mesma entrada."""
    c = {k: v for k, v in cfg.items() if k not in ("memorial", "avisos_conferidos")}
    c["processo"] = (cfg.get("memorial") or {}).get("processo")
    return hashlib.sha256(json.dumps(c, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def selo(res):
    """SHA-256 do próprio resultado: o memorial não se gera nem se confere sobre resultado.json alterado à mão."""
    r = {k: v for k, v in res.items() if k != "resultado_sha256"}
    return hashlib.sha256(json.dumps(r, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def brl(v):
    return f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def br(d):
    return d.strftime("%d/%m/%Y")


def prox(k, n=1):
    i = k[0] * 12 + k[1] - 1 + n
    return i // 12, i % 12 + 1


def faixa(a, b):
    while a <= b:
        yield a
        a = prox(a)


def ym(d):
    return d.year, d.month


def fracoes(d1, d2):
    for a, m in faixa(ym(d1), ym(d2)):
        n = calendar.monthrange(a, m)[1]
        yield (a, m), ((min(d2, dt.date(a, m, n)) - max(d1, dt.date(a, m, 1))).days + 1) / n


class Series:
    def __init__(self, pasta):
        self.pasta, self.c = pasta, {}

    def tab(self, cod):
        if cod not in self.c:
            arq = os.path.join(self.pasta, f"serie_{cod}.json")
            if not os.path.isfile(arq):
                os.makedirs(self.pasta, exist_ok=True)
                url = f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{cod}/dados?formato=json"
                blocos = [(a, a + 9) for a in range(1999, dt.date.today().year + 1, 10)] if cod == "432" else [None]        # série diária: o Banco Central entrega dez anos por vez
                d = []
                for bl in blocos:
                    u = url + (f"&dataInicial=01/01/{bl[0]}&dataFinal=31/12/{bl[1]}" if bl else "")
                    for tentativa in (1, 2, 3):
                        try:
                            d += json.load(urllib.request.urlopen(u, timeout=90)); break
                        except (OSError, ValueError) as e:
                            erro = e; time.sleep(3 * tentativa)
                    else:
                        e = erro
                        recusar(f"série {cod} ({SERIES[cod]}) não baixou de {u}: {e}. Sem acesso ao Banco Central, abra esse endereço em computador com internet, salve a resposta como serie_{cod}.json em {self.pasta} e rode de novo")
                if not d or not all(isinstance(i, dict) and "data" in i and "valor" in i for i in d):
                    recusar(f"série {cod} ({SERIES[cod]}): a resposta do Banco Central não veio na forma esperada; rode de novo mais tarde")
                with open(arq + ".parcial", "w", encoding="utf-8") as g:        # só vira a série depois de gravada inteira
                    json.dump(d, g)
                os.replace(arq + ".parcial", arq)
            d = json.load(open(arq, encoding="utf-8-sig"))
            if cod == "432":
                d = [i for i in d if i["data"].startswith("01/")]
            self.c[cod] = {(int(i["data"][6:10]), int(i["data"][3:5])): float(i["valor"]) for i in d}
        return self.c[cod]

    def v(self, cod, k):
        if cod == "media":                      # média aritmética do INPC e do IGP-DI (Decreto 1.544/1995)
            return (self.v("188", k) + self.v("190", k)) / 2
        t = self.tab(cod)
        if k not in t:
            recusar(f"a série {cod} ({SERIES[cod]}) não tem {k[1]:02d}/{k[0]}: apague serie_{cod}.json para baixar de novo ou recue o corte")
        return t[k]

    def prod(self, cod, a, b):
        f = 1.0
        for k in faixa(a, b):
            f *= 1 + self.v(cod, k) / 100
        return f

    def soma(self, cod, a, b):
        return sum(self.v(cod, k) for k in faixa(a, b))

    def rata(self, cod, d1, d2):
        f = 1.0
        for k, fr in (fracoes(d1, d2) if d1 <= d2 else ()):
            f *= 1 + self.v(cod, k) / 100 * fr
        return f

    def srata(self, cod, d1, d2):
        return sum(self.v(cod, k) * fr for k, fr in fracoes(d1, d2)) if d1 <= d2 else 0.0

    def poupanca(self, k):
        """Juros da poupança do mês: 0,5%, ou 70% da meta Selic mensalizada se ela for de até 8,5% ao ano."""
        meta = self.v("432", k)
        return 0.5 if k < (2012, 5) or meta > 8.5 else ((1 + 0.7 * meta / 100) ** (1 / 12) - 1) * 100


def vigencia(foro, hoje):
    """Data da leitura da norma do órgão e o que pode ter mudado; avisa quando a ficha passou do prazo."""
    arq = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "references", "vigencia.json")
    try:
        v = json.load(open(arq, encoding="utf-8"))
        lida = min(v["todos"]["lida_em"], v[foro]["lida_em"]); vigiar = v[foro]["vigiar"] + v["todos"]["vigiar"]
        velha = (hoje - dt.date.fromisoformat(lida)).days > v["prazo_dias"]
    except (OSError, KeyError, ValueError) as e:
        avisar(f"references/vigencia.json não foi lido ({type(e).__name__}): conferir à mão a data da ficha deste órgão", True)
        return None
    if velha:
        avisar(f"a ficha deste órgão foi lida em {br(dt.date.fromisoformat(lida))}, há mais de seis meses: reler a norma no texto oficial antes de usar a conta e atualizar a ficha e references/vigencia.json", True)
    return {"lida_em": lida, "vigiar": vigiar}


def planilha_abrir(caminho):
    try:
        import openpyxl
    except ImportError:
        recusar("falta o pacote openpyxl: python -m pip install -r requirements.txt")
    if not caminho or not os.path.isfile(caminho):
        recusar(f"planilha do tribunal não encontrada: {caminho}")
    return openpyxl.load_workbook(caminho, data_only=True, read_only=True)


class TJSC:
    """Planilha de atualização monetária simples da Contadoria do TJSC, lida pelos nomes das colunas (12/2026)."""
    def __init__(self, caminho):
        wb = planilha_abrir(caminho)
        if "FCM" not in wb.sheetnames:
            recusar("a planilha não tem a aba FCM: conferir se é a planilha simples da Contadoria do TJSC")
        it = wb["FCM"].iter_rows(values_only=True)
        h = [str(x).strip() if x is not None else "" for x in next(it)]
        datas = [i for i, x in enumerate(h) if x == "Data"]
        if len(datas) < 2 or "ICGJ" not in h or "0,5%|Selic menos INPC|Taxa legal" not in h:
            recusar("a planilha não tem as colunas esperadas (ICGJ; Selic menos INPC): baixe a versão atual ou, se a "
                    "Contadoria mudou os nomes, releia a aba FCM e atualize a classe TJSC")
        ic, ij = datas[0], datas[1]
        self.cm = {n: ([], []) for n in h[ic + 1:ij] if n}
        self.j = {n: ([], []) for n in h[ij + 1:ij + 14] if n}
        pc = [(h[i], i) for i in range(ic + 1, ij) if h[i]]
        pj = [(h[i], i) for i in range(ij + 1, ij + 14) if h[i]]
        for r in it:
            if isinstance(r[ic], dt.datetime):
                d = r[ic].date()
                for n, i in pc:
                    if isinstance(r[i], (int, float)):
                        self.cm[n][0].append(d); self.cm[n][1].append(float(r[i]))
            if isinstance(r[ij], (int, float)):
                d = dt.date(1899, 12, 30) + dt.timedelta(days=int(r[ij]))
                for n, i in pj:
                    if isinstance(r[i], (int, float)):
                        self.j[n][0].append(d); self.j[n][1].append(float(r[i]))
        self.ultima = max(self.cm["ICGJ"][0])

    @staticmethod
    def em(t, d, n):
        i = bisect.bisect_right(t[0], d) - 1
        if i < 0:
            recusar(f"a planilha não tem {n} em {br(d)}")
        return t[1][i]

    def f(self, ind, a, b):
        if ind not in self.cm:
            recusar(f'índice "{ind}" não está na planilha; há: {", ".join(self.cm)}')
        return self.em(self.cm[ind], b, ind) / self.em(self.cm[ind], a, ind) if a <= b else 1.0

    def p(self, col, a, b):
        if col not in self.j:
            recusar(f'coluna de juros "{col}" não está na planilha; há: {", ".join(self.j)}')
        return self.em(self.j[col], b, col) - self.em(self.j[col], a, col) if a <= b else 0.0


def um_por_cento(d1, d2):
    """Pontos de 1% ao mês de d1 a d2, com o mês incompleto na proporção dos dias."""
    return sum(fr for _, fr in fracoes(d1, d2)) if d1 <= d2 else 0.0


def conta_tjsc(pl, cfg, leit, valor, c0, j0, corte):
    ded = f"0,5%|Selic menos {cfg.get('indice_deducao', 'INPC')}|Taxa legal"
    iso = cfg.get("indice_isolado", "ICGJ")
    c = c0 if c0 and c0 <= corte else None
    j = j0 if j0 and j0 <= corte else None
    fim = min(corte, B)
    if leit in ("um_por_cento", "um_por_cento_ate_o_corte", "selic_deduzida"):
        f = pl.f("ICGJ", c, corte) if c else 1.0
        if leit == "um_por_cento_ate_o_corte":
            return f, um_por_cento(j + UM, corte) if j else 0.0        # como nas colunas da planilha, o dia do termo inicial não conta
        p = pl.p("0,5%|1%|Taxa legal" if leit == "um_por_cento" else ded, j, corte) if j else 0.0
        return f, p
    f, p = 1.0, 0.0
    if j and j < CC02 and c and c < CC02:
        # antes de 11/01/2003 a coluna Legais dá 0,5% ao mês, e a correção corre ao lado
        meio = max(c, min(j, corte))
        f *= (pl.f(iso, c, meio) if leit == "trecho_a_trecho" else pl.f("ICGJ", c, meio)) * pl.f("ICGJ", meio, min(CC02, corte))
    elif c:
        isolada_ate = min(j or corte, fim)
        if c < isolada_ate:
            f *= pl.f(iso if leit == "trecho_a_trecho" else "ICGJ", c, isolada_ate)
    if c and corte >= B:
        f *= pl.f("ICGJ", max(c, B), corte)
    if j:
        if leit == "selic_integral" or (c and c <= j):
            p = pl.p("Legais", j, corte)
        else:
            vira = min(c or corte, corte)
            p = pl.p(ded, j, vira) + (pl.p("Legais", vira, corte) if c else 0.0)
    return f, p


class TJSP:
    """Aba ÍNDICES da planilha cível do TJSP: Tabela Prática (coluna O), Selic menos correção acumulada (AJ),
    a do mês (AV) e Selic simples acumulada (D). As contas repetem as células C40 a N40 da aba CÁLCULO INICIAL."""
    def __init__(self, caminho):
        ws = planilha_abrir(caminho)["ÍNDICES"]
        linhas = list(ws.iter_rows(min_row=1, max_row=920, max_col=49, values_only=True))
        cab = linhas[2]
        alvo = {"tp": ("Tabela Prática TJSP - Lei 14.905/2024", 0), "selic": ("SELIC - CONDENAÇÕES", 0),
                "ac": ("Acumulado Selic menos correção: Tabela Prática TJSP - Lei 14.905/2024", 0),
                "mes": ("Tabela Prática TJSP - Lei 14.905/2024 - Selic menos correção", 0)}
        pos = {}
        for k, (nome, _) in alvo.items():
            q = [i for i, x in enumerate(cab) if str(x).strip() == nome]
            if not q:
                recusar(f'a planilha do TJSP não tem a coluna "{nome}": reler a aba ÍNDICES')
            pos[k] = q[0]
        self.t = {k: {} for k in alvo}
        for r in linhas[6:]:
            d = r[0]
            if isinstance(d, dt.datetime):
                for k, i in pos.items():
                    if isinstance(r[i], (int, float)):
                        self.t[k][ym(d)] = float(r[i])
        self.ultima = dt.date(*max(self.t["ac"]), 1)

    def v(self, k, d):
        if ym(d) not in self.t[k]:
            recusar(f"a planilha do TJSP não tem o índice de {d.month:02d}/{d.year}")
        return self.t[k][ym(d)]


def dias360(a, b):
    """DAYS360 do Excel, método americano."""
    d1, d2 = a.day, b.day
    fim_fev = a.month == 2 and a.day == calendar.monthrange(a.year, 2)[1]
    if fim_fev:
        d1 = 30
    if d1 == 31:
        d1 = 30
    if d2 == 31 and d1 == 30:
        d2 = 30
    elif d2 == 31:
        d2 = 1; b = b + UM
    return (b.year - a.year) * 360 + (b.month - a.month) * 30 + d2 - d1


def conta_tjsp(pl, leit, c0, j0, corte):
    c = c0 if c0 and c0 <= corte else None
    j = j0 if j0 and j0 <= corte else None
    if leit == "selic_linearizada":
        if c and j and j < c:
            # a célula L40 da planilha soma aqui a Selic cheia e, de novo, a Selic menos correção do trecho anterior
            avisar("Selic linearizada com juros anteriores à correção: a planilha do TJSP conta duas vezes o trecho anterior; o programa usa Selic menos correção até o início da correção e Selic cheia depois, e o valor não coincide com o da planilha")
            return 1.0, max(0.0, pl.v("ac", c) - pl.v("ac", j)) + max(0.0, pl.v("selic", corte) - pl.v("selic", c)) * 100
        f = pl.v("tp", j if j else corte) / pl.v("tp", c) if c and (not j or c <= j) else 1.0
        return f, (max(0.0, pl.v("selic", corte) - pl.v("selic", j)) * 100 if j else 0.0)
    f = pl.v("tp", corte) / pl.v("tp", c) if c else 1.0
    if not j:
        return f, 0.0
    p = 0.0
    if leit == "um_por_cento_ate_o_corte":
        return f, max(12 / 360 * dias360(j, corte), 0)
    if leit == "cc02":
        p18, p19 = dt.date(2003, 1, 10), dt.date(2024, 8, 29)
        p += 6 / 360 * max(dias360(j, min(corte, p18)), 0) + max(12 / 360 * dias360(max(j, p18), min(corte, p19)), 0)
        base = max(p19, j)
    else:
        base = j
    def resto(d):
        # a célula R40 da planilha dá zero antes de 30/08/2024: ficam sem juros os dias que faltavam no mês do começo deles
        n = calendar.monthrange(d.year, d.month)[1]
        return (n - d.day + 1) / n * pl.v("mes", d) if d >= B else 0.0
    if DIAS_SP and j < B <= corte:
        d = B if leit == "cc02" else j; n = calendar.monthrange(d.year, d.month)[1]
        p += (n - d.day + 1) / n * pl.t["mes"].get(ym(d), 0.0)
    p += max(resto(j) - resto(corte) + pl.v("ac", corte) - pl.v("ac", base), 0.0)
    return f, p


INDICE_RS = None            # TJRS e TJPR: índice da correção até 29/08/2024; sem ele, IPCA no TJRS e a média no TJPR


def corrige(se, ind, d1, d2, cheios):
    """Fator de correção de d1 a d2. Por dia, rateia o primeiro e o último mês; em meses cheios, aplica o índice
    inteiro do mês de d1 ao mês anterior ao do dia seguinte a d2, que é o modo da contadoria do TJPR."""
    if d1 > d2:
        return 1.0
    if not cheios:
        return se.rata(ind, d1, d2)
    a, b = ym(d1), prox(ym(d2 + UM), -1)
    return se.prod(ind, a, b) if a <= b else 1.0


def conta_civil(se, foro, leit, c0, j0, corte):
    """TJPR e TJRS: séries do Banco Central. No TJRS, por dia (art. 508 da Consolidação Normativa Judicial); no TJPR,
    a correção conta meses cheios ou dias, conforme "contagem"; os juros contam-se por dia nos dois."""
    cheios = foro == "tjpr" and CONTAGEM_PR == "meses_cheios"
    ind = {"media": "media", "IPCA": "433", "IGP-M": "189", "INPC": "188"}[INDICE_RS or ("media" if foro == "tjpr" else "IPCA")]
    media = lambda k: (se.v("188", k) + se.v("190", k)) / 2
    c = c0 if c0 and c0 <= corte else None
    j = j0 if j0 and j0 <= corte else None
    f, p, ate = 1.0, 0.0, min(corte, B - UM)
    if c:
        if c < B:
            fim = min(ate, max(j, CC02) - UM) if leit in T1368 and j else ate        # antes de 11/01/2003 a taxa é de 0,5%, e a correção corre ao lado
            f *= corrige(se, ind, c, fim, cheios)
        f *= corrige(se, "433", max(c, B), corte, cheios)
    if j:
        if j < CC02 and leit == "um_por_cento_ate_o_corte":
            p += um_por_cento(j, min(ate, CC02 - UM))
        elif j < CC02:
            p += sum(0.5 * fr for _, fr in fracoes(j, min(ate, CC02 - UM)))
        a = max(j, CC02)
        if a <= ate:
            if leit not in T1368:
                p += sum(fr for _, fr in fracoes(a, ate))
            else:
                meio = min(ate, c - UM) if c else ate       # até aqui só correm juros: a Selic entra sem a inflação
                if leit == "tema1368_selic_cheia":
                    meio = a - UM
                if meio >= a:
                    avisar("na leitura do Tema 1.368 com dedução, nos trechos em que só correm juros antes de 30/08/2024, abate-se da Selic o índice do tribunal no mesmo mês, com piso zero; é o modo do TJSC, usado por falta de regra local conhecida, e a leitura da Selic inteira está na mesma tabela")
                    p += sum(max(0.0, se.v("4390", k) - max(0.0, media(k) if ind == "media" else se.v(ind, k))) * fr for k, fr in fracoes(a, meio))
                p += se.srata("4390", max(a, meio + UM), ate) if max(a, meio + UM) <= ate else 0.0
        p += um_por_cento(max(j, B), corte) if leit == "um_por_cento_ate_o_corte" else se.srata("29543", max(j, B), corte)
    return f, p


def conta_jf(se, foro, valor, c0, j0, corte, leit="manual", servidor=False):
    """Manual de Cálculos da Justiça Federal: o percentual do mês aplica-se no mês seguinte. Devolve (corrigido, juros em R$, pontos)."""
    c, j, d = ym(c0) if c0 else None, ym(j0) if j0 else None, ym(corte)
    ult = prox(d, -1)
    if d < (2024, 9) and foro == "jf_fazenda":
        recusar("Justiça Federal, devedor Fazenda Pública: o programa cobre data-base a partir de setembro de 2024")
    if (c and c < (2001, 1)) or (j and j < (2003, 1)):
        recusar("Justiça Federal: antes de 2001 (correção) ou de 2003 (juros) usa-se a tabela do manual, que o programa não traz")
    if foro == "jf_civil":
        f, p = 1.0, 0.0
        if d < (2024, 9):                       # data de pagamento antiga: Selic até o mês anterior e 1% no mês do pagamento
            if c:
                f = se.prod("7478", c, min(j, ult) if j else ult)
            if j and j < d:
                p = se.soma("4390", prox(j), ult) + 1.0
            return valor * f, valor * f * p / 100, p
        if c and j and j < (2024, 8):           # correção até o início dos juros; a Selic toma o lugar dela até agosto de 2024
            f = se.prod("7478", c, j) * se.prod("7478", max(c, (2024, 8)), ult)
        elif c:
            f = se.prod("7478", c, ult)
        if j:
            p = se.soma("4390", prox(j), (2024, 8)) + se.soma("29543", max(j, (2024, 8)), ult)
        vc = valor * f
        return vc, vc * p / 100, p
    # Fazenda Pública, antes da expedição do requisitório
    vc, jur = valor, 0.0
    ini = c or j or d
    if ini < (2021, 12):
        if c and j and j < (2009, 6) and not servidor:      # a Selic, de 2003 a junho de 2009, toma o lugar do IPCA-E (item 4.2.1.1, nota 2)
            vc *= se.prod("7478", c, j) * se.prod("7478", max(c, (2009, 6)), (2021, 11))
        elif c:
            vc *= se.prod("7478", c, (2021, 11))
        if j and j < (2021, 12):
            k0, p1 = prox(j), 0.0
            if j < (2009, 7):
                ate = (2009, 6)                 # crédito de servidor: 0,5% ao mês até junho de 2009 (item 4.2.2, nota 3)
                p1 += 0.5 * len(list(faixa(k0, ate))) if servidor else se.soma("4390", k0, ate); k0 = (2009, 7)
            p1 += sum(se.poupanca(prox(k, -1)) for k in faixa(k0, (2021, 12)))
            jur = vc * p1 / 100
        base = (2021, 12)
    else:
        base = ini
    fim_selic = ult if leit == "selic_mantida" else min(ult, (2025, 8))
    s = se.soma("4390", base, fim_selic) if base <= fim_selic else 0.0
    if s:
        jur += (vc + jur) * s / 100
    if ult >= (2025, 9) and leit != "selic_mantida":
        a = max(base, (2025, 9))
        if leit == "ipca_2_ao_ano":             # tese da Fazenda no Tema 1.484: regra da Emenda n.º 136/2025, com o teto da Selic
            g, n = se.prod("433", a, ult), len(list(faixa(max(a, j), ult))) if j else 0
            pela_emenda = (vc + jur) * g + vc * g * n / 6 / 100
            pela_selic = (vc + jur) * (1 + se.soma("4390", a, ult) / 100)
            if pela_emenda > pela_selic:
                jur = pela_selic - vc
            else:
                vc *= g; jur = pela_emenda - vc
        else:
            g = se.prod("7478", a, ult)
            vc, jur = vc * g, jur * g
            if j:
                k0 = max(a, j)
                jur += vc * (sum(se.poupanca(k) for k in faixa(k0, ult)) if leit == "poupanca_retomada" else se.soma("29543", k0, ult)) / 100
    return vc, jur, jur / vc * 100 if vc else 0.0


def conta_trabalho(se, leit, d, aj, corte):
    """Crédito trabalhista de devedor privado: ADC 58 e 59 do STF e SBDI-1 do TST, E-ED-RR-713-03.2010.5.04.0029.
    Devolve (fator de correção, pontos de juros). O dia do ajuizamento já pertence à fase judicial."""
    if d > corte:
        return 1.0, 0.0
    if d.year < 2001:
        recusar("trabalho: parcela anterior a 2001 pede o IPCA-E acumulado de 2000 e índices antigos, que o programa não traz")
    if leit in ("titulo_tr_1", "titulo_ipcae_1"):
        f = se.rata("7811" if leit == "titulo_tr_1" else "7478", d, corte)
        return f, sum(fr for _, fr in fracoes(max(d, aj), corte)) if max(d, aj) <= corte else 0.0
    f, p, vesp = 1.0, 0.0, min(aj - UM, corte)
    if d <= vesp:                                   # fase anterior ao ajuizamento
        f *= se.rata("7478", d, vesp)
        p += (se.rata("7811", d, vesp) - 1) * 100 if leit == "trd_composta" else se.srata("7811", d, vesp)
    ini = max(d, aj)                                # fase judicial
    fim2 = min(corte, B - UM)
    if ini <= fim2:
        s = (se.rata("4390", ini, fim2) - 1) * 100 if leit == "selic_composta" else se.srata("4390", ini, fim2)
        if SELIC_NA_BASE and corte >= B:            # a Selic vira correção, e os juros pela TR ficam no valor que tinham
            f *= 1 + s / 100; p /= 1 + s / 100
        else:
            p += s
    ini3 = max(ini, B)
    if ini3 <= corte:
        f *= se.rata("433", ini3, corte)
        if leit == "selic_menos_ipca":
            p += sum(max(0.0, se.v("4390", k) - se.v("433", k)) * fr for k, fr in fracoes(ini3, corte))
        else:
            p += se.srata("29543", ini3, corte)
    return f, p


def parcelas(v):
    nome = v.get("nome")
    if "parcelas" in v:
        return [(data(p["data"], nome), positivo(p["valor"], f"{nome}, parcela de {p['data']}")) for p in v["parcelas"]]
    if "mensal" in v:
        m = v["mensal"]
        a, b = (tuple(map(int, m[k].split("-"))) for k in ("inicio", "fim"))
        return [(dt.date(k[0], k[1], min(int(m.get("dia", 1)), calendar.monthrange(*k)[1])), positivo(m["valor"], nome)) for k in faixa(a, b)]
    recusar(f'verba "{nome}" sem "parcelas" nem "mensal"')


def marcos(foro, v, d):
    """Devolve (início da correção, início dos juros) da parcela que vence em d, como caso.json manda; a combinação que
    o programa não sabe calcular é recusada, e nunca trocada por outra em silêncio."""
    nome, saida = v["nome"], []
    varias = "mensal" in v or len(v.get("parcelas", [])) > 1
    for campo in ("inicio_correcao", "inicio_juros"):
        x = v.get(campo)
        if foro == "trabalho":
            if x not in (None, "parcela"):
                recusar(f'{nome}: na Justiça do Trabalho, a correção e os juros saem do vencimento de cada parcela e do ajuizamento, e o programa não aplica "{campo}": "{x}"; retire o campo ou faça a conta no PJe-Calc')
            saida.append(d); continue
        if x is None:
            recusar(f'{nome}: falta "{campo}" ("parcela", data ou "nenhum"); o termo inicial sai do título, e não do programa')
        m = d if x == "parcela" else None if x == "nenhum" else data(x, campo)
        if m and m < d and varias:
            antes = v.get("encargos_antes_do_vencimento")
            if antes is None and "mensal" not in v:
                recusar(f'{nome}: "{campo}" é {br(m)}, anterior ao vencimento da parcela de {br(d)}; escreva em "encargos_antes_do_vencimento" se o encargo corre antes de a parcela vencer (true, como no dano moral de várias vítimas) ou só desde o vencimento de cada uma (false, como na prestação sucessiva)')
            if not antes:
                m = d
                avisar(f'{nome}: nas parcelas vencidas depois de {br(data(x, campo))}, {"a correção corre" if campo == "inicio_correcao" else "os juros correm"} do vencimento de cada uma, porque não há mora antes dele')
        saida.append(m)
    c, j = saida
    if foro == "jf_fazenda":
        if c is None or j is None:
            recusar(f'{nome}: na conta contra a Fazenda Pública, a Selic e o regime posterior reúnem correção e juros, de modo que o programa não exclui um deles ("nenhum")')
        if j < c:
            recusar(f"{nome}: os juros começam em {br(j)}, antes da correção ({br(c)}); o manual não traz exemplo dessa conta contra a Fazenda Pública, e o programa não a faz. Se a parcela só venceu depois da citação, o início dos juros dela é \"parcela\"")
    if foro == "jf_civil" and c and j and ym(j) < ym(c) and j < B:
        avisar(f"{nome}: os juros começam em {br(j)}, antes da correção; pela letra do manual, corre a Selic inteira nesse trecho, embora ela contenha inflação, e o devedor pode pedir a dedução")
    return c, j


class Conta:
    def __init__(self, cfg, base):
        self.cfg, self.foro = cfg, cfg["foro"]
        cam = lambda x: x if not x or os.path.isabs(x) else os.path.join(base, x)
        self.se = Series(cam(cfg.get("pasta_series", "series")))
        self.aj = data(cfg.get("ajuizamento"), "ajuizamento") if self.foro == "trabalho" else None
        self.pl = TJSC(cam(cfg.get("ferramenta"))) if self.foro == "tjsc" else TJSP(cam(cfg.get("ferramenta"))) if self.foro == "tjsp" else None

    def __call__(self, leit, valor, c0, j0, corte):
        """Devolve (corrigido, juros em R$, pontos)."""
        if self.foro.startswith("jf"):
            vc, ju, p = conta_jf(self.se, self.foro, valor, c0, j0, corte, leit, self.cfg.get("natureza") == "servidor_publico")
            return (vc, ju, p) if vc >= valor else (valor, valor * p / 100, p)        # o corrigido não fica abaixo do nominal (item 4.1.2.2)
        if self.foro == "tjsc":
            f, p = conta_tjsc(self.pl, self.cfg, leit, valor, c0, j0, corte)
        elif self.foro == "tjsp":
            f, p = conta_tjsp(self.pl, leit, c0, j0, corte)
        elif self.foro == "trabalho":
            f, p = conta_trabalho(self.se, leit, c0, self.aj, corte)
        else:
            f, p = conta_civil(self.se, self.foro, leit, c0, j0, corte)
        if self.foro == "trabalho":
            if f < 1:
                avisar("há parcela trabalhista cujo valor corrigido ficou abaixo do original, por deflação: o Tema 678 do STJ preserva o valor nominal do título judicial, mas não rege a Justiça do Trabalho; conferir o critério do juízo e a opção do PJe-Calc")
        else:
            f = max(f, 1.0)                     # a deflação entra na conta, preservado o valor nominal (Tema 678 do STJ; no TJSC, célula H28)
        return valor * f, valor * f * p / 100, p


def conferencia_tjsc(se, leit, ded, valor, c0, j0, corte, iso="ICGJ"):
    """Refaz a conta do TJSC só com séries do Banco Central, para achar coluna ou data errada."""
    cod = {"INPC": "188", "IPCA": "433"}.get(ded)
    if not cod or iso != "ICGJ" or (c0 and c0 < CC02) or (j0 and j0 < CC02) or corte < B:
        return None
    def dedu(a, b):
        return sum(max(0.0, se.v("4390", k) - max(0.0, se.v(cod, k))) * fr for k, fr in fracoes(a, b)) if a <= b else 0.0
    ate = B - UM
    f = se.rata("433", max(c0, B), corte) if c0 and c0 <= corte else 1.0
    p = (um_por_cento(max(j0, B), corte) if leit == "um_por_cento_ate_o_corte" else se.srata("29543", max(j0, B), corte)) if j0 and j0 <= corte else 0.0
    leit = "um_por_cento" if leit == "um_por_cento_ate_o_corte" else leit
    if c0 and c0 < B and (leit in ("um_por_cento", "selic_deduzida") or not j0 or c0 < j0):
        f *= se.rata("188", c0, ate if leit in ("um_por_cento", "selic_deduzida") or not j0 else min(j0 - UM, ate))
    if j0 and j0 < B:
        if leit == "um_por_cento":
            p += sum(fr for _, fr in fracoes(j0, ate))
        elif leit == "selic_deduzida":
            p += dedu(j0, ate)
        elif leit == "selic_integral" or (c0 and c0 <= j0):
            p += se.srata("4390", j0, ate)
        else:
            v = min(c0 or B, B)
            p += dedu(j0, v - UM) + (se.srata("4390", v, ate) if v < B else 0.0)
    return valor * f * (1 + p / 100)


def pagamentos_do_caso(cfg):
    """Devolve (pagamentos que abatem, os mesmos na data do depósito, há depósito em garantia). O depósito feito em
    garantia do juízo ou por penhora só abate quando o dinheiro é entregue ao credor, pelo saldo da conta judicial
    (Tema 677 do STJ, tese revista em 2022); o pagamento comum abate na própria data."""
    efetivos, no_deposito, ha = [], [], False
    for p in cfg.get("pagamentos") or []:
        d, desc = data(p["data"], "pagamento"), p.get("descricao", "pagamento")
        v = positivo(p["valor"], f"pagamento de {br(d)}")
        if not isinstance(p.get("garantia"), bool):
            recusar(f'pagamento de {br(d)} ("{desc}"): falta dizer em "garantia" se foi depósito em garantia do juízo ou veio de penhora (true) ou se foi feito para pagar, com o dinheiro à disposição do credor (false); a resposta está na petição ou no recibo e muda a conta (Tema 677 do STJ)')
        if not p.get("garantia"):
            efetivos.append((d, v, desc, False)); no_deposito.append((d, v, desc, False)); continue
        ha = True
        no_deposito.append((d, v, desc, True))
        if not p.get("entrega"):
            avisar(f"o depósito de {br(d)}, feito em garantia do juízo ou por penhora, ainda não foi entregue ao credor e por isso não abate a dívida nesta conta: os encargos da mora correm até a entrega, quando se deduz do devido o saldo da conta judicial (Tema 677 do STJ)")
            continue
        e = data(p["entrega"], "entrega")
        if e < d:
            recusar(f"depósito de {br(d)}: a entrega ao credor ({br(e)}) não pode ser anterior ao depósito")
        if p.get("valor_entregue") is None:
            recusar(f'depósito de {br(d)}, entregue ao credor em {br(e)}: falta em "valor_entregue" o saldo da conta judicial levantado, que está no alvará ou no extrato; sem ele, não há saldo da dívida a apresentar (Tema 677 do STJ)')
        efetivos.append((e, positivo(p["valor_entregue"], f"valor entregue em {br(e)}"), f"{desc} (depósito de {br(d)}, entregue ao credor em {br(e)})", True))
    return sorted(efetivos, key=lambda x: x[0]), sorted(no_deposito, key=lambda x: x[0]), ha


def capitaliza(leit, pagos, aj):
    """Leituras trabalhistas com capitalização: não há conta de pagamento feito enquanto os juros se capitalizam."""
    return any(leit == "trd_composta" and d < aj or leit == "selic_composta" and aj <= d < B for d, *_ in pagos)


def corrige_custas(ct, foro, d, ate, leit="manual"):
    """Fator de correção das custas, sem juros, de d até a data dada. Contra a Fazenda Pública, o índice de dezembro de 2021
    a agosto de 2025 é a Selic (Manual de Cálculos da Justiça Federal, itens 4.1.5 e 4.2.1.1)."""
    if d >= ate:
        return 1.0
    if foro == "jf_fazenda":
        return sum(ct(leit, 1.0, d, None, ate)[:2])
    return ct("um_por_cento" if foro in ("tjsc", "tjpr", "tjrs") else "cc02" if foro == "tjsp" else "manual", 1.0, d, None, ate)[0]


def imputar(ct, foro, cfg, pagos, corte, modo, prazo=None):
    """Abate os pagamentos e devolve (histórico, saldo da condenação no corte, linhas do saldo, honorários já pagos, no valor do corte, com a fração por pagar de cada custa). Em "art354", cada pagamento quita primeiro os juros
    vencidos de todas as parcelas, da mais antiga para a mais nova, e só depois o principal, na mesma ordem; em
    "parcela_a_parcela", quita juros e principal de uma parcela antes de passar à seguinte. Entre parcelas vencidas no
    mesmo dia, vem primeiro a mais onerosa, isto é, a que mais cresceria até o corte (art. 355 do Código Civil).

    O pagamento não muda o índice nem a taxa que correm sobre o que restou: o principal que sobra cresce pela razão entre
    o fator de correção acumulado até o corte e o acumulado até o pagamento, e rende os pontos de juros que a conta sem
    pagamento soma entre as duas datas. Os juros que o pagamento não alcançou acompanham a correção e não rendem juros.
    prazo é o fim do prazo do art. 523 do CPC: o que venceu depois dele não estava na intimação e não entra na base dos encargos.
    Assim, um pagamento de um centavo muda o saldo em um centavo, com os encargos dele."""
    abertas = []
    for v in cfg["verbas"]:
        for d, valor in parcelas(v):
            c, j = marcos(foro, v, d)
            abertas.append({"d0": d, "leit": v.get("leitura", cfg["leitura"]), "v": valor, "v0": valor, "hon": 1.0, "in": v.get("intimada_523") is not False, "c": c, "j": j, "res": 0.0, "f": 1.0, "p": 0.0})
    abertas.sort(key=lambda a: a["d0"])
    pc = (cfg.get("honorarios") or {}).get("percentual", 0)
    custas = sorted(({"d": data(q["data"], "custas"), "v": q["valor"], "resta": 1.0, "n": n} for n, q in enumerate(cfg.get("custas") or [])), key=lambda q: q["d"])

    def acumulado(a, d, fim=False):
        if d <= a["d0"] and not fim:                # paga no dia do vencimento, a parcela não tem encargo; no corte (fim), conta-se como na tabela da verba
            if foro == "trabalho":
                return 1.0, 0.0
            f, _, p = ct(a["leit"], 1.0, a["c"] if a["c"] and a["c"] < d else None, a["j"] if a["j"] and a["j"] < d else None, d)
            return f, p
        f, _, p = ct(a["leit"], 1.0, a["c"], a["j"], d)
        return f, p

    def cheia(a, d, fim=False):
        f, p = acumulado(a, d, fim)
        return a["v0"] * f * (1 + p / 100)

    def estado(a, d, fim=False):
        f, p = acumulado(a, d, fim)
        vc = a["v"] * f / a["f"]
        return vc, vc * (p - a["p"]) / 100, a["res"] * f / a["f"], f, p

    hist = []
    for d, valor, desc, garantia in pagos:
        falta = valor
        if foro == "tjsc" and d > ct.pl.ultima:
            recusar("pagamento depois do último índice da planilha")
        vencidas = [a for a in abertas if a["d0"] <= d]
        if len({a["d0"] for a in vencidas}) < len(vencidas):
            for a in vencidas:
                (f0, p0), (f1, p1) = acumulado(a, d), acumulado(a, corte, True)
                a["cresce"] = round(f1 / f0 * (1 + (p1 - p0) / 100), 9)
            vencidas.sort(key=lambda a: (a["d0"], -a["cresce"]))
        est = [estado(a, d) for a in vencidas]
        devido = sum(vc + ju + rs for vc, ju, rs, _, _ in est)
        seg = d + UM if foro in ("tjpr", "tjrs", "trabalho") else d        # nas contas por dia, o dia do pagamento já entrou no abatimento
        qs, rs = [0.0] * len(est), [0.0] * len(est)
        if modo == "art354":
            for i, (vc, ju, re_, _, _) in enumerate(est):
                qs[i] = min(falta, ju + re_); falta -= qs[i]
            for i, (vc, *_) in enumerate(est):
                rs[i] = min(falta, vc); falta -= rs[i]
        else:
            for i, (vc, ju, re_, _, _) in enumerate(est):
                qs[i] = min(falta, ju + re_); falta -= qs[i]
                rs[i] = min(falta, vc); falta -= rs[i]
        for a, (vc, ju, re_, f, p), q, r in zip(vencidas, est, qs, rs):
            if q + r > 0:                           # parcela que o pagamento não alcançou segue como estava
                a.update(v=vc - r, res=ju + re_ - q, f=f, p=p, desde=seg)
        hist.append({"data": d.isoformat(), "valor": valor, "descricao": desc, "garantia": garantia, "devido_na_data": round(devido, 2),
                     "juros": round(sum(qs), 2), "principal": round(round(valor - max(falta, 0.0), 2) - round(sum(qs), 2), 2), "saldo": round(max(devido - valor, 0), 2)})
        # o que passa da condenação abate as custas e, depois, os honorários de sucumbência, como estavam na data do pagamento
        sobra, ac = falta, {"custas": 0.0, "honorarios": 0.0}
        dentro = lambda quando: prazo is None or quando <= prazo
        na_base = sum(q + r for a, q, r in zip(vencidas, qs, rs) if dentro(a["d0"]) and a["in"])
        for q in custas:
            if q["d"] <= d and q["resta"] > 0 and sobra > 0:
                deve = q["v"] * corrige_custas(ct, foro, q["d"], d) * q["resta"]
                pg = min(sobra, deve); sobra -= pg; ac["custas"] += pg; q["resta"] *= 1 - pg / deve; na_base += pg if dentro(q["d"]) else 0
        if pc and sobra > 0:                    # só os honorários das parcelas já vencidas; os das que vencem depois continuam devidos
            deve = sum(cheia(a, d) * a["hon"] for a in vencidas) * pc / 100
            if deve > 0:
                pg = min(sobra, deve); sobra -= pg; ac["honorarios"] += pg
                na_base += pg * sum(cheia(a, d) * a["hon"] for a in vencidas if dentro(a["d0"]) and a["in"]) * pc / 100 / deve
                for a in vencidas:
                    a["hon"] *= 1 - pg / deve
        hist[-1].update({k: round(v, 2) for k, v in ac.items()}); hist[-1]["aproveitado"] = round(valor - max(sobra, 0.0), 2)
        hist[-1]["na_base_523"] = round(na_base, 2)
        hist[-1]["sobra"] = round(max(sobra, 0.0), 2)
    linhas = []
    for a in abertas:
        vc, ju, re_, f, p = estado(a, corte, True)
        if vc + ju + re_ >= 0.005:
            linhas.append({"data": a["d0"].isoformat(), "principal": round(a["v"], 2), "desde": a["desde"].isoformat() if a.get("desde") else None,
                           "corrigido": round(vc, 2), "juros": round(round(vc + ju + re_, 2) - round(vc, 2), 2), "total": round(vc + ju + re_, 2),
                           "fator": round(f / a["f"], 6), "pontos": round(p - a["p"], 4), "juros_que_restaram": round(re_, 2)})
    restos = {"honorarios": sum(cheia(a, corte, True) * (1 - a["hon"]) for a in abertas) * pc / 100, "custas": [q["resta"] for q in sorted(custas, key=lambda q: q["n"])],
              "depois_do_prazo": 0.0 if prazo is None else sum(round(sum(estado(a, corte, True)[:3]), 2) + cheia(a, corte, True) * a["hon"] * pc / 100 for a in abertas if a["d0"] > prazo or not a["in"])}
    return hist, round(sum(l["total"] for l in linhas), 2), linhas, restos


def sem_repeticao(pares):
    """JSON com a mesma chave escrita duas vezes: o Python ficaria com a última e perderia a outra."""
    ch = [k for k, _ in pares]
    if len(set(ch)) < len(ch):
        recusar(f'caso.json: o campo "{next(k for k in ch if ch.count(k) > 1)}" está escrito duas vezes no mesmo lugar')
    return dict(pares)


CAMPOS = {
    "caso.json": {"foro", "ajuizamento", "corte", "leitura", "ferramenta", "pasta_series", "indice_deducao", "indice_ate_2024", "indice_isolado", "contagem", "imputacao", "verbas",
                  "pagamentos", "fazenda_publica", "honorarios", "art523", "natureza", "requisitorio_expedido", "avisos_conferidos", "custas", "memorial"},
    "verbas": {"nome", "parcelas", "mensal", "inicio_juros", "inicio_correcao", "leitura", "encargos_antes_do_vencimento", "intimada_523"},
    "parcelas": {"data", "valor", "descricao"}, "mensal": {"inicio", "fim", "valor", "dia"},
    "pagamentos": {"data", "valor", "descricao", "garantia", "entrega", "valor_entregue"},
    "honorarios": {"percentual"}, "art523": {"multa", "honorarios", "vencimento"}, "custas": {"data", "valor", "descricao"}}
LOGICOS = {"garantia", "multa", "fazenda_publica", "requisitorio_expedido", "encargos_antes_do_vencimento", "intimada_523"}


def conferir_campos(cfg):
    """Campo desconhecido, faltante ou de tipo errado é recusado: ignorá-lo mudaria a conta sem que ninguém visse."""
    def ver(x, onde, rotulo, faltam=()):
        if not isinstance(x, dict):
            recusar(f"{rotulo}: tem de ser um objeto, entre chaves")
        for k in x:
            if k not in CAMPOS[onde]:
                recusar(f'{rotulo}: o campo "{k}" não existe; há: {", ".join(sorted(CAMPOS[onde]))}')
            if k in LOGICOS and x[k] is not None and not isinstance(x[k], bool):
                recusar(f'{rotulo}: "{k}" tem de ser true ou false, sem aspas')
        for k in faltam:
            if x.get(k) in (None, "", []):
                recusar(f'{rotulo}: falta "{k}"')

    def lista(x, rotulo):
        if not isinstance(x, list):
            recusar(f"{rotulo}: tem de ser uma lista, entre colchetes")
        return x
    ver(cfg, "caso.json", "caso.json", ("foro", "corte", "leitura", "verbas"))
    nomes = [v.get("nome") for v in lista(cfg["verbas"], "verbas") if isinstance(v, dict)]
    if len(set(map(str, nomes))) < len(nomes):
        recusar("duas verbas têm o mesmo nome: dê um nome a cada uma")
    for v in cfg["verbas"]:
        ver(v, "verbas", f'verba "{v.get("nome") if isinstance(v, dict) else v}"', ("nome",))
        if ("parcelas" in v) == ("mensal" in v):
            recusar(f'verba "{v["nome"]}": tem de trazer "parcelas" ou "mensal", e só um dos dois')
        if "mensal" in v:
            ver(v["mensal"], "mensal", f'{v["nome"]}, mensal', ("inicio", "fim", "valor"))
            if any(str(v["mensal"][k]) < "1950" for k in ("inicio", "fim")):
                recusar(f'{v["nome"]}, mensal: o ano de "inicio" ou de "fim" parece erro de digitação')
            if not all(re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", str(v["mensal"][k])) for k in ("inicio", "fim")) or v["mensal"]["inicio"] > v["mensal"]["fim"]:
                recusar(f'{v["nome"]}, mensal: "inicio" e "fim" escrevem-se AAAA-MM, nessa ordem')
        for p in lista(v.get("parcelas", []), f'{v["nome"]}, parcelas'):
            ver(p, "parcelas", f'{v["nome"]}, parcela', ("data", "valor"))
        if "parcelas" in v and not v["parcelas"]:
            recusar(f'verba "{v["nome"]}" sem parcela')
    if cfg.get("memorial") is not None and not isinstance(cfg["memorial"], dict):
        recusar("memorial: tem de ser um objeto, entre chaves")
    for k in ("pagamentos", "custas"):
        for p in lista(cfg[k] if cfg.get(k) is not None else [], k):
            ver(p, k, k, ("data", "valor"))
    for k in ("honorarios", "art523"):
        if cfg.get(k) is not None:
            ver(cfg[k], k, k, ("percentual",) if k == "honorarios" else ())
    so = {"indice_deducao": ("tjsc",), "indice_isolado": ("tjsc",), "indice_ate_2024": ("tjrs", "tjpr"), "contagem": ("tjpr",), "ferramenta": ("tjsc", "tjsp"), "ajuizamento": ("trabalho",),
          "natureza": ("jf_fazenda",), "requisitorio_expedido": ("jf_fazenda",)}
    for k, foros in so.items():
        if cfg.get(k) is not None and cfg["foro"] not in foros and k.startswith("indice_"):
            recusar(f'"{k}" só existe no foro {" e no ".join(foros)}. Se o título fixou índice próprio, o programa não faz essa conta no foro {cfg["foro"]} (SKILL.md, § 8), e retirar o campo daria resultado contrário ao título')
        if cfg.get(k) is not None and cfg["foro"] not in foros:
            recusar(f'"{k}" só vale no foro {" ou ".join(foros)}, e o caso é do foro {cfg["foro"]}: retire o campo, que ali não muda a conta')
    for v in cfg["verbas"]:
        if v.get("encargos_antes_do_vencimento") is not None and "mensal" not in v and len(v["parcelas"]) == 1:
            recusar(f'{v["nome"]}: "encargos_antes_do_vencimento" só serve a verba de várias parcelas; na de uma só, a data escrita em "inicio_juros" ou "inicio_correcao" já decide')
        if "mensal" in v and not (type(v["mensal"].get("dia", 1)) is int and 1 <= v["mensal"].get("dia", 1) <= 31):
            recusar(f'{v["nome"]}, mensal: "dia" vai de 1 a 31')
    for p in cfg.get("pagamentos") or []:
        if not p.get("garantia") and (p.get("entrega") or p.get("valor_entregue") is not None):
            recusar(f'pagamento de {p["data"]}: "entrega" e "valor_entregue" só cabem no depósito em garantia; ou "garantia" é true, ou esses campos saem')
        if p.get("garantia") and not p.get("entrega") and p.get("valor_entregue") is not None:
            recusar(f'depósito de {p["data"]}: há "valor_entregue" sem a data em "entrega"; ou o dinheiro foi entregue ao credor, e a data está no alvará, ou o campo sai')
        positivo(p["valor"], f"pagamento de {p['data']}")
    for q in cfg.get("custas") or []:
        positivo(q["valor"], f"custas de {q['data']}")
    if cfg.get("honorarios"):
        if positivo(cfg["honorarios"]["percentual"], "percentual dos honorários") < 1:
            recusar("percentual dos honorários menor que 1: escreva 15 para 15%, e não 0.15")
    if not cfg.get("art523") and any(v.get("intimada_523") is not None for v in cfg["verbas"]):
        recusar('"intimada_523" só cabe quando a conta traz "art523"')
    if cfg.get("art523") is not None and not (cfg["art523"] or {}).get("multa") and not (cfg["art523"] or {}).get("honorarios"):
        recusar('"art523" não pede a multa nem os honorários: escreva "multa": true, "honorarios": true ou retire o campo')
    if isinstance(cfg.get("art523"), dict) and not isinstance(cfg["art523"].get("honorarios", False), bool):
        recusar('art523: "honorarios" tem de ser true ou false; o percentual é o da lei, 10%')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("caso"); ap.add_argument("--saida"); ap.add_argument("--hoje")
    x = ap.parse_args()
    base = os.path.dirname(os.path.abspath(x.caso))
    try:
        cfg = json.load(open(x.caso, encoding="utf-8-sig"), object_pairs_hook=sem_repeticao)
    except OSError as e:
        recusar(f"não abriu {x.caso}: {e}")
    except ValueError as e:
        recusar(f"{x.caso} não é JSON válido: {e}")
    conferir_campos(cfg)
    foro, sha = cfg.get("foro"), impressao(cfg)
    if foro == "trabalho":
        if cfg.get("fazenda_publica"):
            recusar("trabalho: devedor Fazenda Pública tem regime próprio (Tema 810 do STF, Emenda 113/2021 e tabela própria do CSJT), que o programa não traz")
        if cfg.get("art523") or cfg.get("custas"):
            recusar("trabalho: a multa do art. 523 do CPC e as custas não entram nesta conta; a execução segue os arts. 880 e seguintes da CLT, e as custas, o art. 789 da CLT")
        avisar("crédito trabalhista: o programa atualiza valor já líquido; verbas, reflexos, contribuição previdenciária, imposto de renda e FGTS apuram-se no PJe-Calc, e a convenção de juros desta conta confere-se com o relatório dele")
    if cfg.get("fazenda_publica") and foro in ("tjsc", "tjsp", "tjpr", "tjrs"):
        recusar("devedor Fazenda Pública na Justiça Estadual: índice e juros próprios (Tema 810 do STF, Emendas n.º 113/2021 e n.º 136/2025 e tabela de cada tribunal), que o programa não traz")
    if cfg.get("fazenda_publica") and foro == "jf_civil":
        recusar("devedor Fazenda Pública na Justiça Federal: a conta faz-se pelo foro jf_fazenda, que tem índice e juros próprios e não leva a multa do art. 523 do CPC")
    if foro == "jf_fazenda" and cfg.get("pagamentos"):
        recusar("pagamento feito pela Fazenda Pública: o Manual de Cálculos da Justiça Federal (item 4.1.8) reserva o art. 354 do Código Civil ao crédito que não se paga por precatório ou requisição, ao passo que o Superior Tribunal de Justiça o afasta das dívidas da Fazenda, com exceções no precatório complementar; o programa não traz a conta desses abatimentos (references/justica-federal.md)")
    if foro == "jf_fazenda":
        if cfg.get("requisitorio_expedido") is not False:
            recusar('"requisitorio_expedido" tem de ser false: o programa só faz a conta anterior à expedição do precatório ou da requisição de pequeno valor. Da expedição ao pagamento, valem o IPCA e os juros de 2% ao ano, limitados à Selic (art. 3º da Emenda n.º 113/2021, na redação da Emenda n.º 136/2025), conta que ele não traz')
        if cfg.get("natureza") not in ("condenacao_em_geral", "servidor_publico"):
            recusar('"natureza" tem de ser "condenacao_em_geral" ou "servidor_publico": benefício previdenciário, repetição de tributo, desapropriação, FGTS e dívida fiscal têm outros itens no Manual de Cálculos, que o programa não aplica (references/justica-federal.md)')
        if cfg.get("art523"):
            recusar("o art. 523, § 1º, do CPC não se aplica à Fazenda Pública: a multa está excluída pelo art. 534, § 2º, e os honorários da execução contra ela seguem o art. 85, §§ 3º e 7º, e calculam-se à parte")
    if foro not in LEITURAS:
        recusar(f'foro "{foro}" sem método nesta skill; há: {", ".join(LEITURAS)}. Tribunal novo: references/tribunais.md, "Tribunal que a skill não cobre"')
    nomes = {k: v.format(ded=cfg.get("indice_deducao", "INPC"), ind=cfg.get("indice_ate_2024", "IPCA")) for k, v in LEITURAS[foro].items()}
    if cfg.get("indice_isolado", "ICGJ") != "ICGJ":
        if any(v.get("leitura", cfg.get("leitura")) != "trecho_a_trecho" for v in cfg["verbas"]):
            recusar('"indice_isolado" só existe na leitura trecho_a_trecho, em que troca o índice do trecho em que a correção corre sozinha. Título que fixa índice próprio ao lado dos juros não tem conta no foro tjsc (SKILL.md, § 8), e retirar o campo daria resultado contrário ao título')
        if cfg["indice_isolado"] == "IPCA" and cfg.get("indice_deducao", "INPC") != "IPCA":
            avisar("o título fixa o IPCA, mas a Selic do trecho em que só correm juros foi deduzida do INPC: o coerente é \"indice_deducao\": \"IPCA\" (references/tribunais.md)", True)
        nomes["trecho_a_trecho"] = nomes["trecho_a_trecho"].replace("índice onde só corre correção", f"{cfg['indice_isolado']} onde só corre correção")
    if foro == "tjpr" and cfg.get("indice_ate_2024"):
        nomes = {k: v.replace("média do INPC e do IGP-DI", cfg["indice_ate_2024"]).replace("menos a média do mesmo mês", "menos o índice do mesmo mês") for k, v in nomes.items()}
    nomes = {k: v.replace("IPCA até 29/08/2024 e IPCA depois, com", "IPCA com") for k, v in nomes.items()}
    if foro in ("tjpr", "tjrs") and cfg.get("leitura") != "tema1368_selic_cheia" and not any(v.get("leitura") == "tema1368_selic_cheia" for v in cfg.get("verbas", [])):
        so_juros = lambda c, j: j and j < B and (c is None or j < c)
        if not any(so_juros(*marcos(foro, v, d)) for v in cfg.get("verbas", []) for d, _ in parcelas(v)):
            nomes.pop("tema1368_selic_cheia")       # sem trecho só de juros, ela repete a leitura tema1368
    if cfg.get("leitura") not in nomes:
        recusar(f'"leitura" tem de ser uma destas: {", ".join(nomes)}; a escolha sai do título')
    if foro in ("jf_fazenda", "trabalho") and any(v.get("leitura", cfg["leitura"]) != cfg["leitura"] for v in cfg["verbas"]):
        recusar("neste foro, a leitura é uma só para todas as verbas: o regime de juros não muda de uma para outra; retire a leitura própria da verba")
    corte = data(cfg.get("corte"), "corte")
    if corte.day != calendar.monthrange(*ym(corte))[1]:
        avisar(f"o corte {br(corte)} não é o último dia do mês")
    if foro == "trabalho" and data(cfg.get("ajuizamento"), "ajuizamento") > corte:
        recusar(f"o ajuizamento ({br(data(cfg['ajuizamento'], 'ajuizamento'))}) é posterior ao corte ({br(corte)}): conferir a data")
    if foro == "trabalho" and data(cfg["ajuizamento"], "ajuizamento") >= B:
        nomes.pop("selic_composta")             # a ação posterior a 29/08/2024 não tem fase da Selic
        nomes = {k: v.replace("Selic simples do ajuizamento a 29/08/2024; IPCA e taxa legal do Banco Central depois", "do ajuizamento em diante, IPCA e taxa legal do Banco Central").replace("Selic simples do ajuizamento a 29/08/2024; depois, IPCA", "do ajuizamento em diante, IPCA") for k, v in nomes.items()}
        if cfg["leitura"] not in nomes:
            recusar("a ação foi ajuizada depois de 29/08/2024 e não tem fase da Selic a capitalizar: a leitura é padrao")
    global INDICE_RS
    if foro in ("tjrs", "tjpr"):
        INDICE_RS = cfg.get("indice_ate_2024", "IPCA" if foro == "tjrs" else "media")
        if INDICE_RS not in ("IPCA", "IGP-M", "INPC") and cfg.get("indice_ate_2024"):
            recusar('"indice_ate_2024" tem de ser IPCA, IGP-M ou INPC; se o título fixou outro índice, o programa não faz esta conta')
    if foro == "tjrs":
        avisar("TJRS: o art. 507 da Consolidação Normativa Judicial manda o contador usar o IPCA desde o Provimento 014/2022-CGJ, e o art. 512, que fala em IGP-M, continua no texto; em parcela anterior a 2022, o índice sai do título ou da decisão do juízo")
    if foro == "tjpr":
        global CONTAGEM_PR
        CONTAGEM_PR = cfg.get("contagem", "meses_cheios")
        if CONTAGEM_PR not in CONTAGENS:
            recusar(f'"contagem" tem de ser uma destas: {", ".join(CONTAGENS)}')
    elif cfg.get("contagem"):
        recusar('"contagem" só existe no foro tjpr; no TJRS a correção conta-se por dia (art. 508 da Consolidação Normativa Judicial)')
    hoje = data(x.hoje, "--hoje") if x.hoje else dt.date.today()
    if corte > hoje:
        recusar(f"o corte {br(corte)} é posterior a hoje ({br(hoje)}): os índices até ele ainda não existem")
    modo = cfg.get("imputacao", "art354")
    if modo not in IMPUTACOES:
        recusar(f'"imputacao" tem de ser uma destas: {", ".join(IMPUTACOES)}')
    ct = Conta(cfg, base)
    if ct.pl and corte > (ct.pl.ultima if foro == "tjsc" else dt.date(*ym(ct.pl.ultima), calendar.monthrange(*ym(ct.pl.ultima))[1])):
        recusar(f"o corte {br(corte)} passa do último índice da planilha ({br(ct.pl.ultima)}): baixe a planilha atual ou recue o corte")
    indice_fecho = "433" if foro in ("tjsc", "tjpr", "tjrs", "trabalho") else None
    if indice_fecho and ym(corte) not in ct.se.tab("433"):
        recusar(f"o IPCA de {corte.month:02d}/{corte.year} não está publicado: o corte tem de ser o último mês com índice fechado")
    pagos, pagos_no_deposito, ha_garantia = pagamentos_do_caso(cfg)
    if any(d > corte for d, *_ in pagos + pagos_no_deposito):
        recusar("há pagamento, depósito ou entrega ao credor posterior ao corte")
    primeira = min([d for v in cfg["verbas"] for d, _ in parcelas(v)] + [data(q["data"], "custas") for q in cfg.get("custas") or []])
    for d, *_ in pagos:
        if d < primeira:
            recusar(f"pagamento de {br(d)}: é anterior a toda a dívida de caso.json, que começa em {br(primeira)}, e não há em que o abater. Se foi adiantamento de verba arbitrada ou majorada depois, o título ou o acordo diz como se desconta, e a parcela escreve-se já líquida dele, com a explicação na síntese; se a data da parcela está errada, corrige-se")
    vig = vigencia(foro, hoje)
    adotadas = {v.get("leitura", cfg["leitura"]) for v in cfg.get("verbas", [])}
    if any(capitaliza(k, pagos, ct.aj) for k in adotadas):
        recusar("a leitura adotada capitaliza os juros, e há pagamento feito enquanto eles se capitalizam: o programa não traz essa conta, que se faz no PJe-Calc")
    if foro == "jf_fazenda" and ym(corte) > (2025, 9):
        avisar("desde setembro de 2025, está em aberto no Supremo Tribunal Federal o índice da condenação da Fazenda Pública antes da expedição do requisitório (Tema 1.484, repercussão geral reconhecida em setembro de 2026, sem julgamento do mérito); o Manual de Cálculos da Justiça Federal adota o IPCA-E com a taxa legal, e a tabela das leituras mostra também quanto dariam a Selic, a volta do IPCA-E com juros da poupança e a regra da Emenda n.º 136/2025")
    res = {"foro": foro, "entrada_sha256": sha, "processo": (cfg.get("memorial") or {}).get("processo"), "vigencia": vig, "corte": corte.isoformat(), "leitura": cfg["leitura"], "nomes_leituras": nomes, "verbas": []}
    if foro == "tjpr":
        res["contagem"] = {"adotada": CONTAGEM_PR, "nomes": CONTAGENS}
    soma = 0.0
    for v in cfg.get("verbas", []):
        leit = v.get("leitura", cfg["leitura"])
        if leit not in nomes:
            recusar(f'{v["nome"]}: leitura "{leit}" não existe neste foro')
        linhas, alt, conf, temconf = [], {k: 0.0 for k in nomes}, 0.0, foro == "tjsc"
        altc = {k: 0.0 for k in CONTAGENS} if foro == "tjpr" else None
        for d, valor in parcelas(v):
            c0, j0 = marcos(foro, v, d)
            if c0 and c0 > corte or j0 and j0 > corte:
                recusar(f'{v["nome"]}: a correção ou os juros começam depois do corte ({br(corte)}); conferir a data ou escrever "nenhum"')
            if d > corte:
                recusar(f'{v["nome"]}: a parcela de {br(d)} vence depois do corte ({br(corte)}) e não é exigível nele; retire-a da conta. Se o título abrange prestações vincendas (art. 323 do CPC), a petição as pede à parte')
            for k in nomes:
                a, b, _ = ct(k, valor, c0, j0, corte); alt[k] += round(a + b, 2)
            if altc is not None:
                adotada = CONTAGEM_PR
                for k in CONTAGENS:
                    CONTAGEM_PR = k; a, b, _ = ct(leit, valor, c0, j0, corte); altc[k] += round(a + b, 2)
                CONTAGEM_PR = adotada
            vc, ju, p = ct(leit, valor, c0, j0, corte)
            linhas.append({"data": d.isoformat(), "original": round(valor, 2), "corrigido": round(vc, 2), "pontos": round(p, 4),
                           "juros": round(round(vc + ju, 2) - round(vc, 2), 2), "total": round(vc + ju, 2),
                           "inicio_correcao": c0.isoformat() if c0 else None, "inicio_juros": (max(j0, ct.aj) if leit.startswith("titulo_") else j0).isoformat() if j0 else None})
            if temconf:
                q = conferencia_tjsc(ct.se, leit, cfg.get("indice_deducao", "INPC"), valor, c0, j0, corte, cfg.get("indice_isolado", "ICGJ"))
                temconf = q is not None
                conf += q or 0.0
        tot = {k: round(sum(l[k] for l in linhas), 2) for k in ("original", "corrigido", "juros", "total")}
        item = {"nome": v["nome"], "leitura": leit, "totais": tot, "linhas": linhas, "marcos": {k: cfg["ajuizamento"] if k == "juros" and leit.startswith("titulo_") else v.get("inicio_" + k) or "parcela" for k in ("correcao", "juros")},
                "alternativas": {k: round(z, 2) for k, z in alt.items()}}
        if altc is not None:
            item["alternativas_contagem"] = {k: round(z, 2) for k, z in altc.items()}
        if temconf and tot["total"]:
            dif = (conf / tot["total"] - 1) * 100
            item["conferencia"] = {"total": round(conf, 2), "diferenca_pct": round(dif, 3)}
            if abs(dif) > 0.5:
                avisar(f'{v["nome"]}: a conferência pelas séries do Banco Central difere {dif:+.2f}%: rever coluna, datas e leitura', True)
        res["verbas"].append(item)
        soma = round(soma + tot["total"], 2)
    res["condenacao"] = soma
    prazo = data(cfg["art523"]["vencimento"], "art523, vencimento") if (cfg.get("art523") or {}).get("vencimento") else None
    if pagos:
        if len({ym(d) for d, *_ in pagos}) != len(pagos):
            avisar("há mais de um pagamento no mesmo mês; conferir a ordem da imputação")
        hist, saldo, linhas_saldo, restos = imputar(ct, foro, cfg, pagos, corte, modo, prazo)
        res["pagamentos"] = hist
        res["saldo_condenacao"] = saldo
        res["saldo_por_parcela"] = linhas_saldo
        res["imputacao"] = {"adotada": modo, "nomes": IMPUTACOES,
                            "alternativas": {k: (saldo if k == modo else imputar(ct, foro, cfg, pagos, corte, k)[1]) for k in IMPUTACOES}}
        avisar("imputação dos pagamentos: " + IMPUTACOES[modo] + "; conferir se o título, o acordo, a quitação ou a petição que acompanhou o depósito dizem outra coisa, porque o art. 354 ressalva a estipulação em contrário e a quitação dada por conta do capital, e o art. 352 deixa ao devedor indicar a dívida que paga, indicação que o programa não calcula; entre parcelas vencidas no mesmo dia, o principal abate primeiro na mais onerosa, que é a que mais cresceria até o corte (art. 355)")
    if ha_garantia:
        res["deposito_em_garantia"] = {"saldo_se_abatido_no_deposito": imputar(ct, foro, cfg, pagos_no_deposito, corte, modo)[1],
                                       "nao_entregues": [{"data": p["data"], "valor": p["valor"]} for p in cfg["pagamentos"] if p.get("garantia") and not p.get("entrega")]}
    devido = res.get("saldo_condenacao", soma)
    restos = restos if pagos else imputar(ct, foro, cfg, [], corte, modo, prazo)[3]
    pc, fatores = 0.0, []
    if cfg.get("honorarios"):
        pc = positivo(cfg["honorarios"]["percentual"], "percentual dos honorários")
        if foro == "jf_fazenda":
            avisar("honorários contra a Fazenda Pública fixam-se por faixas de valor (art. 85, §§ 3º e 5º, do CPC): o programa aplica um só percentual, e, se a condenação passa da primeira faixa, a conta deles se faz à parte (Manual de Cálculos da Justiça Federal, item 4.1.4.2)")
        if pc > 100:
            recusar("o percentual dos honorários passa de 100%")
        res["honorarios"] = {"percentual": pc, "valor": round(soma * pc / 100, 2)}
    for q in cfg.get("custas") or []:
        d = data(q["data"], "custas")
        if d > corte:
            recusar(f"custas de {br(d)}: são posteriores ao corte ({br(corte)}); retire-as ou avance o corte")
        fatores.append(corrige_custas(ct, foro, d, corte, cfg["leitura"]))
        res.setdefault("custas", []).append({**q, "corrigido": round(positivo(q["valor"], f"custas de {br(d)}") * fatores[-1], 2)})
    corrigidas = [q["corrigido"] for q in res.get("custas", [])]

    def fecho(cond, saldo, r, corrigidas=corrigidas):
        """Subtotal: saldo da condenação, mais honorários e custas, menos o que os pagamentos já abateram destes."""
        h = round(cond * pc / 100, 2)
        abatido = round(min(h, round(r["honorarios"], 2)) + sum(x - round(x * y, 2) for x, y in zip(corrigidas, r["custas"])), 2)
        return round(saldo + h + sum(corrigidas) - abatido, 2), abatido
    devido, abatido = fecho(soma, devido, restos)
    if abatido:
        res["abatido_em_honorarios_e_custas"] = abatido
        avisar("houve pagamento maior do que a condenação: o que sobrou abateu as custas e, depois, os honorários de sucumbência, que pertencem ao advogado (art. 85, § 14, do CPC); conferir na guia ou na petição se o pagamento os incluía")
    res["subtotal"] = devido
    a523 = cfg.get("art523") or {}
    base523 = res["subtotal"]; depois = 0.0
    if a523.get("multa") or a523.get("honorarios"):
        if not a523.get("vencimento"):
            recusar('art523: falta em "vencimento" o último dia do prazo de quinze dias, contado da intimação para pagar; sem ele não se sabe se a multa e os honorários são devidos nem sobre que base (art. 523, §§ 1º e 2º, do CPC)')
        venc = data(a523["vencimento"], "art523, vencimento")
        if venc >= corte:
            recusar(f"o prazo do art. 523 do CPC só vence em {br(venc)}, e o corte é {br(corte)}: a multa e os honorários ainda não são devidos")
        depois = round(sum(h["na_base_523"] for h in res.get("pagamentos", []) if h["data"] > venc.isoformat()), 2)
        fora_prazo = lambda r, cor: round(r["depois_do_prazo"] + sum(c_ * y for c_, y, q in zip(cor, r["custas"], cfg.get("custas") or []) if data(q["data"], "custas") > venc), 2)
        fora = min(fora_prazo(restos, corrigidas), res["subtotal"])
        base523 = round(base523 - fora + depois, 2)
        res["art523"] = {"vencimento": venc.isoformat(), "pago_depois": depois, "base": base523, "vencido_depois": fora,
                         "pago_no_prazo": round(sum(h["na_base_523"] for h in res.get("pagamentos", []) if h["data"] <= venc.isoformat()), 2)}
        desviado = round(sum(h["aproveitado"] - h["na_base_523"] for h in res.get("pagamentos", []) if h["data"] <= venc.isoformat()), 2)
        if desviado > 0.005:
            avisar(f"R$ {brl(desviado)} pagos dentro do prazo do art. 523 abateram dívida que a intimação para pagar não alcançou, porque o pagamento vai primeiro à que venceu antes (art. 355 do Código Civil), e por isso não reduziram a base da multa e dos honorários; se o devedor indicou que pagava a dívida intimada (art. 352), a base é menor, e a conta se refaz")
        if fora:
            avisar(f"R$ {brl(fora)} do crédito correspondem a parcelas ou custas posteriores ao prazo do art. 523, ou a verba que caso.json diz não alcançada pela intimação, e ficaram fora da base da multa e dos honorários, porque a intimação para pagar não as alcançava; se houve nova intimação para elas, a conta desses encargos se faz à parte")
        if depois:
            avisar(f"a multa e os honorários do art. 523 sobre os R$ {brl(depois)} pagos depois do prazo entram pelo valor nominal, sem correção desde o pagamento; o credor pode pedi-la, e a conta não a faz")
        if len([k for k in ("multa", "honorarios") if a523.get(k)]) == 1:
            avisar("art. 523: a conta traz só um dos dois encargos, a multa ou os honorários; conferir se o outro foi afastado pelo juízo")
    if a523.get("multa"):
        res["multa523"] = round(base523 * 0.1, 2); devido = round(devido + res["multa523"], 2)
    if a523.get("honorarios"):
        res["honorarios523"] = round(base523 * 0.1, 2); devido = round(devido + res["honorarios523"], 2)
    # o que sobrou de pagamento feito depois do prazo abate a multa e os honorários do art. 523, que já eram devidos
    encargos = lambda hs: round(sum(h["sobra"] for h in hs if res.get("art523") and h["data"] > res["art523"]["vencimento"]), 2)
    sobra = round(sum(h["sobra"] for h in res.get("pagamentos", [])), 2)
    ab523 = min(encargos(res.get("pagamentos", [])), round(res.get("multa523", 0) + res.get("honorarios523", 0), 2))
    if ab523:
        res["art523"]["abatido"] = ab523; devido = round(devido - ab523, 2)
    if sobra - ab523 > 0.005:
        avisar(f"os pagamentos superam em R$ {brl(sobra - ab523)} tudo o que se devia na data deles: o excesso não se atualiza como dívida, e o credor pode ter de o devolver"
               + ("; há parcela vencida depois de um desses pagamentos, e o excesso não foi abatido dela: conferir se o título ou o acordo manda descontá-lo" if any(h["sobra"] > 0.005 and h["data"] < d.isoformat() for h in res["pagamentos"] for v in cfg["verbas"] for d, _ in parcelas(v)) else ""), True)
    res["total"] = devido
    if res.get("art523"):
        gar = round(sum(h["na_base_523"] for h in res.get("pagamentos", []) if h["data"] <= res["art523"]["vencimento"] and h["garantia"]), 2)
        mais = round(round(gar * 0.1, 2) * (bool(a523.get("multa")) + bool(a523.get("honorarios"))), 2)
        if mais:
            avisar(f"R$ {brl(gar)} de depósito em garantia foram entregues ao credor dentro do prazo do art. 523, e a conta os tratou como pagamento no prazo, que reduz a multa e os honorários (art. 523, § 2º); se a entrega não foi pagamento voluntário e o juízo mantiver os encargos sobre esse valor, o total sobe R$ {brl(mais)}, para R$ {brl(devido + mais)}: conferir a decisão que tratou do depósito")
    def total_com(leit=None, forma=modo, lanc=pagos, base=None):
        """Total final com outra leitura em todas as verbas, outra forma de imputar ou outra data de abatimento."""
        outro = cfg if leit is None else {**cfg, "leitura": leit, "verbas": [{**v, "leitura": leit} for v in cfg["verbas"]]}
        cond = base if base is not None else soma if leit is None else round(sum(i["alternativas"][leit] for i in res["verbas"]), 2)
        h_, s_, _, r_ = imputar(ct, foro, outro, lanc, corte, forma, prazo)
        cus = [round(q["valor"] * corrige_custas(ct, foro, data(q["data"], "custas"), corte, leit or cfg["leitura"]), 2) for q in cfg.get("custas") or []]
        t = fecho(cond, s_ if lanc else cond, r_, cus)[0]
        if not res.get("art523"):
            return t
        dep = sum(h["na_base_523"] for h in h_ if h["data"] > res["art523"]["vencimento"])
        enc = round(round(t - min(fora_prazo(r_, cus), t) + dep, 2) * 0.1, 2)
        enc = round(enc * (bool(a523.get("multa")) + bool(a523.get("honorarios"))), 2)
        return round(t + enc - min(enc, encargos(h_)), 2)
    if len(nomes) > 1:                          # total final que cada leitura daria, aplicada a todas as verbas
        res["totais_por_leitura"] = {}
        for k in nomes:
            if capitaliza(k, pagos, ct.aj):
                avisar(f"a leitura \"{nomes[k]}\" capitaliza os juros, e houve pagamento nesse período: o total dela não foi calculado e apura-se no PJe-Calc")
                continue
            res["totais_por_leitura"][k] = total_com(k)
    if foro == "tjpr":
        adotada, tot = CONTAGEM_PR, {}
        for k in CONTAGENS:
            CONTAGEM_PR = k; tot[k] = total_com(base=round(sum(i["alternativas_contagem"][k] for i in res["verbas"]), 2))
        CONTAGEM_PR = adotada; res["contagem"]["totais"] = tot
    if pagos:
        res["imputacao"]["totais"] = {k: total_com(forma=k) for k in IMPUTACOES}
    if ha_garantia:
        res["deposito_em_garantia"]["total_se_abatido_no_deposito"] = total_com(lanc=pagos_no_deposito)
    if foro == "tjsc" and cfg.get("indice_deducao", "INPC") in ("INPC", "IPCA") and any(i["leitura"] in ("trecho_a_trecho", "selic_deduzida") for i in res["verbas"]):
        outro = "IPCA" if cfg.get("indice_deducao", "INPC") == "INPC" else "INPC"
        ct.cfg = {**cfg, "indice_deducao": outro}
        t = round(sum(round(sum(ct(v.get("leitura", cfg["leitura"]), valor, *marcos(foro, v, d), corte)[:2]), 2) for v in cfg["verbas"] for d, valor in parcelas(v)), 2)
        final = total_com(base=t); ct.cfg = cfg
        if abs(t - soma) > 0.004:
            avisar(f"a Selic anterior a 30/08/2024, onde só correm juros, foi deduzida do {cfg.get('indice_deducao', 'INPC')}; deduzida do {outro}, que a planilha também traz, a condenação, antes dos pagamentos, seria de R$ {brl(t)}, em vez de R$ {brl(soma)}, e o total do crédito, de R$ {brl(final)}, em vez de R$ {brl(res['total'])}")
    if foro == "trabalho" and ct.aj >= B and not cfg["leitura"].startswith("titulo_") and any(d < ct.aj for v in cfg["verbas"] for d, _ in parcelas(v)):
        guarda, ct.aj = ct.aj, B
        t = round(sum(round(sum(ct(cfg["leitura"], valor, d, d, corte)[:2]), 2) for v in cfg["verbas"] for d, valor in parcelas(v)), 2)
        final = total_com(base=t); ct.aj = guarda
        avisar(f"a ação foi ajuizada em {br(ct.aj)}, depois da Lei n.º 14.905/2024: a conta mantém o IPCA-E e os juros pela TR até a véspera do ajuizamento, como manda a ADC 58 para a fase anterior a ele; se o juízo aplicar o IPCA e a taxa legal já desde 30/08/2024, o total passa de R$ {brl(res['total'])} para R$ {brl(final)}, e nenhuma das fontes lidas decide entre as duas contas")
    pares = [(v.get("leitura", cfg["leitura"]), valor, d, *marcos(foro, v, d)) for v in cfg["verbas"] for d, valor in parcelas(v)]
    def outra_conta():
        t = round(sum(round(sum(ct(k, valor, c, j, corte)[:2]), 2) for k, valor, _, c, j in pares), 2)
        return t, total_com(base=t)
    if foro == "tjsp" and corte >= B:
        global DIAS_SP
        DIAS_SP = True; t, final = outra_conta(); DIAS_SP = False
        if t - soma > 0.004:
            avisar("a planilha do TJSP deixa dias sem juros quando eles começam antes de 30/08/2024 (célula R40 da aba de cálculo): no padrão do tribunal, os dias 30 e 31 de agosto de 2024, e, na Selic menos correção, o resto do mês em que os juros começam. "
                   f"O programa repete o número da planilha; contados esses dias, a condenação, antes dos pagamentos, passaria de R$ {brl(soma)} para R$ {brl(t)}, e o total do crédito, de R$ {brl(res['total'])} para R$ {brl(final)}, diferença que o credor pode pedir, com a explicação na petição")
    if foro == "trabalho" and ct.aj < B <= corte and not cfg["leitura"].startswith("titulo_"):
        global SELIC_NA_BASE
        SELIC_NA_BASE = True; t, final = outra_conta(); SELIC_NA_BASE = False
        avisar(f"os juros, desde 30/08/2024, incidem sobre o valor corrigido sem a Selic da fase judicial, que esta conta trata como juros; como o Supremo Tribunal Federal diz que essa Selic vale por correção e juros, pode haver quem a ponha na base, e o total do crédito passaria de R$ {brl(res['total'])} para R$ {brl(final)}. Nenhuma fonte lida decide o ponto, e não se comparou relatório do PJe-Calc posterior a agosto de 2024: conferir no relatório do sistema sobre que base ele calcula esses juros")
    if foro == "trabalho" and cfg["leitura"] == "selic_menos_ipca":
        neg = [k for k in faixa(max(ym(B), ym(ct.aj)), ym(corte)) if ct.se.v("433", k) < 0]
        if neg:
            avisar("nesta leitura, o mês de IPCA negativo rende juros acima da Selic, porque a subtração literal (Selic menos IPCA) soma a deflação, que a correção já descontou: " + ", ".join(f"{m:02d}/{a}" for a, m in neg) + ". O devedor pode pedir que a deflação conte como zero na subtração")
    if foro == "jf_fazenda" and any(ym(j) > max(ym(c), (2021, 12)) for *_, c, j in pares):
        avisar("de dezembro de 2021 a agosto de 2025, a Selic corre desde o início da correção, ainda que os juros só comecem depois, porque a Emenda n.º 113/2021 e o Manual de Cálculos a tomam por índice único; nesse trecho, a data do início dos juros não muda a conta, e a Fazenda pode alegar que não havia mora antes dela")
    if foro == "tjpr" and CONTAGEM_PR == "meses_cheios" and any(k in T1368 and c and j and c < j < B and j.day > 1 for k, _, _, c, j in pares):
        avisar("em meses cheios, os dias do mês em que os juros começam, anteriores ao começo deles, ficam sem índice, porque a contadoria corrige até o mês anterior e a Selic só corre desde o início dos juros; a contagem por dia os inclui, e a nota mostra quanto ela daria")
    if foro == "tjpr" and CONTAGEM_PR == "meses_cheios" and corte >= B and any(k in T1368 and c and j and j < B for k, _, _, c, j in pares):
        avisar("em meses cheios, o IPCA de agosto de 2024 entra inteiro ao lado de 29 dias da Selic do mesmo mês; como ele foi de -0,02%, o efeito é de dois centésimos de por cento a menos para o credor, e a contagem por dia não tem essa sobreposição")
    # trava: o total tem de sair das parcelas exibidas
    ver = round(sum(l["total"] for i in res["verbas"] for l in i["linhas"]), 2)
    if ver != soma:
        recusar(f"a soma das linhas exibidas ({ver}) não fecha com a condenação ({soma})")
    res["avisos"] = graves + [a for a in avisos if a not in graves]
    res["graves"] = list(graves)
    res["resultado_sha256"] = selo(res)
    saida = x.saida or base
    os.makedirs(saida, exist_ok=True)
    json.dump(res, open(os.path.join(saida, "resultado.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for i in res["verbas"]:
        print(f'{i["nome"]}: {i["totais"]["total"]:.2f}', "| leituras:", i["alternativas"], "| conferência:", i.get("conferencia"))
    for k in ("condenacao", "saldo_condenacao", "honorarios", "subtotal", "multa523", "honorarios523", "total"):
        if k in res:
            print(k, res[k])
    for a in avisos:
        print("AVISO", a)
    return 3 if graves else 0


if __name__ == "__main__":
    sys.exit(main())
