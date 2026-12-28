#!/usr/bin/env python3
"""Confere o memorial de cálculo pronto contra resultado.json, antes de ele ir ao patrono e, depois, aos autos.

Uso: python conferir_memorial.py memorial_de_calculo.docx resultado.json [caso.json]
Código: 0 nada a corrigir, com o documento comparado ao memorial gerado de novo; 1 há item a corrigir; 2 recusado;
3 nada achado, mas a conferência foi parcial, por falta de caso.json. O conferidor não substitui a leitura das páginas.

Confere cada valor no lugar em que ele aparece: o processo, no quadro de abertura; o resumo, linha por linha; as tabelas,
pela soma; e, do item 5 em diante, todo valor em reais, que tem de existir em resultado.json. Na conclusão, só cabe o total.
Gera de novo o memorial, em pasta temporária, a partir de caso.json (o da pasta de resultado.json, se nenhum for dado) e
compara os dois, texto a texto e célula a célula: data, fator, percentual, termo inicial ou valor trocado aparece aqui. Sem
caso.json, faz só a conferência parcial e avisa. Os itens 2 e 4 são narrados pelo patrono: conferem-se por leitura, com o título.
"""
import difflib, json, os, re, subprocess, sys, tempfile
try:
    from docx import Document
    from docx.table import Table
    from docx.text.paragraph import Paragraph
except ImportError:
    print("RECUSADO: falta o pacote python-docx: python -m pip install -r requirements.txt", file=sys.stderr); sys.exit(2)

for s in (sys.stdout, sys.stderr):
    if hasattr(s, "reconfigure"):
        s.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calcular import selo
REAIS = re.compile(r"R\$\s?(\d[\d.]*,\d\d)")
CNJ = re.compile(r"\d{7}-\d\d\.\d{4}\.\d\.\d\d\.\d{4}")


def brl(v):
    return f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def valor(t):
    t = t.strip().strip("()")
    return round(float(t.replace(".", "").replace(",", ".")), 2) if re.fullmatch(r"[\d.]+,\d\d", t) else None


def numeros(x):
    if isinstance(x, dict):
        for v in x.values():
            yield from numeros(v)
    elif isinstance(x, list):
        for v in x:
            yield from numeros(v)
    elif isinstance(x, (int, float)) and not isinstance(x, bool):
        yield round(abs(float(x)), 2)


def escondidos(d):
    """O que o Word mostra e a leitura simples não vê: alteração controlada, texto oculto, caixa de texto, controle, nota e comentário."""
    achados = []
    partes = [("no corpo", d.element.body)] + [("no cabeçalho ou no rodapé", p._element) for s in d.sections for p in (s.header, s.first_page_header, s.footer, s.first_page_footer)]
    for onde, x in partes:
        for t, nome in (("ins", "inserção com controle de alterações"), ("del", "exclusão com controle de alterações"), ("moveFrom", "trecho movido com controle de alterações"), ("vanish", "texto oculto"),
                        ("txbxContent", "caixa de texto"), ("sdt", "controle de conteúdo"), ("commentReference", "comentário"), ("footnoteReference", "nota de rodapé"),
                        ("moveTo", "trecho movido com controle de alterações"), ("endnoteReference", "nota de fim")):
            if next(x.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}" + t), None) is not None:
                achados.append(f"há {nome} {onde}: aceite ou recuse as alterações e tire o que não é do memorial")
        if any((i.text or "").strip() != "PAGE" for i in x.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}instrText")):
            achados.append(f"há campo automático do Word {onde}, além do número da página: troque-o pelo texto")
    return sorted(set(achados))


def cru(caminho):
    """Todo o texto do documento, inclusive o que está em tabela dentro de tabela, em cabeçalho e em marca que a leitura por parágrafo não vê; e as peças que não são texto."""
    d = Document(caminho); partes = [d.element.body] + [p._element for s in d.sections for p in (s.first_page_header, s.header, s.even_page_header, s.first_page_footer, s.footer, s.even_page_footer)]
    nome = lambda x: x.tag.rsplit("}", 1)[-1] if isinstance(x.tag, str) else ""
    texto = "".join(re.sub(r"\s+", "", x.text or "") for p in partes for x in p.iter() if nome(x) == "t")
    return texto, sum(nome(x) in ("drawing", "pict", "object", "altChunk", "sym") for p in partes for x in p.iter())


