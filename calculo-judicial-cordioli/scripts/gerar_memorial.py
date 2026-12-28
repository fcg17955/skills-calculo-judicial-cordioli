#!/usr/bin/env python3
"""Gera o memorial de cálculo e a nota ao patrono, em .docx e em PDF, a partir de caso.json e resultado.json.

Uso: python gerar_memorial.py caso.json [--resultado resultado.json] [--saida pasta] [--fonte "EB Garamond"]

O memorial vai aos autos e traz só a leitura adotada. A nota ao patrono não vai aos autos: traz as leituras
que o programa calculou, a diferença entre elas, os avisos e o que falta conferir. Os campos de "memorial" em
caso.json estão em references/memorial.md. Código: 0 feito; 2 recusado; 3 feito com campo a completar.
"""
import argparse, datetime as dt, json, os, re, shutil, subprocess, sys
try:
    from docx import Document
except ImportError:
    print("RECUSADO: falta o pacote python-docx: python -m pip install -r requirements.txt", file=sys.stderr); sys.exit(2)
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL, WD_LINE_SPACING, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calcular import impressao, selo

for s in (sys.stdout, sys.stderr):
    if hasattr(s, "reconfigure"):
        s.reconfigure(encoding="utf-8", errors="replace")
MESES = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
FALTA = "[COMPLETAR]"
def letra(q):
    """Alínea da ressalva: a, b, ..., z, aa, ab."""
    return (letra(q // 26 - 1) if q > 25 else "") + chr(97 + q % 26)


FONTES = ("EB Garamond", "Garamond", "Liberation Serif", "Times New Roman")      # usa-se a primeira que estiver instalada; EB Garamond é livre: https://fonts.google.com/specimen/EB+Garamond


SIGLAS = re.compile(r"(?<![A-Za-zÀ-ü0-9])(i?CGJ|IPCA-15|IPCA-E|IGP-DI|IGP-M|TJSC|TJSP|TJPR|TJRS|IPCA|INPC|INSS|CNPJ|CPF|CMN|CPC|STJ|STF|CFC|NBC|CJF)(?![A-Za-zÀ-ü0-9])")


def brl(v):
    return f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def num(v, c=4):
    return f"{v:,.{c}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def pct(v):
    """Percentual fixado no título: sem casas quando é inteiro."""
    return num(v, 4).rstrip("0").rstrip(",")


def br(s):
    return dt.date.fromisoformat(s).strftime("%d/%m/%Y")


def extenso(s):
    d = dt.date.fromisoformat(s)
    return f"{'1º' if d.day == 1 else d.day} de {MESES[d.month - 1]} de {d.year}"


REFS = {
    "cc": "BRASIL. Lei n.º 10.406, de 10 de janeiro de 2002. Institui o Código Civil. Arts. 354, 355, 389, parágrafo único, e 406, os dois últimos com a redação da Lei n.º 14.905, de 28 de junho de 2024. Disponível em: https://www.planalto.gov.br/ccivil_03/leis/2002/l10406compilada.htm.",
    "cpc": "BRASIL. Lei n.º 13.105, de 16 de março de 2015. Código de Processo Civil. Arts. 85, 502, 523, 524 e 534. Disponível em: https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2015/lei/l13105.htm.",
    "cmn": "BRASIL. Conselho Monetário Nacional. Resolução CMN n.º 5.171, de 29 de agosto de 2024. Dispõe sobre a metodologia de cálculo e a forma de aplicação da taxa legal de que trata o art. 406 do Código Civil.",
    "t1368": "BRASIL. Superior Tribunal de Justiça. Corte Especial. Tema Repetitivo n.º 1.368. Recurso Especial n.º 2.199.164/PR. Acórdão publicado em 20 out. 2025.",
    "t677": "BRASIL. Superior Tribunal de Justiça. Corte Especial. Tema Repetitivo n.º 677, com a tese revista. Recurso Especial n.º 1.820.963/SP. Relatora: Ministra Nancy Andrighi. Julgamento em 19 out. 2022. Acórdão publicado em 16 dez. 2022; embargos de declaração rejeitados em 3 abr. 2024, 16 abr. 2025 e 17 jun. 2026; trânsito em julgado em 5 ago. 2026.",
    "nbc": "CONSELHO FEDERAL DE CONTABILIDADE. NBC TP 01 (R2): perícia contábil. Brasília: CFC, 2025. Item 58.",
    "dl9295": "BRASIL. Decreto-Lei n.º 9.295, de 27 de maio de 1946. Art. 25, alínea *c*.",
    "sgs": "BANCO CENTRAL DO BRASIL. Sistema Gerenciador de Séries Temporais: séries {series}. Disponível em: https://api.bcb.gov.br/dados/serie/bcdata.sgs.4390/dados?formato=json (o número depois de \"sgs.\" é o código da série).",
    "sumulas": "BRASIL. Superior Tribunal de Justiça. Súmulas n.º 43, 54 e 362.",
    "tjsc_plan": "SANTA CATARINA. Tribunal de Justiça. Contadoria Judicial Estadual. Planilha de atualização monetária simples, versão {versao}. Disponível em: https://www.tjsc.jus.br/web/processo-eletronico-eproc/contadoria-judicial-estadual.",
    "tjsc_nota": "SANTA CATARINA. Tribunal de Justiça. Contadoria Judicial Estadual. Adequação do módulo de cálculos judiciais às novas regras de atualização monetária no Código Civil. 5 set. 2024.",
    "tjsp_plan": "SÃO PAULO. Tribunal de Justiça. Secretaria de Primeira Instância. Atualização Monetária e Juros Moratórios, planilha e roteiro, versão {versao}. Disponível em: https://www.tjsp.jus.br/PrimeiraInstancia/CalculosJudiciais/Comunicado?codigoComunicado=339.",
    "tjsp_tab": "SÃO PAULO. Tribunal de Justiça. Tabela Prática para Cálculo de Atualização Monetária dos Débitos Judiciais, editada em cumprimento ao Provimento CG n.º 54/2024. Disponível em: https://www.tjsp.jus.br/PrimeiraInstancia/CalculosJudiciais/Comunicado?codigoComunicado=2524&pagina=1.",
    "tjpr_cn": "PARANÁ. Tribunal de Justiça. Corregedoria-Geral da Justiça. Código de Normas do Foro Judicial, anexo do Provimento n.º 316, de 13 de dezembro de 2022. Arts. 128 a 132. Disponível em: https://www.tjpr.jus.br/codigo-de-normas-foro-judicial.",
    "dec1544": "BRASIL. Decreto n.º 1.544, de 30 de junho de 1995. Art. 1º.",
    "tjrs_cn": "RIO GRANDE DO SUL. Tribunal de Justiça. Corregedoria-Geral da Justiça. Consolidação Normativa Judicial. Arts. 507 e 508, com a redação do Provimento n.º 014/2022-CGJ.",
    "adc58": "BRASIL. Supremo Tribunal Federal. Plenário. Ações Declaratórias de Constitucionalidade n.º 58 e 59. Relator: Ministro Gilmar Mendes. Julgamento em 18 dez. 2020; embargos de declaração julgados em 22 out. 2021.",
    "tst713": "BRASIL. Tribunal Superior do Trabalho. Subseção I Especializada em Dissídios Individuais. E-ED-RR-713-03.2010.5.04.0029. Relator: Ministro Alexandre de Souza Agra Belmonte. Julgamento em 17 out. 2024. Diário Eletrônico da Justiça do Trabalho, 25 out. 2024.",
    "lei8177": "BRASIL. Lei n.º 8.177, de 1º de março de 1991. Art. 39. Disponível em: https://www.planalto.gov.br/ccivil_03/leis/l8177.htm.",
    "clt": "BRASIL. Decreto-Lei n.º 5.452, de 1º de maio de 1943. Consolidação das Leis do Trabalho. Arts. 791-A e 879. Disponível em: https://www.planalto.gov.br/ccivil_03/decreto-lei/del5452compilado.htm.",
    "csjt185": "BRASIL. Conselho Superior da Justiça do Trabalho. Resolução CSJT n.º 185, de 24 de março de 2017, republicada em 6 maio 2022. Art. 22, §§ 6º a 8º.",
    "cjf": "BRASIL. Conselho da Justiça Federal. Manual de Orientação de Procedimentos para os Cálculos na Justiça Federal, com a Resolução CJF n.º 1.005, de 23 de novembro de 2026. Capítulo 4, itens 4.1 e 4.2. Disponível em: https://portal.trf6.jus.br/wp-content/uploads/2026/12/dez-2026-Manual-Calculos-Res-CJF-1005-23nov2026.pdf.",
}
FORO = {
    "tjsc": dict(ref="tjsc_plan", nome="planilha de atualização monetária simples da Contadoria Judicial Estadual do Tribunal de Justiça de Santa Catarina",
                 fonte="planilha da Contadoria Judicial Estadual do TJSC", cap="simples, por soma de pontos, sem capitalização", series="433 (IPCA), 188 (INPC), 4390 (Selic do mês) e 29543 (taxa legal)",
                 eq=["VC = VO × FC(fim) ÷ FC(início)", "J = VC × [P(fim) − P(início)] ÷ 100", "VA = VC + J"],
                 leg="em que: VO é o valor original; VC, o valor corrigido; FC, o fator de correção da planilha na data; P, os pontos acumulados da coluna de juros na data; J, os juros de mora; e VA, o valor atualizado."),
    "tjsp": dict(ref="tjsp_plan", nome="planilha de atualização monetária e juros moratórios do Tribunal de Justiça de São Paulo, com os fatores da Tabela Prática",
                 fonte="planilha e Tabela Prática do TJSP", cap="simples, por soma de percentuais, sem capitalização", series="",
                 eq=["VC = VO ÷ TP(início) × TP(fim)", "J = VC × P ÷ 100", "VA = VC + J"],
                 leg="em que: VO é o valor original; VC, o valor corrigido; TP, o fator da Tabela Prática no mês; P, a soma dos percentuais de juros do período; J, os juros de mora; e VA, o valor atualizado."),
    "tjpr": dict(ref="tjpr_cn", nome="média aritmética do INPC e do IGP-DI até 29/08/2024 e o IPCA depois, com as séries do Banco Central",
                 fonte="séries do Banco Central", cap="simples, por soma de percentuais, sem capitalização", series="188 (INPC), 190 (IGP-DI), 433 (IPCA), 4390 (Selic do mês) e 29543 (taxa legal)", eq=None, leg=None),
    "tjrs": dict(ref="tjrs_cn", nome="IPCA, contado por dia, com as séries do Banco Central",
                 fonte="séries do Banco Central", cap="simples, por soma de percentuais, sem capitalização", series="433 (IPCA), 4390 (Selic do mês) e 29543 (taxa legal)", eq=None, leg=None),
    "jf_civil": dict(ref="cjf", nome="Manual de Orientação de Procedimentos para os Cálculos na Justiça Federal, com as séries do Banco Central",
                     fonte="séries do Banco Central, na convenção do Manual de Cálculos da Justiça Federal", cap="simples, sem capitalização", series="7478 (IPCA-15), 4390 (Selic do mês) e 29543 (taxa legal)", eq=None, leg=None),
}
FORO["trabalho"] = dict(ref="tst713", nome="critério do Supremo Tribunal Federal e do Tribunal Superior do Trabalho, com as séries do Banco Central",
    fonte="séries do Banco Central", cap="simples, por soma de percentuais, sem capitalização", series="7478 (IPCA-15), 7811 (TR), 4390 (Selic do mês), 433 (IPCA) e 29543 (taxa legal)",
    eq=["VC = VO × (1 + e1) × ... × (1 + en) × (1 + i1) × ... × (1 + im)", "J = VC × (r1 + ... + rn + s1 + ... + sk + t1 + ... + tm)", "VA = VC + J"],
    leg="em que: VO é o valor original; e, a variação mensal do IPCA-E do vencimento à véspera do ajuizamento; i, a do IPCA desde 30/08/2024; VC, o valor corrigido; r, a TR de cada mês da fase anterior ao ajuizamento; s, a Selic de cada mês do ajuizamento a 29/08/2024; t, a taxa legal de cada mês desde 30/08/2024; J, os juros de mora; e VA, o valor atualizado. Nos meses incompletos, cada taxa entra na proporção dos dias.")
FORO["jf_fazenda"] = dict(FORO["jf_civil"], series="7478 (IPCA-15), 4390 (Selic do mês), 29543 (taxa legal) e 432 (meta Selic)", cap="simples dentro de cada período, com a consolidação de dezembro de 2021 que o manual manda fazer")
FORO["jf_fazenda"].update(eq=["VC1 = VO × (1 + i1) × ... × (1 + in)", "J1 = VC1 × (p1 + ... + pn)", "VA1 = (VC1 + J1) × (1 + s1 + ... + sn)", "VA = VA1 × G + VC1 × G × (t1 + ... + tn)"],
    leg="em que: VO é o valor original; i, a variação mensal do IPCA-15 até novembro de 2021; VC1, o valor corrigido; p, os juros mensais da poupança; J1, os juros até a consolidação; s, a Selic de cada mês de dezembro de 2021 a agosto de 2025; VA1, o valor nessa última data; G, o produto do IPCA-15 desde setembro de 2025; t, a taxa legal de cada mês desde então; e VA, o valor atualizado.")
_INICIO = "em que: VO é o valor original; i, a variação mensal do IPCA-15 até novembro de 2021; VC1, o valor corrigido; p, os juros mensais da poupança; J1, os juros até a consolidação; s, a Selic de cada mês desde dezembro de 2021"
FAZENDA_DEPOIS = {
    "selic_mantida": (["VA = (VC1 + J1) × (1 + s1 + ... + sn)"], _INICIO + "; e VA, o valor atualizado."),
    "poupanca_retomada": (["VA1 = (VC1 + J1) × (1 + s1 + ... + sn)", "VA = VA1 × G + VC1 × G × (q1 + ... + qn)"], _INICIO + " até agosto de 2025; VA1, o valor nessa última data; G, o produto do IPCA-15 desde setembro de 2025; q, os juros mensais da poupança desde então; e VA, o valor atualizado."),
    "ipca_2_ao_ano": (["VA1 = (VC1 + J1) × (1 + s1 + ... + sn)", "VA = VA1 × H + VC1 × H × n ÷ 600, ou VA1 × (1 + z1 + ... + zn), se for menor"], _INICIO + " até agosto de 2025; VA1, o valor nessa última data; H, o produto do IPCA desde setembro de 2025; n, o número de meses desde então; z, a Selic de cada um deles; e VA, o valor atualizado."),
}
_PARTES = "em que: VO é o valor original; e, a variação mensal do IPCA-E do vencimento à véspera do ajuizamento; i, a do IPCA desde 30/08/2024; VC, o valor corrigido; r, a TR de cada mês da fase anterior ao ajuizamento; s, a Selic de cada mês do ajuizamento a 29/08/2024; {t}; J, os juros de mora; e VA, o valor atualizado. Nos meses incompletos, cada taxa entra na proporção dos dias."
_LEGAL = "t, a taxa legal de cada mês desde 30/08/2024"
_VC = "VC = VO × (1 + e1) × ... × (1 + en) × (1 + i1) × ... × (1 + im)"
TRABALHO_OUTRAS = {
    "selic_composta": ([_VC, "J = VC × [r1 + ... + rn + (1 + s1) × ... × (1 + sk) − 1 + t1 + ... + tm]", "VA = VC + J"], _PARTES.format(t=_LEGAL), "simples, salvo a Selic do ajuizamento a 29/08/2024, que se capitaliza mês a mês"),
    "trd_composta": ([_VC, "J = VC × [(1 + r1) × ... × (1 + rn) − 1 + s1 + ... + sk + t1 + ... + tm]", "VA = VC + J"], _PARTES.format(t=_LEGAL), "simples, salvo a TR da fase anterior ao ajuizamento, que se capitaliza mês a mês"),
    "selic_menos_ipca": ([_VC, "J = VC × (r1 + ... + rn + s1 + ... + sk + t1 + ... + tm)", "VA = VC + J"], _PARTES.format(t="t, a Selic de cada mês desde 30/08/2024 menos o IPCA do mesmo mês, nunca abaixo de zero"), "simples, por soma de percentuais, sem capitalização"),
}
_LEG_TITULO = "em que: VO é o valor original; VC, o valor corrigido; i1 a in, a variação {ind} em cada mês, proporcional aos dias quando o mês é parcial; m, o número de meses do ajuizamento ao corte, com fração; J, os juros de mora; e VA, o valor atualizado."
_EQ_TITULO = ["VC = VO × (1 + i1) × (1 + i2) × ... × (1 + in)", "J = VC × m ÷ 100", "VA = VC + J"]
TRABALHO_TITULO = {"titulo_tr_1": ("TR", _EQ_TITULO, _LEG_TITULO.format(ind="da TR")), "titulo_ipcae_1": ("IPCA-E", _EQ_TITULO, _LEG_TITULO.format(ind="do IPCA-E"))}
EQ_SERIES = ["VC = VO × (1 + i1) × (1 + i2) × ... × (1 + in)", "J = VC × (t1 + t2 + ... + tn)", "VA = VC + J"]
LEG_CHEIOS = "em que: VO é o valor original; VC, o valor corrigido; i1 a in, a variação do índice em cada mês, do mês do termo inicial ao mês anterior ao do termo final, sem rateio por dia; t1 a tn, a taxa de juros de cada mês, proporcional aos dias quando o mês é parcial; J, os juros de mora; e VA, o valor atualizado."
LEG_SERIES = "em que: VO é o valor original; VC, o valor corrigido; i1 a in, a variação do índice em cada mês, proporcional aos dias quando o mês é parcial; t1 a tn, a taxa de juros de cada mês, na mesma proporção; J, os juros de mora; e VA, o valor atualizado."


def instalada(fonte):
    """True ou False conforme a fonte esteja no computador; None quando não há como saber."""
    if sys.platform == "win32":
        import winreg
        for raiz in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
            try:
                with winreg.OpenKey(raiz, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts") as k:
                    if any(winreg.EnumValue(k, i)[0].lower().startswith(fonte.lower()) for i in range(winreg.QueryInfoKey(k)[1])):
                        return True
            except OSError:
                pass
        return False
    if not shutil.which("fc-list"):
        return None
    r = subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True, errors="replace")
    return any(fonte.lower() == f.strip().lower() for l in r.stdout.splitlines() for f in l.split(","))


def para_pdf(docx):
    """Converte o .docx em PDF pelo Word (Windows) ou pelo LibreOffice. Devolve o caminho do PDF ou None."""
    import tempfile
    docx = os.path.abspath(docx); pdf = os.path.splitext(docx)[0] + ".pdf"
    if os.path.exists(pdf):
        os.remove(pdf)
    if sys.platform == "win32":
        ps = ("$w = New-Object -ComObject Word.Application; $w.Visible = $false; try { $d = $w.Documents.Open('%s', $false, $true); "
              "$d.ExportAsFixedFormat('%s', 17); $d.Close(0) } finally { $w.Quit() }") % (docx.replace("'", "''"), pdf.replace("'", "''"))
        try:
            subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, timeout=180)
        except Exception:
            pass
        if os.path.exists(pdf):
            return pdf
    lo = shutil.which("soffice") or shutil.which("libreoffice")
    for c in (os.path.join(os.environ.get("ProgramFiles", ""), "LibreOffice", "program", "soffice.exe"), "/usr/bin/soffice", "/Applications/LibreOffice.app/Contents/MacOS/soffice"):
        lo = lo or (c if os.path.exists(c) else None)
    if lo:
        pasta = tempfile.mkdtemp(prefix="lo_perfil_")
        try:
            subprocess.run([lo, "-env:UserInstallation=file:///" + pasta.replace("\\", "/").lstrip("/"), "--headless", "--convert-to", "pdf", "--outdir", os.path.dirname(docx), docx], capture_output=True, timeout=240)
        except Exception:
            pass
        shutil.rmtree(pasta, ignore_errors=True)
    return pdf if os.path.exists(pdf) else None


class Doc:
    def __init__(self, fonte, corpo=13, rodape=""):
        self.d, self.fonte, self.corpo = Document(), fonte, corpo
        self.ordem, self.nt, self.nq, self.neq, self.usados = [], 0, 0, 0, {}
        s = self.d.sections[0]
        s.page_width, s.page_height = Cm(21), Cm(29.7)
        s.top_margin = s.left_margin = Cm(3); s.bottom_margin = s.right_margin = Cm(2)
        n = self.d.styles["Normal"]; n.font.name = fonte; n.font.size = Pt(corpo)
        rf = n.element.get_or_add_rPr().get_or_add_rFonts()
        for e in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rf.set(qn(e), fonte)
        for i in (1, 2):
            h = self.d.styles[f"Heading {i}"]; h.font.name = fonte; h.font.size = Pt(corpo); h.font.bold = True
            h.font.color.rgb = RGBColor(0, 0, 0)
            r = h.element.get_or_add_rPr().get_or_add_rFonts()
            for e in list(r.attrib):
                del r.attrib[e]
            for e in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
                r.set(qn(e), fonte)
        s.different_first_page_header_footer = True
        p = s.header.paragraphs[0]; p.alignment = AL.RIGHT
        self.campo(p, "PAGE", 10)
        for f in (s.footer, s.first_page_footer):
            q = f.paragraphs[0]; q.alignment = AL.CENTER; self.run(q, rodape, 9)

    def campo(self, p, instr, tam):
        for t, x in (("begin", None), (None, instr), ("end", None)):
            r = p.add_run(); r.font.size = Pt(tam)
            if t:
                e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), t)
            else:
                e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = x
            r._r.append(e)

    def ref(self, m):
        k = m.group(1)
        if k not in self.ordem:
            self.ordem.append(k)
        return f"[{self.ordem.index(k) + 1}]"

    def run(self, p, txt, tam=None, neg=False, versal=False):
        txt = re.sub(r"\[\[(\w+)\]\]", self.ref, txt)
        txt = re.sub(r"(R\$|n\.º|arts?\.|§|inc\.|item|Tabela|itens) (?=[\d(])", "\\1\u00a0", txt)
        for tk in re.split(r"(\*\*.+?\*\*|\*[^*]+?\*)", txt):
            if not tk:
                continue
            b, i = neg, False
            if tk.startswith("**"):
                tk, b = tk[2:-2], True
            elif tk.startswith("*") and tk.endswith("*") and len(tk) > 2:
                tk, i = tk[1:-1], True
            for q, pedaco in enumerate(SIGLAS.split(tk) if versal and not i else [tk]):
                if not pedaco:
                    continue
                partes = [(pedaco, False)] if q % 2 == 0 else [("i", False), (pedaco[1:].lower(), True)] if pedaco[0] == "i" else [(pedaco.lower(), True)]
                for t, sc in partes:
                    r = p.add_run(t); r.bold = b or None; r.italic = i or None; r.font.small_caps = sc or None
                    if tam:
                        r.font.size = Pt(tam)

    def par(self, txt, al=AL.JUSTIFY, recuo=1.25, esq=0, antes=0, depois=0, tam=None, neg=False, simples=False, junto=False, versal=True):
        p = self.d.add_paragraph(); f = p.paragraph_format
        f.alignment = al; f.first_line_indent = Cm(recuo); f.left_indent = Cm(esq)
        f.space_before = Pt(antes); f.space_after = Pt(depois); f.keep_with_next = junto
        f.line_spacing_rule = WD_LINE_SPACING.SINGLE if simples else WD_LINE_SPACING.ONE_POINT_FIVE
        f.widow_control = True
        self.run(p, txt, tam, neg, versal)
        return p

    def capitular(self, p):
        """Letra inicial em duas linhas, em quadro próprio, como o Word grava."""
        r0 = p.runs[0]; letra, r0.text = r0.text[0], r0.text[1:]
        c = p.insert_paragraph_before(); f = c.paragraph_format
        f.line_spacing_rule = WD_LINE_SPACING.EXACTLY; f.line_spacing = Pt(self.corpo * 3.4); f.space_after = Pt(0)
        r = c.add_run(letra); r.font.size = Pt(self.corpo * 3.5)
        q = OxmlElement("w:framePr")
        for a, v in (("dropCap", "drop"), ("lines", "2"), ("hSpace", "57"), ("wrap", "around"), ("vAnchor", "text"), ("hAnchor", "text")):
            q.set(qn(f"w:{a}"), v)
        c._p.get_or_add_pPr().insert(0, q)
        p.paragraph_format.first_line_indent = Cm(0)

    def tit(self, txt, n=1):
        p = self.d.add_heading(level=n); self.run(p, txt)
        f = p.paragraph_format; f.space_before = Pt(16 if n == 1 else 10); f.space_after = Pt(8 if n == 1 else 5); f.keep_with_next = True

    def eq(self, linhas, leg):
        for l in linhas:
            self.neq += 1
            p = self.d.add_paragraph(); f = p.paragraph_format
            f.space_before = f.space_after = Pt(3); f.left_indent = Cm(1.25); f.keep_with_next = True
            f.tab_stops.add_tab_stop(Cm(16), WD_TAB_ALIGNMENT.RIGHT)
            self.run(p, l + f"\t({self.neq})")
        self.par(leg, recuo=0, depois=6, antes=3)

    def tab(self, titulo, linhas, fonte, larg, num_de=1, total=False, tipo="TABELA", tam=9.5, chave=None):
        """linhas[0] é o cabeçalho; colunas a partir de num_de alinham à direita; total destaca a última linha."""
        if titulo:
            if tipo == "TABELA":
                self.nt += 1; n = self.nt
            else:
                self.nq += 1; n = self.nq
            if chave:
                self.usados[chave] = n
            self.par(f"**{tipo} {n}** — {titulo}", AL.LEFT, 0, antes=8, depois=3, tam=10.5, simples=True, junto=True)
        # largura de cada coluna pela maior palavra ou número dela, para que nenhum valor quebre no meio; se nem assim couber, a letra diminui
        texto = lambda x: re.sub(r"\*\*|\[\[\w+\]\]", "", str(x))
        while True:
            pede = [max(max((len(w) for w in texto(l[c]).split()), default=0) for l in linhas) * tam * 0.55 / 28.35 + 0.42 for c in range(len(larg))]
            if sum(pede) <= sum(larg) or tam <= 6.5:
                break
            tam -= 0.5
        if any(p > w for p, w in zip(pede, larg)) and sum(pede) <= sum(larg):
            folga = [max(w - p, 0) for p, w in zip(pede, larg)]; sobra = sum(larg) - sum(max(p, w) for p, w in zip(pede, larg))
            larg = [max(p, w) + (sobra * f / sum(folga) if sum(folga) else 0) for p, w, f in zip(pede, larg, folga)]
        t = self.d.add_table(len(linhas), len(linhas[0]))
        for g, w in zip(t.columns, larg):
            g.width = Cm(w)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
        pr = t._tbl.tblPr
        bd = OxmlElement("w:tblBorders")
        for nome, sz, cor in (("top", 10, "000000"), ("bottom", 10, "000000"), ("insideH", 2, "BFBFBF")):
            b = OxmlElement(f"w:{nome}")
            for a, v in (("val", "single"), ("sz", str(sz)), ("space", "0"), ("color", cor)):
                b.set(qn(f"w:{a}"), v)
            bd.append(b)
        pr.append(bd)
        for i, l in enumerate(linhas):
            tr = t.rows[i]._tr.get_or_add_trPr()
            e = OxmlElement("w:cantSplit"); tr.append(e)
            if i == 0:
                tr.append(OxmlElement("w:tblHeader"))
            ult = total and i == len(linhas) - 1
            for c, x in enumerate(l):
                cel = t.cell(i, c); cel.width = Cm(larg[c])
                if i == 0 or ult:
                    sh = OxmlElement("w:shd")
                    for a, v in (("val", "clear"), ("color", "auto"), ("fill", "E7E6E6" if i == 0 else "F2F2F2")):
                        sh.set(qn(f"w:{a}"), v)
                    cel._tc.get_or_add_tcPr().append(sh)
                p = cel.paragraphs[0]; f = p.paragraph_format
                f.space_before = f.space_after = Pt(2); f.line_spacing = 1.0
                f.alignment = AL.RIGHT if c >= num_de else AL.LEFT
                f.keep_with_next = (i < len(linhas) - 1 or bool(fonte)) and (len(linhas) <= 14 or i == 0 or i >= len(linhas) - 3)
                self.run(p, str(x) or "\u00a0", tam, neg=(i == 0 or ult), versal=True)
        self.par(f"Fonte: {fonte}." if fonte else "", AL.LEFT, 0, antes=3, depois=10, tam=9.5, simples=True)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("caso"); ap.add_argument("--resultado"); ap.add_argument("--saida"); ap.add_argument("--fonte"); ap.add_argument("--sem-pdf", action="store_true")
    a = ap.parse_args()
    a.fonte = a.fonte or next((f for f in FONTES if instalada(f)), FONTES[0])
    if a.fonte not in FONTES[:2] or instalada(a.fonte) is False:
        print(f"AVISO a EB Garamond não está instalada, e o documento sai em {a.fonte}: instalar a EB Garamond, que é livre (https://fonts.google.com/specimen/EB+Garamond), e gerar de novo")
    base = a.saida or os.path.dirname(os.path.abspath(a.caso)); os.makedirs(base, exist_ok=True)
    try:
        cfg = json.load(open(a.caso, encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        print(f"RECUSADO: não leu {a.caso}: {e}", file=sys.stderr); sys.exit(2)
    arq_res = a.resultado or os.path.join(base, "resultado.json")
    if not os.path.isfile(arq_res):
        print(f"RECUSADO: não há {arq_res}; rode antes calcular.py sobre o mesmo arquivo do caso, com a mesma pasta de saída", file=sys.stderr); sys.exit(2)
    try:
        res = json.load(open(arq_res, encoding="utf-8")); integro = res.get("resultado_sha256") == selo(res)
    except (ValueError, AttributeError):
        integro = False
    if not integro:
        print("RECUSADO: resultado.json foi alterado depois do cálculo ou está truncado; rode calcular.py de novo", file=sys.stderr); sys.exit(2)
    if res.get("entrada_sha256") != impressao(cfg):
        print("RECUSADO: resultado.json não saiu deste caso.json: o número do processo ou algum dado da conta mudou depois do cálculo; rode calcular.py de novo", file=sys.stderr); sys.exit(2)
    if res.get("graves") and not str(cfg.get("avisos_conferidos") or "").strip():
        print('RECUSADO: há aviso que muda o uso da conta. Resolva a causa e recalcule, ou diga em "avisos_conferidos", em caso.json, o que foi conferido em cada um:', file=sys.stderr)
        for g in res["graves"]:
            print("  -", g, file=sys.stderr)
        sys.exit(2)
    m = cfg.get("memorial") or {}
    obrig = ["processo", "juizo", "credor", "devedor", "patrono", "titulo_executivo", "titulo_referencia", "sintese",
             "criterio_transcricao", "criterio_local", "analise_criterio", "local", "data"]
    faltam = [k for k in obrig if not m.get(k)]
    if faltam:
        print('RECUSADO: faltam em "memorial": ' + ", ".join(faltam), file=sys.stderr); sys.exit(2)
    for k in ("credor", "devedor", "patrono"):
        if not isinstance(m[k], dict) or not m[k].get("nome") or (k == "patrono" and not m[k].get("oab")):
            print(f'RECUSADO: "{k}", em "memorial", é um objeto com "nome"' + (' e "oab"' if k == "patrono" else ' e "documento"'), file=sys.stderr); sys.exit(2)
    try:
        dt.date.fromisoformat(str(m["data"]))
    except ValueError:
        print(f'RECUSADO: a data do memorial, {m["data"]}, não existe no calendário ou não está na forma AAAA-MM-DD', file=sys.stderr); sys.exit(2)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(m["data"])) or m["data"] < cfg["corte"]:
        print(f'RECUSADO: a data do memorial, {m["data"]}, tem de vir na forma AAAA-MM-DD e não pode ser anterior ao corte, {cfg["corte"]}', file=sys.stderr); sys.exit(2)
    F = dict(FORO[cfg["foro"]]); foro = cfg["foro"]
    ind_rs = cfg.get("indice_ate_2024", "IPCA")
    if foro == "tjrs" and ind_rs != "IPCA":
        F["nome"] = f"{ind_rs} até 29/08/2024 e IPCA depois, contados por dia, com as séries do Banco Central"
        F["series"] = {"IGP-M": "189 (IGP-M)", "INPC": "188 (INPC)"}[ind_rs] + ", " + F["series"]

    def dif(x):
        return "0,00" if abs(x) < 0.005 else brl(x) if x > 0 else f"({brl(-x)})"
    ind_pr = cfg.get("indice_ate_2024") if foro == "tjpr" else None
    if foro == "tjpr":
        cod = {"INPC": "188 (INPC)", "IGP-M": "189 (IGP-M)", "IPCA": ""}.get(ind_pr)
        ate_pr = "julho de 2024 e o IPCA desde agosto" if (res.get("contagem") or {}).get("adotada") == "meses_cheios" else "29/08/2024 e o IPCA depois"
        F["nome"] = f"{'média aritmética do INPC e do IGP-DI' if not ind_pr else ind_pr} até {ate_pr}, com as séries do Banco Central" if ind_pr != "IPCA" else "IPCA, com as séries do Banco Central"
        if ind_pr:
            F["series"] = (cod + ", " if cod else "") + "433 (IPCA), 4390 (Selic do mês) e 29543 (taxa legal)"
    completar = []
    fazenda = foro == "jf_fazenda"; artigo = "534" if fazenda else "524"

    def doc_de(x, papel):
        if not x.get("documento"):
            completar.append(f"CPF ou CNPJ do {papel} (art. {artigo}, I, do CPC)")
        return x.get("documento") or FALTA
    cd, dd = doc_de(m["credor"], "credor"), doc_de(m["devedor"], "devedor")
    versao = m.get("versao_ferramenta")
    if foro in ("tjsc", "tjsp") and not versao:
        completar.append("versão da planilha do tribunal"); versao = FALTA
    refs = dict(REFS, titulo=m["titulo_referencia"], **m.get("referencias_extras", {}))
    refs["sgs"] = refs["sgs"].format(series=F["series"]); refs[F["ref"]] = refs[F["ref"]].replace("{versao}", str(versao))
    corte = br(res["corte"]); nome_leit = res["nomes_leituras"]
    D = Doc(a.fonte, rodape=f"Memorial de cálculo, processo n.º {m['processo']}")
    fj = {"tjsc": "tjsc_plan", "tjsp": "tjsp_plan"}.get(foro, "sgs")
    F_FONTE = F["fonte"] + f" [[{fj}]]"

    D.par("MEMORIAL DE CÁLCULO", AL.CENTER, 0, depois=2, tam=15, neg=True, simples=True)
    D.par(m.get("subtitulo", "Demonstrativo discriminado e atualizado do crédito"), AL.CENTER, 0, depois=12, tam=12, simples=True)
    D.tab(None, [["Elemento", "Informação"], ["Processo", f"n.º {m['processo']}, {re.sub(r'^[ao] ', '', m['juizo'])}"],
                 ["Credor", f"{m['credor']['nome']}, {cd}"], ["Devedor", f"{m['devedor']['nome']}, {dd}"],
                 ["Título", m["titulo_executivo"] + " [[titulo]]"]] + ([["Ajuizamento", br(cfg["ajuizamento"])]] if foro == "trabalho" else []) + [ ["Data de corte", f"{corte}, com todos os índices já publicados até ela"],
                 ["Responsável", f"{m['patrono']['nome']}, {m['patrono']['oab']}"]], None, [3.5, 12.5], num_de=9, tam=10.5)
    D.par("Este memorial é da parte credora e segue, por analogia, o item 58 da NBC TP 01 (R2), do Conselho Federal de Contabilidade [[nbc]]. "
          "Não é laudo pericial nem parecer de assistente técnico, que a lei reserva a contador registrado [[dl9295]].", recuo=0, depois=8, tam=10.5, simples=True)

    # resumo
    def marcos(i, k):
        s = {l[k] for l in i["linhas"]}
        if s == {None} or len(s) == 1:
            return "não corre" if s == {None} else br(next(iter(s)))
        m0 = i["marcos"][k[7:]]
        return "cada parcela" if m0 == "parcela" else f"{br(m0)}, ou o vencimento da parcela, se posterior"
    li = [["Verba", "Valor original (R$)", "Correção desde", "Juros desde", "Valor atualizado (R$)"]]
    for i in res["verbas"]:
        li.append([i["nome"], brl(i["totais"]["original"]), marcos(i, "inicio_correcao"), marcos(i, "inicio_juros"), brl(i["totais"]["total"])])
    if res.get("pagamentos"):
        li.append(["Pagamentos abatidos, com os encargos que deixaram de correr (item 7)", "", "", "", f"({brl(round(res['condenacao'] - res['saldo_condenacao'] + res.get('abatido_em_honorarios_e_custas', 0.0) + (res.get('art523') or {}).get('abatido', 0.0), 2))})"])
    if res.get("honorarios"):
        li.append([f"Honorários de {pct(res['honorarios']['percentual'])}%", "", "", "", brl(res["honorarios"]["valor"])])
    for q in res.get("custas", []):
        li.append([q.get("descricao", "Custas"), brl(float(q["valor"])), br(q["data"]), "não corre", brl(q["corrigido"])])
    if res.get("multa523"):
        li.append(["Multa de 10%, art. 523, § 1º, do CPC", "", "", "", brl(res["multa523"])])
    if res.get("honorarios523"):
        li.append(["Honorários de 10%, art. 523, § 1º, do CPC", "", "", "", brl(res["honorarios523"])])
    li.append([f"Total em {corte}", "", "", "", brl(res["total"])])
    D.tab(f"Resumo do crédito atualizado até {corte}", li, F_FONTE, [5.6, 2.6, 2.5, 2.5, 2.8], total=True)

    D.tit("1 IDENTIFICAÇÃO DO PROCESSO E DAS PARTES")
    ident = D.par(m.get("identificacao") or f"O processo n.º {m['processo']} corre perante {m['juizo']}. A parte credora é {m['credor']['nome']} ({cd}), e a devedora, {m['devedor']['nome']} ({dd}). "
          f"Subscreve este memorial, pela parte credora, {m['patrono']['nome']} ({m['patrono']['oab']}).")
    D.capitular(ident)
    D.tit("2 SÍNTESE DO CASO")
    for t in m["sintese"] if isinstance(m["sintese"], list) else [m["sintese"]]:
        D.par(t)
    D.tit("3 OBJETO E OBJETIVO")
    D.par(f"O objeto deste memorial é a atualização do crédito até {corte}, pelos critérios do título [[titulo]]. O objetivo é apresentar " + ("a conta de que trata o art. 879 da Consolidação das Leis do Trabalho [[clt]], " if foro == "trabalho" else f"o demonstrativo discriminado que o art. {artigo} do Código de Processo Civil [[cpc]] exige, ") + "com fonte oficial declarada, de modo que qualquer pessoa possa refazer a conta.")
    D.tit("4 CRITÉRIO DO TÍTULO")
    D.par(f"O critério de correção e de juros está {m['criterio_local']} [[titulo]], nestes termos:", depois=6)
    D.par("“" + m["criterio_transcricao"].strip("\"“”") + "”", recuo=0, esq=4, depois=8, tam=D.corpo - 1, simples=True, versal=False)
    for t in m["analise_criterio"] if isinstance(m["analise_criterio"], list) else [m["analise_criterio"]]:
        D.par(t)

    D.tit("5 METODOLOGIA E FONTES")
    D.tit("5.1 Ferramenta e fórmula", 2)
    lidas = {i["leitura"] for i in res["verbas"]}
    por_trecho = bool(lidas & {"trecho_a_trecho", "selic_integral", "tema1368", "tema1368_selic_cheia"})     # leituras em que a correção pára onde a Selic corre
    nos_trechos = ", nos trechos indicados no item 5.2" if por_trecho else ""
    leit0 = res["leitura"]
    velhos = fazenda and any(l["inicio_juros"] and l["inicio_juros"] < "2009-07-01" for i in res["verbas"] for l in i["linhas"])
    ANTES_2009 = "" if not velhos else " Até junho de 2009, os juros são de 0,5% ao mês, por ser crédito de servidor público." if cfg.get("natureza") == "servidor_publico" else " Do início dos juros a junho de 2009, corre só a Selic, sem o IPCA-E, que o manual não soma a ela."
    if foro == "trabalho" and leit0 in TRABALHO_TITULO:
        F["eq"], F["leg"] = TRABALHO_TITULO[leit0][1], TRABALHO_TITULO[leit0][2]
    elif foro == "trabalho" and leit0 in TRABALHO_OUTRAS:
        F["eq"], F["leg"], F["cap"] = TRABALHO_OUTRAS[leit0]
    tarde = foro == "trabalho" and leit0 not in TRABALHO_TITULO and cfg.get("ajuizamento", "") >= "2024-08-30"
    if tarde:                                   # ação posterior a 29/08/2024: não há fase da Selic
        F["eq"] = [x.replace(" + s1 + ... + sk", "") for x in F["eq"]]
        F["leg"] = F["leg"].replace("desde 30/08/2024", "desde o ajuizamento").replace(" s, a Selic de cada mês do ajuizamento a 29/08/2024;", "")
    abre = {"tjsc": f"A conta usa a {F['nome']}, versão {versao} [[tjsc_plan]], cujo índice de correção, o iCGJ, é o INPC até 29/08/2024 e, desde 30/08/2024, o IPCA, que o art. 389, parágrafo único, do Código Civil [[cc]] manda aplicar, como informa a própria Contadoria [[tjsc_nota]]." + (f" Nos trechos anteriores a 30/08/2024 em que só corre correção, usa-se o {cfg['indice_isolado']}, índice que o título fixou, também pela coluna da planilha." if cfg.get("indice_isolado", "ICGJ") != "ICGJ" else ""),
            "tjsp": f"A conta usa a {F['nome']}, versão {versao} [[tjsp_plan]]. A Tabela Prática é composta pelo INPC até o fator de agosto de 2024 e pelo IPCA-15 desde o fator de setembro de 2024 [[tjsp_tab]].",
            "tjpr": ("Onde a correção corre separada dos juros, na forma do item 5.2, usa-se" if por_trecho else "A correção monetária usa") + (f" o {F['nome']} [[sgs]], índice que o título fixou." if ind_pr else f" a {F['nome']} [[sgs]], porque câmaras do Tribunal de Justiça do Paraná aplicam a média do Decreto n.º 1.544/1995 [[dec1544]] quando o título não fixa índice.") + f" O demonstrativo traz os dados que o art. 130 do Código de Normas do Foro Judicial [[tjpr_cn]] exige: índices, percentuais e forma dos juros, número do processo, partes, responsável e data.",
            "tjrs": "A correção monetária" + (", nos trechos em que corre separada dos juros (item 5.2)," if por_trecho else "") + f" usa o {F['nome']} [[sgs]]. Os arts. 507 e 508 da Consolidação Normativa Judicial [[tjrs_cn]] mandam aplicar o IPCA, por dia, quando o processo não define outro índice, e o critério que o título fixou está no item 4.",
            "trabalho": f"A conta segue o título, que transitou em julgado com índice e juros próprios: {TRABALHO_TITULO[leit0][0]} desde o vencimento de cada parcela e 1% ao mês desde o ajuizamento, em {br(cfg['ajuizamento'])}, com as séries do Banco Central [[sgs]]. O Supremo Tribunal Federal preservou o título assim formado [[adc58]]. A conta vai em PDF, como pede a regra nacional do processo eletrônico trabalhista [[csjt185]]." if leit0 in TRABALHO_TITULO else f"A conta segue o {F['nome']} [[sgs]]. Na fase anterior ao ajuizamento, corre o IPCA-E com os juros do art. 39, *caput*, da Lei n.º 8.177/1991 [[lei8177]], como decidiu o Supremo Tribunal Federal [[adc58]]; do ajuizamento, em {br(cfg.get('ajuizamento', res['corte']))}, " + ("em diante, o IPCA e " if tarde else "até 29/08/2024, só a Selic; desde 30/08/2024, o IPCA e ") + ("juros pela Selic menos o IPCA do mesmo mês" if leit0 == "selic_menos_ipca" else "a taxa legal") + ", na forma fixada pelo Tribunal Superior do Trabalho [[tst713]]. A conta vai em PDF, como pede a regra nacional do processo eletrônico trabalhista [[csjt185]].",
            "jf_civil": f"A conta segue o {F['nome']} [[cjf]] [[sgs]], para devedor que não é Fazenda Pública: a variação de cada mês aplica-se no mês seguinte, a Selic não se soma à correção e, desde setembro de 2024, correm o IPCA-15 e a taxa legal.",
            "jf_fazenda": f"A conta segue o {F['nome']} [[cjf]] [[sgs]], para devedor Fazenda Pública: IPCA-E e juros da poupança até dezembro de 2021, consolidação nesse mês, Selic simples até agosto de 2025 e, desde setembro de 2025, " + {"manual": "IPCA-E com taxa legal sobre o principal." + ANTES_2009, "selic_mantida": "ainda a Selic, e não o regime que o manual adota desde então." + ANTES_2009, "poupanca_retomada": "IPCA-E com juros da poupança sobre o principal, e não a taxa legal que o manual adota." + ANTES_2009, "ipca_2_ao_ano": "IPCA com juros de 2% ao ano sobre o principal, limitados à Selic, e não o regime que o manual adota." + ANTES_2009}.get(res["leitura"], "")}[foro]
    D.par(abre)
    if foro in ("tjpr", "tjrs", "tjsc", "tjsp", "trabalho") and not lidas <= {"um_por_cento_ate_o_corte", "titulo_tr_1", "titulo_ipcae_1", "selic_menos_ipca"}:
        D.par("A taxa legal do art. 406 do Código Civil [[cc]] corresponde à Selic deduzida da inflação, com resultado negativo igual a zero, na forma da Resolução CMN n.º 5.171/2024 [[cmn]], e vale desde 30/08/2024.")
    cheios = foro == "tjpr" and (res.get("contagem") or {}).get("adotada") == "meses_cheios"
    if foro == "tjpr":
        D.par("A correção conta meses cheios, do mês do termo inicial ao mês anterior ao do termo final, que é o modo como a contadoria do tribunal faz a conta, " + ("" if ind_pr == "IPCA" else f"de modo que {'o ' + ind_pr if ind_pr else 'a média'} vai até julho de 2024 e o IPCA corre desde agosto inteiro; ") + "os juros contam-se por dia." if cheios
              else "A correção e os juros contam-se por dia, com o índice e a taxa do primeiro e do último mês na proporção dos dias.")
    if fazenda and res["leitura"] in FAZENDA_DEPOIS:
        eq, troca = FAZENDA_DEPOIS[res["leitura"]]
        F["eq"] = F["eq"][:2] + eq; F["leg"] = troca
        if res["leitura"] == "ipca_2_ao_ano":
            F["series"] = "7478 (IPCA-15), 433 (IPCA), 4390 (Selic do mês) e 432 (meta Selic)"; refs["sgs"] = REFS["sgs"].format(series=F["series"])
    D.eq(F["eq"] or EQ_SERIES, F["leg"] or (LEG_CHEIOS if cheios else LEG_SERIES))
    D.tit("5.2 Leitura do título adotada", 2)
    usadas = []
    for i in res["verbas"]:
        if i["leitura"] not in usadas:
            usadas.append(i["leitura"])
    for k in usadas:
        vs = [i["nome"] for i in res["verbas"] if i["leitura"] == k]
        extra = " A Selic anterior a 30/08/2024 segue o Tema 1.368 do Superior Tribunal de Justiça [[t1368]]." if k in ("trecho_a_trecho", "selic_integral", "selic_deduzida", "tema1368", "tema1368_selic_cheia", "selic_linearizada", "selic_menos_correcao") else ""
        if k in ("um_por_cento", "cc02"):
            extra = " Desde 30/08/2024, os juros seguem a taxa legal, que a Lei n.º 14.905/2024 pôs no art. 406 do Código Civil [[cc]]."
        if k == "um_por_cento_ate_o_corte":
            extra = " A taxa é a que o título fixou, e corre em todo o período, até o corte, por força da coisa julgada (art. 502 do Código de Processo Civil [[cpc]])."
        if foro in ("tjsc", "tjsp", "tjpr", "tjrs") and k != "um_por_cento_ate_o_corte" and any(l["inicio_juros"] and l["inicio_juros"] < "2003-01-11" for i in res["verbas"] if i["leitura"] == k for l in i["linhas"]):
            extra += " Até 10/01/2003, os juros são de 0,5% ao mês, a taxa legal do Código Civil de 1916, e a correção corre ao lado deles."
        D.par(f"{'Em' if len(usadas) > 1 else 'Em todas as verbas'}{' ' + ' e '.join(vs) if len(usadas) > 1 else ''}, aplica-se: {nome_leit[k]}.{extra}")
    D.tit("5.3 Regime dos juros e data de corte", 2)
    D.par(f"Os juros são de regime {F['cap']}. O corte é {corte}, data até a qual todos os índices estão publicados; os encargos posteriores a ela não estão nesta conta, que se refaz na data do pagamento.")

    D.tit("6 DILIGÊNCIAS")
    for t in m.get("diligencias") or ["Os valores e as datas das parcelas saem do título [[titulo]] e dos documentos dos autos. A conta foi feita por programa, sobre as fontes indicadas no item 5."]:
        D.par(t)

    D.tit("7 CÁLCULO"); n7 = 0
    for i in res["verbas"]:
        n7 += 1; D.tit(f"7.{n7} {i['nome']}", 2); ls = i["linhas"]
        D.par(f"A verba tem {'uma parcela' if len(ls) == 1 else f'{len(ls)} parcelas'}, no valor original de R$ {brl(i['totais']['original'])}. Atualizada até {corte}, soma **R$ {brl(i['totais']['total'])}**.")
        if len(ls) > 12:
            g = {}
            for l in ls:
                x = g.setdefault(l["data"][:4], [0, 0.0, 0.0, 0.0, 0.0]); x[0] += 1
                for q, k in enumerate(("original", "corrigido", "juros", "total")):
                    x[q + 1] = round(x[q + 1] + l[k], 2)
            t = [["Ano", "Parcelas", "Original (R$)", "Corrigido (R$)", "Juros (R$)", "Atualizado (R$)"]] + [[k, str(x[0])] + [brl(z) for z in x[1:]] for k, x in sorted(g.items())]
            w = [2.2, 2, 2.9, 2.9, 2.9, 3.1]
            t.append(["Total", str(len(ls))] + [brl(i["totais"][k]) for k in ("original", "corrigido", "juros", "total")])
        else:
            t = [["Parcela", "Original (R$)", "Fator", "Corrigido (R$)", "Juros (%)", "Juros (R$)", "Atualizado (R$)"]]
            t += [[br(l["data"]), brl(l["original"]), num(l["corrigido"] / l["original"], 6) if l["original"] else "", brl(l["corrigido"]), num(l["pontos"]), brl(l["juros"]), brl(l["total"])] for l in ls]
            t.append(["Total", brl(i["totais"]["original"]), "", brl(i["totais"]["corrigido"]), "", brl(i["totais"]["juros"]), brl(i["totais"]["total"])])
            w = [2.3, 2.3, 1.9, 2.4, 2.0, 2.4, 2.7]
        D.tab(f"{i['nome']}, {'por ano' if len(ls) > 12 else 'por parcela'}, até {corte}", t, F_FONTE, w, total=True)
    if res.get("pagamentos"):
        n7 += 1; D.tit(f"7.{n7} Pagamentos e saldo", 2)
        modo = (res.get("imputacao") or {}).get("adotada", "art354")
        D.par(("Cada pagamento quita primeiro os juros vencidos de todas as parcelas, da mais antiga para a mais nova, e só depois o principal, na mesma ordem, porque, havendo capital e juros, o pagamento se imputa primeiro nos juros (art. 354 do Código Civil [[cc]]) e, entre as parcelas, na que venceu primeiro (art. 355 [[cc]])." if modo == "art354"
               else "Cada pagamento quita uma parcela de cada vez, da mais antiga para a mais nova, e em cada uma primeiro os juros e depois o principal (arts. 354 e 355 do Código Civil [[cc]]).")
              + " Da data do pagamento em diante, a parcela que recebeu abatimento segue pelo principal que restou, com o mesmo índice e a mesma taxa, ao passo que os juros que o pagamento não alcançou acompanham a correção e não rendem novos juros. Na Tabela 1, o abatimento é a diferença entre a condenação sem os pagamentos e o saldo, de modo que inclui os encargos que deixaram de correr sobre a parte paga" + (", e soma também o que os pagamentos abateram das custas, dos honorários e dos encargos do art. 523." if (res.get("art523") or {}).get("abatido") else ", e soma também o que os pagamentos abateram das custas e dos honorários." if res.get("abatido_em_honorarios_e_custas") else "."))
        if any(p.get("garantia") and p.get("entrega") for p in cfg["pagamentos"]):
            D.par("O depósito feito em garantia do juízo ou por penhora não faz cessar os encargos da mora: abate a dívida na data em que o dinheiro foi entregue ao credor, pelo saldo da conta judicial, como fixou o Superior Tribunal de Justiça [[t677]].")
        t = [["Data", "Histórico", "D/C", "Devido na data (R$)", "Valor (R$)", "Em juros (R$)", "Em principal (R$)", "Saldo (R$)"]] + [[br(q["data"]), q["descricao"], "C", brl(q["devido_na_data"]), brl(q["valor"]), brl(q.get("juros", 0.0)), brl(q.get("principal", 0.0)), brl(q["saldo"])] for q in res["pagamentos"]]
        t.append([corte, "Saldo atualizado", "D", "", "", "", "", brl(res["saldo_condenacao"])])
        D.tab(f"Conta corrente da condenação até {corte}", t, "tabelas anteriores e comprovantes dos autos", [2.1, 2.7, 1.1, 2.2, 2.0, 1.9, 1.9, 2.1], num_de=3, total=True, tam=9)
        D.par("Na coluna D/C, D indica débito do devedor e C, crédito a favor dele. As colunas dos juros e do principal mostram onde cada pagamento foi imputado.", recuo=0, tam=10.5, simples=True, depois=6)
        for q in res["pagamentos"]:
            if q["custas"] or q["honorarios"]:
                partes = [f"R$ {brl(q[k])} {t}" for k, t in (("custas", "nas custas"), ("honorarios", "nos honorários de sucumbência")) if q[k]]
                D.par(f"O pagamento de {br(q['data'])} passou do que se devia da condenação naquela data, e o que sobrou abateu {' e '.join(partes)}, pelo valor que tinham nela.")
        resto = round(sum(q["sobra"] for q in res["pagamentos"]) - (res.get("art523") or {}).get("abatido", 0.0), 2)
        if resto > 0.004:
            D.par(f"Dos pagamentos, R$ {brl(resto)} passaram de tudo o que se devia na data em que foram feitos e não estão abatidos nesta conta.")
        sp = res.get("saldo_por_parcela") or []
        if sp:
            D.par(f"A tabela seguinte mostra de onde sai o saldo de {corte}: o principal que restou de cada parcela depois dos pagamentos, a data desde a qual a conta corre sobre ele, o fator de correção e o percentual de juros dessa data ao corte, e os valores que resultam, pelos critérios do item 5. O fator é a razão entre a correção acumulada até o corte e a acumulada até o pagamento, e o percentual, a diferença entre os juros acumulados nas duas datas. O principal está corrigido até a data do pagamento, e por isso pode passar do valor original" + ("; a diferença de um ou dois centavos entre esta tabela e a anterior é de arredondamento" if 0.004 < abs(sum(l["principal"] + (l["juros_que_restaram"] if l["desde"] == max(x["desde"] or "" for x in sp) else 0) for l in sp) - res["pagamentos"][-1]["saldo"]) < 0.025 else "") + ". A parcela sem data segue como na tabela da verba." + (" A coluna dos juros que restaram traz os vencidos que os pagamentos não alcançaram, corrigidos e sem novos juros." if any(l["juros_que_restaram"] for l in sp) else ""))
            ha = any(l["juros_que_restaram"] for l in sp)
            t = [["Parcela", "Principal (R$)", "Conta desde", "Fator", "Corrigido (R$)", "Juros (%)", "Juros (R$)"] + (["Juros que restaram (R$)"] if ha else []) + ["Saldo (R$)"]]
            novos = lambda l: round(l["juros"] - l["juros_que_restaram"], 2)
            t += [[br(l["data"]), brl(l["principal"]), br(l["desde"]) if l["desde"] else "", num(l["fator"], 6) if l["fator"] else "", brl(l["corrigido"]), num(l["pontos"]), brl(novos(l))] + ([brl(l["juros_que_restaram"])] if ha else []) + [brl(l["total"])] for l in sp]
            t.append(["Total", brl(sum(l["principal"] for l in sp)), "", "", brl(sum(l["corrigido"] for l in sp)), "", brl(sum(novos(l) for l in sp))] + ([brl(sum(l["juros_que_restaram"] for l in sp))] if ha else []) + [brl(sum(l["total"] for l in sp))])
            D.tab(f"Saldo da condenação por parcela, em {corte}", t, F_FONTE, [1.8, 1.8, 1.8, 1.5, 1.9, 1.5, 1.8, 1.8, 2.1] if ha else [2.0, 2.0, 2.0, 1.7, 2.1, 1.8, 2.1, 2.3], total=True, tam=8.5)
    if res.get("honorarios"):
        n7 += 1; D.tit(f"7.{n7} Honorários de sucumbência", 2)
        D.par(f"O título fixa honorários de {pct(res['honorarios']['percentual'])}% sobre o valor da condenação. Sobre R$ {brl(res['condenacao'])}, somam **R$ {brl(res['honorarios']['valor'])}** (" + ("art. 791-A da Consolidação das Leis do Trabalho [[clt]]" if foro == "trabalho" else "art. 85 do Código de Processo Civil [[cpc]]") + ").")
    if res.get("custas"):
        n7 += 1; D.tit(f"7.{n7} Custas e despesas", 2)
        D.par("As custas e despesas adiantadas corrigem-se desde cada desembolso, sem juros" + (", pelos índices do item 5.1, entre os quais está a Selic, que de dezembro de 2021 em diante faz as vezes de correção." if fazenda else "."))
        D.tab("Custas e despesas adiantadas", [["Desembolso", "Descrição", "Original (R$)", "Corrigido (R$)"]] + [[br(q["data"]), q.get("descricao", ""), brl(float(q["valor"])), brl(q["corrigido"])] for q in res["custas"]]
              + [["Total", "", brl(sum(float(q["valor"]) for q in res["custas"])), brl(sum(q["corrigido"] for q in res["custas"]))]], F_FONTE, [2.8, 6.4, 3.2, 3.4], num_de=2, total=True)
    if res.get("multa523") or res.get("honorarios523"):
        n7 += 1; D.tit(f"7.{n7} Encargos do art. 523 do Código de Processo Civil", 2)
        z = res.get("art523") or {}
        ABERTA = "" if not (z.get("pago_depois") or z.get("vencido_depois")) else f" A base parte do crédito atualizado, R$ {brl(res['subtotal'])}, que é a soma das linhas anteriores deste item."
        if z.get("pago_no_prazo"):
            ABERTA += f" Os R$ {brl(z['pago_no_prazo'])} pagos no prazo não entram nela (art. 523, § 2º)."
        D.par(f"Vencido o prazo de quinze dias sem pagamento{' integral' if (res.get('art523') or {}).get('pago_no_prazo') else ''}, a multa e os honorários de 10% do art. 523, § 1º [[cpc]] calculam-se, cada um, sobre R$ {brl((res.get('art523') or {}).get('base', res['subtotal']))}, sem que a multa entre na base dos honorários." + ABERTA
              + (f" O prazo venceu em {br(res['art523']['vencimento'])}, e somam-se à base os R$ {brl(res['art523']['pago_depois'])} pagos ou entregues ao credor depois dessa data, porque só o pagamento feito no prazo reduz os encargos (art. 523, § 2º)." if (res.get("art523") or {}).get("pago_depois") else "")
              + (f" Ficam fora da base R$ {brl(res['art523']['vencido_depois'])}, que correspondem a parcelas ou custas posteriores ao prazo ou a verba que a intimação não alcançou." if (res.get("art523") or {}).get("vencido_depois") else "")
              + (f" O que sobrou dos pagamentos feitos depois do prazo, R$ {brl(res['art523']['abatido'])}, já abateu esses encargos." if (res.get("art523") or {}).get("abatido") else ""))
    maior = [i for i in res["verbas"] if len(i["linhas"]) > 12]
    if maior:
        n7 += 1; D.tit(f"7.{n7} Demonstrativo por parcela", 2)
        for i in maior:
            t = [["Parcela", "Original (R$)", "Fator", "Corrigido (R$)", "Juros (%)", "Juros (R$)", "Atualizado (R$)"]]
            t += [[br(l["data"]), brl(l["original"]), num(l["corrigido"] / l["original"], 6) if l["original"] else "", brl(l["corrigido"]), num(l["pontos"]), brl(l["juros"]), brl(l["total"])] for l in i["linhas"]]
            t.append(["Total", brl(i["totais"]["original"]), "", brl(i["totais"]["corrigido"]), "", brl(i["totais"]["juros"]), brl(i["totais"]["total"])])
            D.tab(f"{i['nome']}, parcela por parcela, até {corte}", t, F_FONTE, [2.3, 2.3, 1.9, 2.4, 2.0, 2.4, 2.7], total=True, tam=9)
        D.par("O fator é a razão entre o valor corrigido e o original, e o percentual de juros é " + ("a razão entre os juros acumulados e o valor corrigido." if foro == "jf_fazenda" else "a soma simples das taxas do período de cada parcela."))

    n = 8
    cf = [i for i in res["verbas"] if i.get("conferencia")]
    if cf:
        D.tit(f"{n} CONFERÊNCIA INDEPENDENTE"); n += 1
        D.par("Cada verba foi refeita só com as séries do Banco Central [[sgs]], na mesma convenção da planilha: correção por produto dos índices e juros por soma simples.")
        D.tab("Planilha do tribunal e séries do Banco Central", [["Verba", "Planilha (R$)", "Banco Central (R$)", "Diferença (%)"]] + [[i["nome"], brl(i["totais"]["total"]), brl(i["conferencia"]["total"]), num(i["conferencia"]["diferenca_pct"], 3).replace("-", "−")] for i in cf],
              "planilha do tribunal [[tjsc_plan]] e séries do Banco Central [[sgs]]", [6.4, 3.2, 3.4, 3])
        D.par("A diferença vem do rateio por dia, que a planilha faz em cada índice e a conferência faz sobre a taxa do mês. Prevalece o valor da planilha do tribunal.")
    D.tit(f"{n} " + ("ELEMENTOS DA CONTA" if foro == "trabalho" else f"REQUISITOS DO ART. {artigo} DO CÓDIGO DE PROCESSO CIVIL")); n += 1
    if foro == "trabalho":
        it = m.get("itens_pje_calc") or []
        linhas_t = [["Elemento", "Onde está ou valor (R$)"], ["Crédito do exequente, com correção e juros", "Tabela 1 e item 7"],
                    ["Índices de correção e taxas de juros, por período", "item 5"], ["Honorários advocatícios", brl(res["honorarios"]["valor"]) if res.get("honorarios") else "não há nesta conta"]]
        linhas_t += [[q["descricao"], brl(float(q["valor"]))] for q in it]
        if not it:
            linhas_t.append(["Contribuição previdenciária, imposto de renda, FGTS e custas", "não apurados nesta conta"])
        D.tab("Elementos da conta trabalhista", linhas_t, "art. 879 da Consolidação das Leis do Trabalho [[clt]]" + ("; valores informados pelo patrono, apurados no PJe-Calc" if it else ""), [9.5, 6.5], num_de=9, tipo="QUADRO")
        D.par("A parte contrária tem o prazo comum de oito dias para impugnar a conta, com indicação dos itens e dos valores de que discorda (art. 879, § 2º, da Consolidação das Leis do Trabalho [[clt]]).")

    if foro != "trabalho":
        ind = {"tjsc": (cfg["indice_isolado"] + " até 29/08/2024 e iCGJ depois" if cfg.get("indice_isolado", "ICGJ") != "ICGJ" else "iCGJ") + nos_trechos, "tjsp": "Tabela Prática", "tjpr": ("IPCA" + nos_trechos if ind_pr == "IPCA" else (ind_pr or "média do INPC e do IGP-DI") + " até " + ("julho de 2024" if cheios else "29/08/2024") + (nos_trechos + "," if por_trecho else "") + " e IPCA depois") + ", " + ("em meses cheios" if cheios else "por dia"), "tjrs": ("IPCA" if ind_rs == "IPCA" else f"{ind_rs} até 29/08/2024 e IPCA depois") + ", por dia" + nos_trechos, "jf_civil": "IPCA-E, pela variação mensal do IPCA-15", "jf_fazenda": "IPCA-E, pela variação mensal do IPCA-15, até novembro de 2021; Selic " + {"manual": "até agosto de 2025; IPCA-E depois", "selic_mantida": "depois", "poupanca_retomada": "até agosto de 2025; IPCA-E depois", "ipca_2_ao_ano": "até agosto de 2025; IPCA depois"}.get(leit0, "")}[foro]
        D.tab("Onde está cada elemento que a lei exige", [["Inciso", "Exigência", "Atendimento"],
              ["I", "Nome e CPF ou CNPJ das partes", f"{m['credor']['nome']}, {cd}; {m['devedor']['nome']}, {dd}"], ["II", "Índice de correção monetária", ind],
              ["III", "Juros aplicados e taxas", "item 5.2 e coluna de juros das tabelas do item 7"], ["IV", "Termo inicial e final dos juros e da correção", f"tabela de resumo, na primeira página; termo final em {corte}"],
              ["V", "Periodicidade da capitalização, se for o caso", "consolidação única em dezembro de 2021, que o manual manda fazer; fora dela, regime simples" if foro == "jf_fazenda" else f"não há: regime {F['cap']}"], ["VI", "Descontos obrigatórios", m.get("descontos_obrigatorios", "não há desconto obrigatório a fazer no crédito")]
              ] + ([] if fazenda else [["VII", "Bens passíveis de penhora", m.get("bens_penhora", "indicação na petição, se for possível")]]), f"art. {artigo} do Código de Processo Civil [[cpc]]", [1.5, 5.6, 8.9], num_de=9, tipo="QUADRO")
        D.par("Os elementos dos incisos I a VI estão, assim, neste memorial, que instrui a petição do cumprimento de sentença.")
    D.tit(f"{n} RESSALVAS"); n += 1
    rs = [f"O cálculo vale para {corte} e refaz-se, com os índices publicados, na data do pagamento."] + list(m.get("ressalvas", []))
    for q in (res.get("deposito_em_garantia") or {}).get("nao_entregues", []):
        rs.append(f"O depósito de R$ {brl(q['valor'])}, feito em {br(q['data'])} em garantia do juízo ou por penhora, não está abatido nesta conta, porque o dinheiro ainda não foi entregue ao credor; na entrega, deduz-se do devido o saldo da conta judicial, como fixou o Superior Tribunal de Justiça [[t677]].")
    if foro == "trabalho":
        rs.append("Esta conta atualiza valores já líquidos; a liquidação de verbas, reflexos e tributos faz-se no PJe-Calc.")
    elif not res.get("custas"):
        rs.append("As custas e despesas processuais não estão nesta conta.")
    rs.append("Este memorial instrui o pedido e não substitui a conta que o juízo vier a determinar.")
    for q, t in enumerate(rs):
        D.par(f"{letra(q)}) {t}", recuo=0, esq=0.8, depois=3)
    D.tit(f"{n} CONCLUSÃO"); n += 1
    D.par(f"Pelos critérios do título [[titulo]], o crédito de {m['credor']['nome']} contra {m['devedor']['nome']} soma, em {corte}, **R$ {brl(res['total'])}**, conforme a Tabela 1.")
    D.tit(f"{n} TERMO DE ENCERRAMENTO")
    D.par(f"Este memorial tem {n} itens numerados, {D.nt} tabelas e {D.nq} quadro. Os valores e as datas de origem estão nos autos, e os índices, nas fontes públicas indicadas nas referências.", junto=True)
    D.par(f"{m['local']}, {extenso(m['data'])}.", AL.CENTER, 0, antes=18, depois=30, junto=True)
    D.par(m["patrono"]["nome"], AL.CENTER, 0, neg=True, simples=True, junto=True)
    D.par(m["patrono"]["oab"], AL.CENTER, 0, simples=True, depois=12)
    D.tit("REFERÊNCIAS")
    for q, k in enumerate(D.ordem, 1):
        if k not in refs:
            print(f"RECUSADO: citação [[{k}]] sem referência", file=sys.stderr); sys.exit(2)
        D.par(f"[{q}] {refs[k]}", AL.LEFT, 0, depois=6, tam=10.5, simples=True, versal=False)
    arq = os.path.join(base, "memorial_de_calculo.docx"); D.d.core_properties.title = "Memorial de cálculo"; D.d.core_properties.author = m["patrono"]["nome"]
    D.d.save(arq)

    # nota ao patrono
    N = Doc(a.fonte, rodape="Nota ao patrono: não juntar aos autos")
    N.par("NOTA AO PATRONO SOBRE O CÁLCULO", AL.CENTER, 0, depois=2, tam=15, neg=True, simples=True)
    N.par(f"Processo n.º {m['processo']}. Documento de trabalho, que não vai aos autos.", AL.CENTER, 0, depois=12, simples=True)
    N.par(f"O memorial soma R$ {brl(res['total'])} em {corte} e adota uma leitura do título. A escolha é do patrono, e esta nota mostra o que cada leitura e cada outra forma de fazer a conta dariam, com o fundamento, a diferença em reais e o risco de impugnação, e o que falta conferir antes de assinar.")
    N.tit("1 O QUE CADA LEITURA DO TÍTULO DARIA")
    N.par("Leitura é cada modo de aplicar ao cálculo o critério de correção e de juros. O fundamento da leitura adotada é o que o título fixou, transcrito no item 4 do memorial, completado pela lei onde ele cala ou onde ela mudou depois dele. As demais linhas mostram o que resultaria de " + ("outro regime desde setembro de 2025." if fazenda else "ler o critério de outro modo." if foro in ("trabalho", "jf_civil") else "ler o título de outro modo ou de aplicar, onde ele não fixou taxa, o Tema 1.368 do Superior Tribunal de Justiça, que manda usar a Selic, sem outro índice, antes de 30/08/2024."), depois=6)
    for i in res["verbas"]:
        t = [["Leitura", "Valor (R$)", "Diferença (R$)"]]
        for k, v in sorted(i["alternativas"].items(), key=lambda z: z[0] != i["leitura"]):
            t.append([("**Adotada:** " if k == i["leitura"] else "") + nome_leit[k], brl(v), dif(v - i["totais"]["total"])])
        N.tab(i["nome"], t, F["fonte"], [10.4, 2.8, 2.8])
        menores = [v for k, v in i["alternativas"].items() if v < i["totais"]["total"] - 0.005]
        if menores:
            N.par(f"Se o devedor sustentar a leitura mais baixa, pode alegar excesso de R$ {brl(i['totais']['total'] - min(menores))} nesta verba, antes dos pagamentos, dos honorários e dos encargos (" + ("art. 879, § 2º, da Consolidação das Leis do Trabalho" if foro == "trabalho" else "art. 535, § 2º, do Código de Processo Civil" if fazenda else "art. 525, § 4º, do Código de Processo Civil") + ").", depois=6)
        elif len(i["alternativas"]) > 1:
            N.par("Nenhuma leitura calculada dá valor menor do que o adotado; as maiores mostram o que se deixa de pedir.", depois=6)
        else:
            N.par("O programa traz um só método para este foro.", depois=6)
    if {"um_por_cento", "cc02", "um_por_cento_ate_o_corte"} & set(nome_leit):
        N.par("A troca do juro de 1% ao mês pela taxa legal em 30/08/2024 não vem do título: vem da Lei n.º 14.905/2024, que mudou o art. 406 do Código Civil. A favor dela está o Tema 176 do Superior Tribunal de Justiça, pelo qual os juros de mora se renovam mês a mês e seguem a lei vigente quando vencem, sem ofensa à coisa julgada, salvo se o título for posterior à lei nova e fixar outra taxa (REsp n.º 1.112.746/DF, Primeira Seção, 12/08/2009). Contra ela está a Quarta Turma do mesmo tribunal, que manteve a correção pelo IGP-M e os juros de 1% ao mês fixados em sentença de 2016, embora o devedor pedisse a Selic ao menos desde a lei nova (AgInt no REsp n.º 2.042.830/RS, 16/12/2024). Esse acórdão serve também ao credor quando o devedor quer trocar pela Selic, com base no Tema 1.368, a taxa que o título fixou. Pesam na escolha a letra do título e a data dele, e por isso a tabela traz as duas contas.", depois=6)
    if "tema1368_selic_cheia" in nome_leit:
        N.par("Há trecho anterior a 30/08/2024 em que só correm juros, e nele o Tema 1.368 admite duas contas. A que deduz da Selic a inflação do mês evita corrigir o valor antes do termo inicial da correção, mas não tem regra escrita deste tribunal: é o modo da planilha do Tribunal de Justiça de Santa Catarina. A que aplica a Selic inteira segue a letra do tema, que a toma como a taxa dos juros de mora, e favorece o credor.", depois=6)
    if fazenda and "selic_mantida" in nome_leit:
        N.par("As leituras só diferem desde setembro de 2025. A Emenda n.º 136/2025 mudou o art. 3º da Emenda n.º 113/2021 e passou a dizer só como se atualiza o requisitório, da expedição ao pagamento (IPCA e juros de 2% ao ano, limitados à Selic), sem regra para a fase anterior. O Supremo Tribunal Federal esclareceu que o Tema 1.419, da Selic, vale só para a redação antiga (ARE n.º 1.557.312, embargos julgados em 18/05/2026) e reconheceu a repercussão geral da lacuna no Tema 1.484, ainda sem julgamento. Os dois acórdãos levados a esse tema decidiram de modo diverso: um manteve a Selic, e o outro voltou ao IPCA-E com juros da poupança, ao passo que a Fazenda paulista pede a regra dos 2% ao ano. O Manual de Cálculos adota um quarto caminho, o IPCA-E com a taxa legal. Convém pedir na petição que se ressalve a diferença, conforme o que o Supremo decidir.", depois=6)
    tl = res.get("totais_por_leitura") or {}
    if tl:
        misto = len({i["leitura"] for i in res["verbas"]}) > 1
        t = [["Leitura aplicada a todas as verbas", "Total do crédito (R$)", "Diferença (R$)"], ["**Adotada no memorial:** " + ("uma leitura para cada verba" if misto else nome_leit[res["verbas"][0]["leitura"]]), brl(res["total"]), "0,00"]]
        t += [[nome_leit[k], brl(v), dif(v - res["total"])] for k, v in tl.items() if misto or k != res["verbas"][0]["leitura"]]
        N.tab("Total final conforme a leitura, com os pagamentos, os honorários, as custas e os encargos do memorial", t, "programa de cálculo", [10.4, 2.8, 2.8])
        N.par("Esta é a tabela que mostra o que se ganha ou se arrisca no pedido inteiro, ao passo que as anteriores comparam cada verba sem os pagamentos.", depois=6)
    nn = 2
    imp, cont, gar = res.get("imputacao"), res.get("contagem"), res.get("deposito_em_garantia")
    if imp or cont or gar:
        N.tit("2 OUTRAS FORMAS DE FAZER A MESMA CONTA"); nn = 3
    if imp:
        N.tit("2.1 Imputação dos pagamentos", 2)
        ad = imp["adotada"]; sa = imp["alternativas"]
        t = [["Forma de imputar", "Saldo da condenação (R$)", "Diferença (R$)"]]
        for k, v in sorted(sa.items(), key=lambda z: z[0] != ad):
            t.append([("**Adotada:** " if k == ad else "") + imp["nomes"][k], brl(v), dif(v - sa[ad])])
        N.tab("Saldo conforme a imputação", t, "memorial, item 7, e programa de cálculo", [10.4, 2.8, 2.8])
        if abs(imp["totais"]["art354"] - imp["totais"]["parcela_a_parcela"]) >= 0.005:
            outra = next(k for k in sa if k != ad); dt_ = imp["totais"][outra] - imp["totais"][ad]
            N.par(f"No total do crédito, com honorários, custas e encargos, a outra forma daria R$ {brl(imp['totais'][outra])}, isto é, R$ {brl(abs(dt_))} a {'mais' if dt_ > 0 else 'menos'}.", depois=6)
        N.par("O art. 354 do Código Civil manda imputar o pagamento primeiro nos juros vencidos e depois no capital, salvo estipulação em contrário ou quitação dada por conta do capital. Tomada a condenação como uma só dívida, com várias parcelas, todos os juros vencidos são quitados antes de qualquer principal. A outra forma toma cada parcela como dívida separada e aplica o art. 355, que manda imputar na dívida vencida em primeiro lugar. "
              + ("" + ("A diferença entre as duas é o que o devedor pode alegar como excesso se sustentar a outra." if min(sa.values()) < sa[ad] - 0.004 else "A outra dá saldo maior, de modo que a diferença é o que se deixa de pedir.") + " O Superior Tribunal de Justiça aplica o art. 354 ao cumprimento de sentença, ainda que o título não o mencione (AREsp n.º 2.993.990/RS, Quarta Turma, 31/08/2026; REsp n.º 1.518.005/PR, Terceira Turma, 13/10/2015), mas nenhum dos acórdãos lidos decide se os juros de todas as parcelas vêm antes do principal da primeira. O devedor pode dizer que o artigo rege só o capital e os juros dele, e não os juros de uma parcela e o capital de outra, como ensina a doutrina que o Tribunal de Justiça de São Paulo transcreveu no processo do AREsp n.º 2.540.905/SP." if abs(sa["art354"] - sa["parcela_a_parcela"]) >= 0.005 else "Neste caso, as duas dão o mesmo saldo.")
              + " Conferir se o título, o acordo, o recibo ou a petição que acompanhou o depósito dizem como o pagamento se imputa, porque o que eles disserem vence as duas formas: no processo do AREsp n.º 2.540.905/SP, os devedores tinham destinado os depósitos à dívida inteira atualizada, e a conta que os rateou foi mantida (Quarta Turma, 09/03/2026).", depois=6)
    if gar:
        N.tit(f"2.{1 + bool(imp)} Depósito em garantia do juízo ou por penhora", 2)
        base_g = res.get("saldo_condenacao", res["condenacao"]); alt_g = gar["saldo_se_abatido_no_deposito"]
        N.tab("Saldo conforme a data em que o depósito abate", [["Data do abatimento", "Saldo da condenação (R$)", "Diferença (R$)"],
              ["**Adotada:** entrega do dinheiro ao credor, pelo saldo da conta judicial" + (", ou nenhum abatimento enquanto não houver entrega" if gar["nao_entregues"] else ""), brl(base_g), "0,00"],
              ["Data do depósito, pelo valor depositado", brl(alt_g), dif(alt_g - base_g)]], "programa de cálculo", [10.4, 2.8, 2.8])
        dt_ = gar["total_se_abatido_no_deposito"] - res["total"]
        if abs(dt_) >= 0.005:
            N.par(f"No total do crédito, com honorários, custas e encargos, a segunda linha daria R$ {brl(gar['total_se_abatido_no_deposito'])}, isto é, R$ {brl(abs(dt_))} a {'mais' if dt_ > 0 else 'menos'}.", depois=6)
        N.par("Pela tese revista do Tema 677 do Superior Tribunal de Justiça, o depósito feito em garantia do juízo ou por penhora de dinheiro não isenta o devedor dos encargos da mora, e, na entrega do dinheiro ao credor, deduz-se do devido o saldo da conta judicial. A segunda linha é a tese anterior do mesmo tema, de 2014, já superada, que algumas ferramentas de tribunal ainda seguem por padrão, como a planilha do Tribunal de Justiça de São Paulo, que abate o depósito na data dele. A Corte Especial negou a modulação dos efeitos no próprio acórdão, vencidos três ministros, e rejeitou os embargos de declaração que a pediam, de modo que a tese nova, transitada em julgado em 05/08/2026, alcança também o depósito anterior a ela. O que se confere no caso é a espécie do depósito, que se lê na petição que o acompanhou: só faz cessar a mora, na data em que é feito, o depósito voluntário, destinado à satisfação imediata do credor e sem condição para o levantamento. O depósito em garantia também não afasta a multa e os honorários do art. 523, § 1º, do Código de Processo Civil, porque não é pagamento voluntário.", depois=6)
    if cont:
        N.tit(f"2.{1 + bool(imp) + bool(gar)} Contagem da correção no Tribunal de Justiça do Paraná", 2)
        t = [["Verba", "Meses cheios (R$)", "Por dia (R$)", "Diferença (R$)"]]
        for i in res["verbas"]:
            ac = i.get("alternativas_contagem") or {}
            if ac:
                t.append([i["nome"], brl(ac["meses_cheios"]), brl(ac["por_dia"]), dif(ac["por_dia"] - ac["meses_cheios"])])
        N.tab("Valor de cada verba, antes dos pagamentos, conforme a contagem (adotada: " + cont["adotada"].replace("_", " ") + ")", t, "séries do Banco Central", [6.4, 3.2, 3.2, 3.2])
        tc = cont.get("totais") or {}
        if tc and abs(tc["por_dia"] - tc["meses_cheios"]) >= 0.005:
            outra = next(k for k in tc if k != cont["adotada"]); dt_ = tc[outra] - tc[cont["adotada"]]
            N.par(f"No total do crédito, com pagamentos, honorários, custas e encargos, a contagem {'por dia' if outra == 'por_dia' else 'em meses cheios'} daria R$ {brl(tc[outra])}, isto é, R$ {brl(abs(dt_))} a {'mais' if dt_ > 0 else 'menos'}.", depois=6)
        N.par("Nas duas contas de contadoria judicial transcritas em acórdão do tribunal que foram comparadas, o contador aplicou o índice do mês inteiro, do mês do termo inicial ao mês anterior ao do termo final; uma delas coincide com o programa centavo por centavo. O código de normas não escreve essa regra, de modo que a contagem por dia também se sustenta, e a diferença pesa mais em período curto. Os juros contam-se por dia nas duas.", depois=6)
    if res.get("honorarios") and res.get("pagamentos"):
        if nn == 2:
            N.tit("2 OUTRAS FORMAS DE FAZER A MESMA CONTA"); nn = 3
        pc = res["honorarios"]["percentual"]; base_h = round(sum(q["juros"] + q["principal"] for q in res["pagamentos"]) + res["saldo_condenacao"], 2); alt_h = round(base_h * pc / 100, 2)
        N.tit(f"2.{1 + bool(imp) + bool(gar) + bool(cont)} Base dos honorários quando houve pagamento", 2)
        N.par(f"Os honorários de {pct(pc)}% foram calculados sobre a condenação atualizada até o corte como se não houvesse pagamento (R$ {brl(res['condenacao'])}), e somam R$ {brl(res['honorarios']['valor'])}. Calculados sobre o que foi pago da condenação, pelo valor de cada pagamento, mais o saldo (R$ {brl(base_h)}), somariam R$ {brl(alt_h)}, isto é, R$ {brl(abs(res['honorarios']['valor'] - alt_h))} a " + ("menos, e essa diferença é o que o devedor pode alegar" + (f", com mais R$ {brl(round((res['honorarios']['valor'] - alt_h) * 0.1 * (bool(res.get('multa523')) + bool(res.get('honorarios523'))), 2))} dos encargos do art. 523 sobre ela" if res.get("multa523") or res.get("honorarios523") else "") + "." if alt_h < res["honorarios"]["valor"] else "mais.") + f" A base é a que o título fixou: conferir no dispositivo se é o valor da condenação, o proveito econômico ou o valor da causa.", depois=6)
    N.tit(f"{nn} O QUE CONFERIR ANTES DE ASSINAR")
    pend = [f"Completar no memorial: {c}." for c in completar] + [x[0].upper() + x[1:] + "." for x in res["avisos"]]
    if res.get("graves"):
        pend.append("Sobre os avisos que mudam o uso da conta, foi anotado: " + str(cfg["avisos_conferidos"]).strip().rstrip(".") + ".")
    vig = res.get("vigencia")
    if vig:
        pend.append(f"A norma deste órgão foi lida em {br(vig['lida_em'])}. Ver se mudou desde então: " + "; ".join(vig["vigiar"]) + ".")
    if foro == "trabalho":
        pend.append("Refazer ao menos uma parcela no PJe-Calc Cidadão e comparar. Até agosto de 2024, a leitura que soma a TR e a Selic repete, com diferença de até três centavos em mil reais, os testes do PJe-Calc que a Escola Judicial do TRT da 12ª Região publicou em 2022; a fase seguinte usa o IPCA e a taxa legal do Banco Central, que são os das tabelas oficiais do sistema de dezembro de 2026" + (", salvo em abril de 2026, mês em que a tabela dele traz a taxa legal de 0,895770%, e o Banco Central, de 0,768672%: por esse mês, a conta do sistema dá cerca de R$ 1,27 a mais em cada mil reais corrigidos" if res["corte"] >= "2026-04-30" else "") + ". As normas nacionais não escolhem entre somar e capitalizar, e a tabela acima mostra quanto cada escolha muda.")
        pend.append("Conferir no tribunal regional do caso a forma exigida da conta da parte e o despacho que abriu o prazo.")
    if foro in ("tjpr", "tjrs"):
        pend.append({"tjpr": "A contagem em meses cheios foi comparada com duas contas de contadoria transcritas em acórdão, anteriores à Lei n.º 14.905/2024; não há conta de contadoria posterior à lei que mostre como ela trata o mês de agosto de 2024, em que o índice muda, e o programa aplica o IPCA ao mês inteiro.",
                     "tjrs": "A contagem por dia repete, no centavo, três contas da ferramenta oficial, transcritas em processos deste tribunal de 2020 e 2021, e outras duas não coincidiram; as cinco são anteriores à Lei n.º 14.905/2024. A ferramenta, que estava em manutenção em 26/12/2026, não conta o último dia, de modo que nela se escreve o dia seguinte ao do corte."}[foro])
        pend.append({"tjpr": f"O índice até 2024 é o {ind_pr}, que o título fixou: conferir a transcrição." if ind_pr else "Ler no sítio do tribunal um acórdão que adote a média do INPC e do IGP-DI, porque o código de normas não fixa o índice e as câmaras divergem. O programa não calcula uma leitura vista em ementa da 9ª Câmara Cível, a média ao lado da Selic.",
                     "tjrs": "Abrir o texto oficial dos arts. 507 e 508 da Consolidação Normativa Judicial antes de juntar o memorial que os cita."}[foro])
    if foro in ("tjpr", "tjrs") and cfg.get("indice_ate_2024", "IPCA") != "IPCA":
        pend.append(f"Desde 30/08/2024, a conta troca o {cfg['indice_ate_2024']} do título pelo IPCA, por força da Lei n.º 14.905/2024; o credor pode sustentar que a coisa julgada mantém o índice até o pagamento, conta que o programa não faz.")
    pend += ["Comparar a transcrição do critério com o título, palavra por palavra.", "Conferir a data e o valor de cada parcela no documento dos autos.",
             "Ver se houve recurso, acordo, pagamento ou honorários majorados depois do título."] + list(m.get("pendencias", []))
    for q, t in enumerate(pend, 1):
        N.par(f"{q}. {t}", recuo=0, esq=0.6, depois=3)
    N.par("Feitas essas conferências, o memorial pode ser assinado e juntado com a petição.", antes=6)
    arq2 = os.path.join(base, "nota_ao_patrono.docx")
    for doc, tit in ((D.d, "Memorial de cálculo"), (N.d, "Nota ao patrono sobre o cálculo")):
        cp = doc.core_properties; cp.title, cp.author, cp.last_modified_by, cp.comments = tit, m["patrono"]["nome"], m["patrono"]["nome"], ""
        cp.created = cp.modified = dt.datetime.now().replace(microsecond=0)
    D.d.save(arq); N.d.save(arq2)
    pdfs = [] if a.sem_pdf else [para_pdf(arq), para_pdf(arq2)]
    print("gravados:", arq, "e", arq2)
    for x in pdfs:
        print("PDF:", x) if x else completar.append("PDF: nem o Word nem o LibreOffice converteram o arquivo; converter à mão antes de entregar")
    for c in completar:
        print("COMPLETAR", c)
    return 3 if completar else 0


if __name__ == "__main__":
    sys.exit(main())