def linhas(caminho):
    d = Document(caminho); saida = []
    for x in d.element.body.iterchildren():
        if x.tag.endswith("}p"):
            t = Paragraph(x, d).text.replace("\u00a0", " ").strip()
            if t:
                saida.append(t)
        elif x.tag.endswith("}tbl"):
            saida += [" | ".join(c.text.replace("\u00a0", " ").strip() for c in l.cells) for l in Table(x, d).rows]
    for s in d.sections:
        for p in (s.first_page_header, s.header, s.first_page_footer, s.footer):
            saida += [y.text.strip() for y in p.paragraphs if y.text.strip()]
    return saida


def comparar(memorial, resultado, caso):
    """Lista do que o documento tem de diferente do memorial gerado de novo; None quando não há caso.json para gerar."""
    if not os.path.isfile(caso):
        return None
    with tempfile.TemporaryDirectory(prefix="conferir_memorial_") as tmp:
        r = subprocess.run([sys.executable, "-B", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gerar_memorial.py"), caso, "--resultado", resultado, "--saida", tmp, "--sem-pdf"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONUTF8": "1"})
        novo = os.path.join(tmp, "memorial_de_calculo.docx")
        if not os.path.isfile(novo):
            return ["o memorial não se gera de novo deste caso.json e deste resultado: " + (r.stderr or r.stdout).strip()[-300:]]
        a, b = linhas(novo), linhas(memorial); achados = []; (ta, pa), (tb, pb) = cru(novo), cru(memorial)
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != "equal":
            curto = lambda x: "; ".join(x)[:220] or "nada"
            achados.append(f'o documento diz "{curto(b[j1:j2])}", e o cálculo dá "{curto(a[i1:i2])}"')
    if ta != tb and not achados:
        achados.append("há texto a mais ou a menos em tabela dentro de tabela, em cabeçalho, em rodapé ou em marca que a leitura por parágrafo não vê: comparar as páginas com o memorial gerado")
    if pa != pb:
        achados.append("há imagem, objeto ou símbolo que o memorial gerado não traz, ou falta algum que ele traz")
    return achados


def main():
    if len(sys.argv) < 3 or not all(os.path.isfile(x) for x in sys.argv[1:3]):
        print("RECUSADO: uso: python conferir_memorial.py memorial_de_calculo.docx resultado.json (os dois arquivos têm de existir)", file=sys.stderr); return 2
    try:
        d = Document(sys.argv[1]); res = json.load(open(sys.argv[2], encoding="utf-8")); integro = res.get("resultado_sha256") == selo(res)
    except Exception as x:
        print(f"RECUSADO: não leu os arquivos: {type(x).__name__}: {x}", file=sys.stderr); return 2
    if not integro:
        print("RECUSADO: resultado.json foi alterado depois do cálculo; rode calcular.py de novo", file=sys.stderr); return 2
    e, parcial = [], comparar(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(os.path.abspath(sys.argv[2])), "caso.json"))
    e += escondidos(d) + (parcial or [])
    limpo = lambda t: t.replace("\u00a0", " ")
    ordem = [Paragraph(x, d) if x.tag.endswith("}p") else Table(x, d) for x in d.element.body.iterchildren() if x.tag.endswith(("}p", "}tbl"))]
    # cada parágrafo e cada tabela com o item em que está
    partes, item = [], ""
    for x in ordem:
        if isinstance(x, Paragraph):
            t = limpo(x.text).strip()
            if re.match(r"\d+ [A-ZÀ-Ü]{3}", t) and t.upper() == t or t == "REFERÊNCIAS":
                item = t
            partes.append((item, t, None))
        else:
            partes.append((item, None, [[limpo(c.text) for c in l.cells] for l in x.rows]))
    pars = [t for _, t, tb in partes if tb is None]; tabs = [tb for *_, tb in partes if tb]
    tudo = "\n".join(pars + [c for t in tabs for l in t for c in l])

    # 1. processo
    if res.get("processo"):
        quadro = next((l[1] for t in tabs for l in t if l[0].strip() == "Processo"), "")
        if res["processo"] not in quadro:
            e.append(f"o quadro de abertura não traz o processo de resultado.json ({res['processo']})")
        for q in sorted(set(CNJ.findall("\n".join(c for l in tabs[0] for c in l) + "\n".join(t or "" for i, t, tb in partes if tb is None and i.startswith("1 "))))):
            if q != res["processo"]:
                e.append(f"a abertura cita outro processo, {q}")

    # 2. resumo, linha por linha
    resumo = next((t for t in tabs if t[0][0].strip() == "Verba" and any("atualizado" in c for c in t[0])), None)
    if resumo is None:
        e.append("falta a tabela de resumo do crédito")
    else:
        esperado = [(i["nome"], i["totais"]["total"]) for i in res["verbas"]]
        if res.get("pagamentos"):
            esperado.append(("Pagamentos abatidos", -round(res["condenacao"] - res["saldo_condenacao"] + res.get("abatido_em_honorarios_e_custas", 0.0) + (res.get("art523") or {}).get("abatido", 0.0), 2)))
        if res.get("honorarios"):
            esperado.append(("Honorários de", res["honorarios"]["valor"]))
        esperado += [(q.get("descricao", "Custas"), q["corrigido"]) for q in res.get("custas", [])]
        esperado += [(n, res[k]) for n, k in (("Multa de 10%", "multa523"), ("Honorários de 10%, art. 523", "honorarios523")) if res.get(k)]
        esperado.append(("Total", res["total"]))
        if len(resumo) - 1 != len(esperado):
            e.append(f"o resumo tem {len(resumo) - 1} linhas, e o resultado pede {len(esperado)}")
        for l, (nome, v) in zip(resumo[1:], esperado):
            x = valor(l[-1]); x = -x if x is not None and l[-1].strip().startswith("(") else x
            if not l[0].strip().startswith(nome) or x is None or abs(x - v) > 0.004:
                e.append(f'resumo, linha "{l[0].strip()}": está {l[-1].strip() or "vazio"}, e o resultado diz {nome}, {brl(v)}')

    # 3. somas das tabelas
    for t in tabs:
        if len(t) < 3 or not t[-1][0].startswith("Total"):
            continue
        for c in range(1, len(t[0])):
            if "(R$)" not in t[0][c] or t[0][c].startswith("Valor original"):
                continue
            fim = valor(t[-1][c]); xs = [(l[c].strip().startswith("("), valor(l[c])) for l in t[1:-1]]
            if fim is not None and any(x is not None for _, x in xs):
                soma = round(sum((-x if neg else x) for neg, x in xs if x is not None), 2)
                if abs(soma - fim) > 0.004:
                    e.append(f'tabela com cabeçalho "{t[0][0]}", coluna "{t[0][c]}": as linhas somam {brl(soma)} e o total diz {brl(fim)}')

    # 4. do item 5 em diante, valor que resultado.json não tem
    conhecidos = set(numeros(res)) | {round(res["condenacao"] - res.get("saldo_condenacao", res["condenacao"]) + res.get("abatido_em_honorarios_e_custas", 0.0) + (res.get("art523") or {}).get("abatido", 0.0), 2), round(res["condenacao"] - res.get("saldo_condenacao", res["condenacao"]), 2),
                                      round(sum(float(q["valor"]) for q in res.get("custas", [])), 2), round(sum(q["corrigido"] for q in res.get("custas", [])), 2)}
    conhecidos.add(round(sum(p.get("sobra", 0.0) for p in res.get("pagamentos") or []) - (res.get("art523") or {}).get("abatido", 0.0), 2))
    for i in res["verbas"]:
        g = {}
        for l in i["linhas"]:
            x = g.setdefault(l["data"][:4], [0.0] * 4)
            for q, k in enumerate(("original", "corrigido", "juros", "total")):
                x[q] = round(x[q] + l[k], 2)
        conhecidos |= {z for x in g.values() for z in x}
    sp = res.get("saldo_por_parcela") or []
    novos = [round(l["juros"] - l["juros_que_restaram"], 2) for l in sp]
    conhecidos |= set(novos) | {round(sum(novos), 2)} | {round(sum(l[k] for l in sp), 2) for k in ("principal", "corrigido", "juros", "total", "juros_que_restaram")}
    for onde, t, tb in partes:
        if not re.match(r"(5|6|7|8|9|\d\d) ", onde):
            continue
        if "RESSALVAS" in onde or "ELEMENTOS DA CONTA" in onde:           # trazem texto e valores do patrono
            continue
        achados = REAIS.findall(t) if tb is None else [l[c].strip().strip("()") for l in tb[1:] for c in range(len(l)) if "(R$)" in tb[0][c] and valor(l[c]) is not None]
        for x in achados:
            if valor(x) not in conhecidos:
                e.append(f'{onde}: o valor R$ {x} não está em resultado.json')
            elif "CONCLUSÃO" in onde and valor(x) != round(res["total"], 2):
                e.append(f"a conclusão diz R$ {x}, e o total do resultado é R$ {brl(res['total'])}")
    fim = [x for o, t, tb in partes if "CONCLUSÃO" in o and tb is None for x in REAIS.findall(t)]
    if brl(res["total"]) not in fim:
        e.append("a conclusão não traz o total do resultado")

    # 5. forma
    for rx, m in ((r"\[COMPLETAR\]", "há campo a completar"), (r"\[\[|\]\]", "há marca de citação não resolvida"),
                  (r"\.json|\.py\b|[A-Z]:\\|_v\d\d", "há nome de arquivo interno ou de versão"), (r"\b(?:[Aa]p[êe]ndice|AP[ÊE]NDICE) (?:[A-Z]|\d+|[IVX]+)\b", "há apêndice, que o memorial não traz")):
        if re.search(rx, tudo):
            e.append(m)
    k = max((i for i, p in enumerate(pars) if p == "REFERÊNCIAS"), default=None)
    if k is None:
        e.append("falta a lista de referências"); k = len(pars)
    lista = [int(x.group(1)) for p in pars[k:] if (x := re.match(r"\[(\d+)\]", p))]
    titulo = {t for o, t, tb in partes if tb is None and o.startswith("4 ") and t.startswith("“") and t.endswith("”")}       # a transcrição pode trazer colchetes do próprio título
    corpo = "\n".join([p for p in pars[:k] if p not in titulo] + [c for t in tabs for l in t for c in l])
    cit = {int(x) for x in re.findall(r"\[(\d+)\]", corpo)}
    if lista != list(range(1, len(lista) + 1)) or cit != set(lista):
        e.append(f"citações e referências não coincidem: citadas {sorted(cit)}, listadas {lista}")
    if not any(re.match(r"OAB/[A-Z]{2} n\.º [\d.]+(-[A-Z])?$", p) for p in pars[:k]):
        e.append('falta a assinatura do patrono na forma "OAB/UF n.º N.NNN"')
    if "Não é laudo pericial" not in tudo:
        e.append("falta o aviso de que o memorial não é laudo")
    for x in e:
        print("CORRIGIR:", x)
    if parcial is None:
        print("AVISO conferência parcial: não há caso.json ao lado de resultado.json, e o documento não foi comparado com o memorial gerado de novo")
    print("AVISO os valores narrados nos itens 2 e 4, nas ressalvas e nos elementos trabalhistas conferem-se por leitura, com o título, assim como a língua dos campos narrativos")
    print("itens a corrigir:", len(e))
    return 1 if e else 3 if parcial is None else 0


if __name__ == "__main__":
    sys.exit(main())
