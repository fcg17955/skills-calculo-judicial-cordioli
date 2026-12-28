#!/usr/bin/env python3
"""Refaz dez contas fictícias (sete, uma por foro, e três de pagamento, conferíveis à mão) e acusa qualquer diferença de
centavo em relação a esperado.json.

Uso: python testes/rodar_testes.py [--memorial] [--pdf] [--gravar]

  --memorial   gera também o memorial e a nota de cada conta e passa o conferidor em cada memorial
  --pdf        com --memorial, exige também o PDF dos dois documentos
  --gravar     regrava esperado.json; só depois de mudança de método conferida por conta feita à parte

Não usa a internet: as séries e os recortes das planilhas oficiais estão em testes/dados (origem em testes/LEIA.md).
Código: 0 tudo igual; 1 há diferença.
"""
import datetime as dt, json, math, os, subprocess, sys, tempfile

for s in (sys.stdout, sys.stderr):
    if hasattr(s, "reconfigure"):
        s.reconfigure(encoding="utf-8", errors="replace")
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
PROG = os.path.join(os.path.dirname(AQUI), "scripts")
sys.path.insert(0, PROG)
import calcular as c
D = dt.date
HOJE = "2026-12-26"            # data da leitura das fichas: o aviso de ficha velha tem teste próprio
erros = []


def rodar(prog, *args):
    r = subprocess.run([sys.executable, "-B", os.path.join(PROG, prog), *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env={**os.environ, "PYTHONUTF8": "1"})
    return r.returncode, r.stdout + r.stderr


def ler(p):
    return json.load(open(p, encoding="utf-8"))


def resumo(r):
    d = {"verbas": {i["nome"]: {"adotada": i["totais"], "leituras": i["alternativas"], **({"contagens": i["alternativas_contagem"]} if "alternativas_contagem" in i else {})} for i in r["verbas"]}}
    if "imputacao" in r:
        d["imputacao"] = r["imputacao"]["alternativas"]
    if "deposito_em_garantia" in r:
        d["deposito_em_garantia"] = r["deposito_em_garantia"]["saldo_se_abatido_no_deposito"]
    for k in ("condenacao", "saldo_condenacao", "subtotal", "multa523", "honorarios523", "total"):
        if k in r:
            d[k] = r[k]
    if "totais_por_leitura" in r:
        d["totais_por_leitura"] = r["totais_por_leitura"]
        ls = {i["leitura"] for i in r["verbas"]}
        if len(ls) == 1 and abs(r["totais_por_leitura"][min(ls)] - r["total"]) >= 0.005:
            erros.append(f"{r['foro']}: o total da leitura adotada não coincide com o total da conta")
    if "honorarios" in r:
        d["honorarios"] = r["honorarios"]["valor"]
    if "custas" in r:
        d["custas"] = [q["corrigido"] for q in r["custas"]]
    return d


def comparar(a, b, onde):
    """a é o esperado; b, o calculado."""
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                erros.append(f"{onde} / {k}: só existe no {'calculado' if k in b else 'esperado'}")
            else:
                comparar(a[k], b[k], f"{onde} / {k}")
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b), 1):
            comparar(x, y, f"{onde} [{i}]")
    elif not isinstance(a, (int, float)) or not isinstance(b, (int, float)) or abs(a - b) >= 0.005:
        erros.append(f"{onde}: esperado {a}, calculado {b}")


def folhas(x):
    return sum(map(folhas, x.values())) if isinstance(x, dict) else sum(map(folhas, x)) if isinstance(x, list) else 1


def provas_externas():
    """Números publicados por terceiro, e não calculados por esta skill. A tolerância é a do arredondamento da fonte."""
    se = c.Series(os.path.join(AQUI, "dados"))
    linhas = []

    def ver(nome, v, alvo, tol):
        linhas.append((nome, v, alvo))
        if abs(v - alvo) > tol:
            erros.append(f"prova externa, {nome}: a fonte diz {alvo:.2f} e o programa dá {v:.2f}")
    aj, ini, fim = D(2021, 1, 5), D(2016, 3, 1), D(2022, 8, 31)
    for nome, leit, d, mais, alvo in (
            ("PJe-Calc, IPCA-E, TRD simples e Selic simples", "padrao", ini, 0, 1378.26),
            ("PJe-Calc, IPCA-E, TRD simples e Selic composta", "selic_composta", ini, 0, 1386.47),
            ("PJe-Calc, IPCA-E, TRD simples e Selic da Receita Federal", "padrao", ini, 1, 1390.33),
            ("PJe-Calc, IPCA-E, TRD composta e Selic da Receita Federal", "trd_composta", ini, 1, 1390.67),
            ("PJe-Calc, só Selic simples", "padrao", aj, 0, 1118.31), ("PJe-Calc, só Selic composta", "selic_composta", aj, 0, 1125.11)):
        f, p = c.conta_trabalho(se, leit, d, aj, fim)
        ver(nome, 1000 * f * (1 + (p + mais) / 100), alvo, 0.035)
    cit = D(2021, 1, 1)
    for fim, alvo in ((D(2025, 9, 30), 4778.98), (D(2026, 6, 30), 5218.27)):
        ver(f"Manual do CJF, Fazenda Pública, {fim:%m/%Y}", sum(sum(c.conta_jf(se, "jf_fazenda", 1000.0, x, max(x, cit), fim)[:2]) for x in (D(2020, 1, 1), D(2020, 2, 1), D(2022, 2, 1))), alvo, 0.70)
    antes, c.CONTAGEM_PR = c.CONTAGEM_PR, "meses_cheios"
    ver("TJPR, contadoria na Apelação Cível n.º 1.173.947-4, meses cheios", 5670.00 * c.conta_civil(se, "tjpr", "um_por_cento", D(2006, 12, 29), None, D(2012, 12, 20))[0], 8099.47, 0.005)
    c.CONTAGEM_PR = antes
    for d, alvo in ((D(2018, 11, 23), 996.45), (D(2018, 11, 26), 996.64), (D(2015, 11, 23), 861.38)):        # a ferramenta não conta o último dia
        ver(f"TJRS, ferramenta do tribunal, IPCA-E de 01/2001 a {d:%d/%m/%Y}", 328.27 * se.rata("7478", D(2001, 1, 1), d - dt.timedelta(1)), alvo, 0.005)
    ver("Manual do CJF, devedor privado, 06/2026", sum(sum(c.conta_jf(se, "jf_civil", 1000.0, x, max(x, D(2005, 1, 1)), D(2026, 6, 30))[:2]) for x in (D(2002, 1, 1), D(2024, 8, 1))), 5772.95, 0.20)
    # De onde vem a diferença com o manual: os fatores de correção coincidem até a décima casa, e ele corta em duas os
    # percentuais e cada valor intermediário. Com o mesmo corte, os três totais dele saem no centavo.
    corta = lambda x: math.floor(round(x * 100, 6)) / 100
    f = lambda a, b: se.prod("7478", a, b)
    for nome, v, alvo in (("jan./2020 a nov./2021", f((2020, 1), (2021, 11)), 1.1420100005), ("fev./2020 a nov./2021", f((2020, 2), (2021, 11)), 1.1339588923),
                          ("set./2025 a maio/2026", f((2025, 9), (2026, 5)), 1.0417234826), ("jan./2002 a jan./2005 e ago./2024 a maio/2026", f((2002, 1), (2005, 1)) * f((2024, 8), (2026, 5)), 1.4590697197)):
        if abs(v - alvo) > 1.5e-10:
            erros.append(f"Manual do CJF, fator de {nome}: o manual diz {alvo:.10f} e o programa dá {v:.10f}")
    poup = corta(sum(se.poupanca(c.prox(k, -1)) for k in c.faixa((2021, 2), (2021, 12))))
    legal, g = corta(se.soma("29543", (2025, 9), (2026, 5))), f((2025, 9), (2026, 5))
    c1 = [corta(1000 * f(a, (2021, 11))) for a in ((2020, 1), (2020, 2))]; j1 = round(sum(corta(v * poup / 100) for v in c1), 2)
    s1, s2 = corta(se.soma("4390", (2021, 12), (2025, 8))), corta(se.soma("4390", (2022, 2), (2025, 8)))
    princ = round(sum(c1) + 1000, 2); juros = round(j1 + corta(sum(c1) * s1 / 100) + corta(j1 * s1 / 100) + corta(1000 * s2 / 100), 2)
    ver("Manual do CJF, Fazenda Pública, 09/2025, com os cortes que ele faz", princ + juros, 4778.98, 0.005)
    p2 = corta(princ * g)
    ver("Manual do CJF, Fazenda Pública, 06/2026, com os cortes que ele faz", p2 + corta(p2 * legal / 100) + corta(juros * g), 5218.27, 0.005)
    v1, v2 = corta(1000 * f((2002, 1), (2005, 1)) * f((2024, 8), (2026, 5))), corta(1000 * f((2024, 8), (2026, 5)))
    t1, t2 = corta(se.soma("4390", (2005, 2), (2024, 8)) + se.soma("29543", (2024, 8), (2026, 5))), corta(se.soma("29543", (2024, 8), (2026, 5)))
    ver("Manual do CJF, devedor privado, 06/2026, com os cortes que ele faz", v1 + corta(v1 * t1 / 100) + v2 + corta(v2 * t2 / 100), 5772.95, 0.005)
    return linhas


def executar(tmp, cfg, nome="x"):
    """Roda calcular.py sobre cfg e devolve (código, resultado ou None, texto)."""
    pasta = os.path.join(tmp, "livre", nome); os.makedirs(pasta, exist_ok=True)
    q = os.path.join(pasta, "caso.json"); json.dump(cfg, open(q, "w", encoding="utf-8"), ensure_ascii=False)
    r = os.path.join(pasta, "resultado.json")
    if os.path.isfile(r):
        os.remove(r)
    cod, txt = rodar("calcular.py", q)
    return cod, ler(r) if os.path.isfile(r) else None, txt


def absoluto(cfg):
    for k in ("pasta_series", "ferramenta"):
        if cfg.get(k) and not os.path.isabs(cfg[k]):
            cfg[k] = os.path.normpath(os.path.join(AQUI, "casos", cfg[k]))
    return cfg


VELHAS = {"tjrs": 49051.94, "tjpr": 53349.44, "um": 188136.96, "faz": 76821.06}


def duas_verbas():
    return [{"nome": "V", "parcelas": [{"data": "2024-01-01", "valor": 1000}, {"data": "2024-05-01", "valor": 5000}], "inicio_correcao": "nenhum", "inicio_juros": "nenhum"}]


def ataques(tmp):
    """Defeitos apontados por revisores adversários: cada um tem de continuar corrigido."""
    dados, mao = os.path.join(AQUI, "dados"), os.path.join(AQUI, "dados_de_mao")
    verba = lambda v, d, corr="nenhum", jur="nenhum", nome="Verba": {"nome": nome, "parcelas": [{"data": d, "valor": v}], "inicio_correcao": corr, "inicio_juros": jur}
    base = {"foro": "tjrs", "leitura": "um_por_cento", "corte": "2024-06-30", "pasta_series": mao}
    pago = lambda v, d="2024-06-15", **k: [{"data": d, "valor": v, "descricao": "Pagamento", "garantia": False, **k}]
    faz = {"foro": "jf_fazenda", "leitura": "manual", "corte": "2025-10-31", "pasta_series": dados, "natureza": "condenacao_em_geral", "requisitorio_expedido": False}
    trab = {"foro": "trabalho", "leitura": "padrao", "corte": "2024-06-30", "ajuizamento": "2024-01-10", "pasta_series": dados}
    gar = {"garantia": True, "entrega": "2024-06-20"}

    # recusas: a combinação que o programa não calcula nunca vira outra em silêncio
    for nome, cfg in {
            "pagamento negativo": {**base, "verbas": [verba(1000, "2024-05-31")], "pagamentos": pago(-100)},
            "parcela negativa": {**base, "verbas": [verba(-1000, "2024-05-31")]},
            "juros trabalhistas excluídos": {**trab, "verbas": [verba(10000, "2024-05-31", "parcela", "nenhum")]},
            "correção trabalhista excluída": {**trab, "verbas": [verba(10000, "2024-05-31", "nenhum", "parcela")]},
            "correção excluída contra a Fazenda": {**faz, "verbas": [verba(1000, "2025-09-10", "nenhum", "parcela")]},
            "juros antes da correção contra a Fazenda": {**faz, "verbas": [verba(1000, "2025-09-10", "parcela", "2024-01-10")]},
            "requisitório já expedido": {**faz, "requisitorio_expedido": True, "verbas": [verba(1000, "2025-09-10", "parcela", "parcela")]},
            "natureza do crédito não informada": {**faz, "natureza": None, "verbas": [verba(1000, "2025-09-10", "parcela", "parcela")]},
            "honorários do art. 523 contra a Fazenda": {**faz, "verbas": [verba(1000, "2025-09-10", "parcela", "parcela")], "art523": {"honorarios": True}},
            "garantia entregue sem o valor": {**base, "verbas": [verba(1000, "2024-05-31")], "pagamentos": pago(200, **gar)},
            "garantia entregue com valor nulo": {**base, "verbas": [verba(1000, "2024-05-31")], "pagamentos": pago(200, valor_entregue=None, **gar)},
            "depósito sem a natureza": {**base, "verbas": [verba(1000, "2024-05-31")], "pagamentos": [{"data": "2024-06-15", "valor": 200, "descricao": "Depósito judicial"}]},
            "art. 523 sem o fim do prazo": {**base, "verbas": [verba(1000, "2024-05-31")], "pagamentos": pago(400), "art523": {"multa": True, "honorarios": True}},
            "campo com nome errado": {**base, "verbas": [verba(1000, "2024-05-31")], "pagamentos": [{"data": "2024-06-15", "valor": 200, "descricao": "Pagamento", "garantía": True}]},
            "campo lógico entre aspas": {**base, "verbas": [verba(1000, "2024-05-31")], "pagamentos": pago(200, garantia="false")},
            "pagamento sem a natureza": {**base, "verbas": [verba(1000, "2024-05-31")], "pagamentos": [{"data": "2024-06-15", "valor": 200}]},
            "custas posteriores ao corte": {**base, "verbas": [verba(1000, "2024-05-31")], "custas": [{"data": "2024-07-10", "valor": 50}]},
            "honorários fora do lugar": {**base, "verbas": [verba(1000, "2024-05-31")], "honorarios": 10},
            "verbas vazias": {**base, "verbas": []},
            "leitura própria de verba contra a Fazenda": {**faz, "verbas": [{**verba(1000, "2025-09-10", "parcela", "parcela"), "leitura": "selic_mantida"}]},
            "índice do título em foro que não o traz": {**base, "foro": "jf_civil", "leitura": "manual", "indice_ate_2024": "INPC", "verbas": [verba(1000, "2024-05-31")]},
            "campo de outro foro": {**base, "contagem": "por_dia", "verbas": [verba(1000, "2024-05-31")]},
            "entrega sem garantia": {**base, "verbas": [verba(1000, "2024-05-31")], "pagamentos": pago(200, entrega="2024-06-20", valor_entregue=200)},
            "campo de várias parcelas em parcela única": {**base, "verbas": [{**verba(1000, "2024-05-31"), "encargos_antes_do_vencimento": False}]},
            "juros depois do corte": {**base, "verbas": [verba(1000, "2024-05-31", jur="2032-01-10")]},
            "art. 523 sem multa nem honorários": {**base, "verbas": [verba(1000, "2024-05-31")], "art523": {"vencimento": "2024-06-10"}},
            "percentual entre aspas": {**base, "verbas": [verba(1000, "2024-05-31")], "honorarios": {"percentual": "10"}},
            "corte futuro": {**base, "corte": "2031-01-31", "verbas": [verba(1000, "2024-05-31")]},
            "parcela a vencer": {**base, "verbas": [verba(1000, "2024-07-01")]},
            "várias parcelas com encargo anterior ao vencimento": {**base, "verbas": [{"nome": "V", "parcelas": [{"data": "2024-01-01", "valor": 1}, {"data": "2024-03-01", "valor": 1}], "inicio_correcao": "nenhum", "inicio_juros": "2023-01-01"}]},
            "pagamento durante a capitalização": {**trab, "leitura": "selic_composta", "verbas": [verba(1000, "2023-05-31", "parcela", "parcela")], "pagamentos": pago(100)}}.items():
        cod, r, txt = executar(tmp, cfg)
        if cod != 2 or r is not None or "RECUSADO" not in txt:
            erros.append(f"ataque, {nome}: tinha de ser recusado, e o código foi {cod}")

    # pagamento de um centavo e pagamento partido em dois: em todos os foros e leituras, com as séries verdadeiras
    for foro, dia in (("tjsc", "2024-03-14"), ("tjsp", "2024-03-14"), ("tjpr", "2024-03-14"), ("tjrs", "2024-03-14"), ("jf_civil", "2024-03-14"), ("jf_civil", "2025-03-14"), ("trabalho", "2025-03-14"), ("tjrs", "2025-03-14")):
        for leit in c.LEITURAS[foro]:
            cfg = {"foro": foro, "leitura": leit, "corte": "2026-11-30", "pasta_series": dados, "verbas": [verba(100000, "2022-03-10", "parcela", "2022-06-15")]}
            if foro in ("tjsc", "tjsp"):
                cfg["ferramenta"] = os.path.join(dados, f"{foro}_planilha_2026-12_recorte.xlsx")
                cfg["verbas"] = [verba(100000, "2019-06-18", "parcela", "2021-09-02")]; dia = "2026-03-12"
            if foro == "trabalho":
                cfg.update(ajuizamento="2022-06-15"); cfg["verbas"][0].update(inicio_correcao="parcela", inicio_juros="parcela")
            cod, sem, txt = executar(tmp, cfg)
            if cod == 2 and "tema1368_selic_cheia" in leit:
                continue
            _, com, txt = executar(tmp, {**cfg, "pagamentos": pago(0.01, dia)})
            if not sem or not com or not 0 <= sem["condenacao"] - com["saldo_condenacao"] <= 0.03:
                erros.append(f"ataque, um centavo pago em {foro}, {leit}: {sem and sem['condenacao']} virou {com and com['saldo_condenacao']} {txt[-200:] if not com else ''}"); continue
            _, um, _ = executar(tmp, {**cfg, "pagamentos": pago(60000, dia)})
            _, dois, _ = executar(tmp, {**cfg, "pagamentos": pago(25000, dia) + pago(35000, dia)})
            if abs(um["saldo_condenacao"] - dois["saldo_condenacao"]) > 0.02:
                erros.append(f"ataque, pagamento partido em {foro}, {leit}: {um['saldo_condenacao']} e {dois['saldo_condenacao']}")

    # inflação de 10% em junho de 2024: 100.000,00 viram 110.000,00, e o centavo pago no dia 15 não muda o fator do mês
    alta = os.path.join(tmp, "alta"); os.makedirs(alta)
    json.dump([{"data": f"01/{m:02d}/2024", "valor": "10" if m == 6 else "0"} for m in range(1, 7)], open(os.path.join(alta, "serie_433.json"), "w"))
    json.dump([{"data": f"01/{m:02d}/2024", "valor": "1"} for m in range(1, 7)], open(os.path.join(alta, "serie_4390.json"), "w"))
    _, r, _ = executar(tmp, {**base, "pasta_series": alta, "verbas": [verba(100000, "2024-06-01", "parcela")], "pagamentos": pago(0.01)})
    if r["saldo_condenacao"] != 109999.99:
        erros.append(f"ataque, centavo com inflação de 10%: o saldo tinha de ser 109999,99 e foi {r['saldo_condenacao']}")

    # empate de vencimento: abate primeiro na que rende juros (art. 355), qualquer que seja a ordem do arquivo. Séries de
    # mão: pagam-se 1.000,00 em 31/05/2024; os juros de maio (10,00) quitam-se antes, e 990,00 abatem na que rende, da
    # qual restam 10,00, com 1% em junho: 10,10 + 1.000,00.
    par = [verba(1000, "2024-01-01", nome="Sem juros"), verba(1000, "2024-01-01", jur="2024-05-01", nome="Com juros")]
    for vs in (par, par[::-1]):
        _, r, _ = executar(tmp, {**base, "verbas": vs, "pagamentos": pago(1000, "2024-05-31")})
        if r["saldo_condenacao"] != 1010.10:
            erros.append(f"ataque, empate de vencimento: o saldo tinha de ser 1.010,10 e foi {r['saldo_condenacao']}")

    # pagamento que cobre tudo: 1.000,00 de condenação, 100,00 de honorários e 100,00 de custas, sem encargos. Pagos 1.200,00,
    # nada resta; pagos 1.150,00, restam 50,00 de honorários; com o prazo do art. 523 vencido antes, a base é o que se pagou, 1.200,00
    tudo = {**base, "verbas": [verba(1000, "2024-01-01")], "honorarios": {"percentual": 10}, "custas": [{"data": "2024-01-10", "valor": 100}]}
    a523 = {"multa": True, "honorarios": True}
    for nome, muda, quer in (("tudo pago", {"pagamentos": pago(1200)}, 0.0), ("faltaram 50", {"pagamentos": pago(1150)}, 50.0), ("dois pagamentos", {"pagamentos": pago(1100, "2024-03-10") + pago(100)}, 0.0),
                             ("tudo pago no prazo", {"pagamentos": pago(1200), "art523": {**a523, "vencimento": "2024-06-20"}}, 0.0), ("tudo pago fora do prazo", {"pagamentos": pago(1200), "art523": {**a523, "vencimento": "2024-05-31"}}, 240.0),
                             ("pago a mais fora do prazo", {"pagamentos": pago(1300), "art523": {**a523, "vencimento": "2024-05-31"}}, 140.0), ("pago além de tudo", {"pagamentos": pago(5000), "art523": {**a523, "vencimento": "2024-05-31"}}, 0.0)):
        _, r, txt = executar(tmp, {**tudo, **muda})
        if not r or abs(r["total"] - quer) > 0.004 or abs(r["totais_por_leitura"]["um_por_cento"] - quer) > 0.004:
            erros.append(f"ataque, honorários e custas, {nome}: o total tinha de ser {quer:.2f} e foi {r and r['total']} {'' if r else txt[-200:]}")

    # o art. 523 não alcança o que venceu depois do prazo: 1.000,00 de janeiro e 5.000,00 de maio, prazo em 31/03 e custas de abril
    sep = {**base, "verbas": duas_verbas(), "honorarios": {"percentual": 10}, "custas": [{"data": "2024-04-10", "valor": 200}], "art523": {**a523, "vencimento": "2024-03-31"}}
    for nome, muda, quer in (("sem pagamento", {}, 6800 + 220), ("tudo o que venceu pago no prazo", {"pagamentos": pago(1100, "2024-03-20")}, 5700), ("o que venceu pago depois do prazo", {"pagamentos": pago(1100, "2024-04-05")}, 5700 + 220)):
        _, r, txt = executar(tmp, {**sep, **muda})
        if not r or abs(r["total"] - quer) > 0.004 or abs(r["totais_por_leitura"]["um_por_cento"] - quer) > 0.004:
            erros.append(f"ataque, art. 523 e parcela posterior ao prazo, {nome}: o total tinha de ser {quer:.2f} e foi {r and r['total']} {'' if r else txt[-200:]}")

    # Paraná com índice do título: INPC de janeiro de 2020 a julho de 2024 e IPCA de agosto de 2024 a novembro de 2026, em meses cheios
    _, r, _ = executar(tmp, {"foro": "tjpr", "leitura": "um_por_cento", "corte": "2026-11-30", "indice_ate_2024": "INPC", "pasta_series": dados, "verbas": [verba(10000, "2020-01-10", "parcela")]})
    x = 10000.0
    for cod, a, b in (("188", (2020, 1), (2024, 7)), ("433", (2024, 8), (2026, 11))):
        for q in ler(os.path.join(dados, f"serie_{cod}.json")):
            if a <= (int(q["data"][6:]), int(q["data"][3:5])) <= b:
                x *= 1 + float(q["valor"]) / 100
    if not r or abs(r["condenacao"] - x) > 0.005:
        erros.append(f"ataque, índice do título no Paraná: tinha de ser {x:.2f} e foi {r and r['condenacao']}")

    # art. 523: a verba que a intimação não alcançou fica fora da base; o depósito em garantia entregue no prazo vem com a outra conta
    duas = {"foro": "tjrs", "leitura": "um_por_cento", "corte": "2024-07-31", "pasta_series": dados, "art523": {"multa": True, "honorarios": True, "vencimento": "2024-07-19"},
            "verbas": [{"nome": n, "parcelas": [{"data": "2024-06-01", "valor": v}], "inicio_correcao": "nenhum", "inicio_juros": "nenhum"} for n, v in (("A", 1000), ("B", 200))]}
    for fora, alvo in ((None, 1440.0), (False, 1400.0)):
        x = json.loads(json.dumps(duas))
        if fora is False:
            x["verbas"][1]["intimada_523"] = False
        _, r, t = executar(tmp, x)
        if not r or r["total"] != alvo:
            erros.append(f"ataque, alcance da intimação do art. 523: tinha de dar {alvo} e deu {r and r['total']} {t[-200:] if not r else ''}")
    x = json.loads(json.dumps(duas)); x["verbas"] = x["verbas"][:1]
    x["pagamentos"] = [{"data": "2024-06-10", "valor": 200, "garantia": True, "entrega": "2024-07-10", "valor_entregue": 205}]
    _, r, t = executar(tmp, x)
    if not r or r["total"] != 954.0 or "995,00" not in t:
        erros.append(f"ataque, depósito em garantia entregue no prazo do art. 523: {r and r['total']} {t[-300:]}")

    # parcela que vence no dia do corte: um centavo pago muda o saldo em um centavo
    alugueis = {"foro": "tjpr", "leitura": "um_por_cento", "corte": "2026-11-30", "pasta_series": dados,
                "verbas": [{"nome": "aluguéis", "mensal": {"inicio": "2026-01", "fim": "2026-11", "dia": 30, "valor": 10000}, "inicio_correcao": "parcela", "inicio_juros": "parcela"}]}
    _, r0, _ = executar(tmp, alugueis)
    _, r1, _ = executar(tmp, {**alugueis, "pagamentos": [{"data": "2026-03-10", "valor": 0.01, "garantia": False}]})
    if not (r0 and r1) or not 0 <= round(r0["total"] - r1["total"], 2) <= 0.03:
        erros.append(f"ataque, parcela no dia do corte: sem pagamento {r0 and r0['total']}, com um centavo pago {r1 and r1['total']}")

    # Santa Catarina, juros anteriores a 11/01/2003: o índice do título rege só o trecho em que a correção corre sozinha
    class Falsa:
        def f(self, col, a, b):
            trechos.append((col, a.isoformat(), b.isoformat()))
            return 1.0
        def p(self, col, a, b):
            return 0.0
    trechos, dia = [], dt.date.fromisoformat
    c.conta_tjsc(Falsa(), {"indice_isolado": "IPCA", "indice_deducao": "IPCA"}, "trecho_a_trecho", 1.0, dia("2001-03-10"), dia("2002-12-10"), dia("2024-06-30"))
    if trechos != [("IPCA", "2001-03-10", "2002-12-10"), ("ICGJ", "2002-12-10", "2003-01-11")]:
        erros.append(f"ataque, índice do título em Santa Catarina antes de 2003: trechos {trechos}")

    # deflação: o corrigido não fica abaixo do nominal (Tema 678 do STJ)
    for foro, ini, fim in (("tjpr", "2022-06-01", "2023-08-31"), ("tjrs", "2023-06-01", "2023-06-30")):
        _, r, _ = executar(tmp, {"foro": foro, "leitura": "um_por_cento", "corte": fim, "pasta_series": dados, "verbas": [verba(10000, ini, "parcela")]})
        if r["condenacao"] != 10000.00:
            erros.append(f"ataque, deflação em {foro}: tinha de ficar em 10000,00 e foi {r['condenacao']}")

    # honorários de parcela que vence depois do pagamento continuam devidos: 1.000,00 pagos com os 100,00 deles em 15/02, e a
    # segunda parcela, de 5.000,00, de março, deve os 500,00 dela
    duas = {**base, "verbas": [{"nome": "V", "parcelas": [{"data": "2024-01-01", "valor": 1000}, {"data": "2024-03-01", "valor": 5000}], "inicio_correcao": "nenhum", "inicio_juros": "nenhum"}], "honorarios": {"percentual": 10}, "pagamentos": pago(1100, "2024-02-15")}
    _, r, _ = executar(tmp, duas)
    if r["total"] != 5500.00:
        erros.append(f"ataque, honorários de parcela posterior ao pagamento: o total tinha de ser 5500,00 e foi {r['total']}")

    # juros anteriores a 2003 e a julho de 2009: valores refeitos por programa escrito à parte
    velha = lambda foro, leit, d, v=10000, **k: executar(tmp, {"foro": foro, "leitura": leit, "corte": "2026-11-30", "pasta_series": dados, "verbas": [verba(v, d, "parcela", "parcela")], **k})[1]
    fz = {"natureza": "condenacao_em_geral", "requisitorio_expedido": False}
    for nome, r, quer in (("TJRS, Tema 1.368 desde 2001", velha("tjrs", "tema1368", "2001-01-15"), VELHAS["tjrs"]), ("TJPR, Tema 1.368 desde 2001", velha("tjpr", "tema1368", "2001-01-15"), VELHAS["tjpr"]),
                          ("TJRS, 1% até o corte desde 2001", velha("tjrs", "um_por_cento_ate_o_corte", "2001-01-15"), VELHAS["um"]), ("Fazenda federal desde 2004", velha("jf_fazenda", "manual", "2004-01-10", **fz), VELHAS["faz"])):
        if not r or abs(r["condenacao"] - quer) > 0.005:
            erros.append(f"ataque, {nome}: tinha de ser {quer:.2f} e foi {r and r['condenacao']}")
    r = executar(tmp, {**faz, "corte": "2026-11-30", "verbas": [verba(1000, "2025-09-10", "parcela", "parcela")], "custas": [{"data": "2022-01-10", "valor": 1000}]})[1]
    if r["custas"][0]["corrigido"] != 1507.19:
        erros.append(f"ataque, custas contra a Fazenda federal: 1507,19 e {r['custas'][0]['corrigido']}")

    # paga no dia em que vence, a parcela não deixa saldo
    for foro in ("tjpr", "tjrs", "jf_civil", "trabalho"):
        cfg = {"foro": foro, "leitura": next(iter(c.LEITURAS[foro])), "corte": "2026-10-31", "pasta_series": dados, "verbas": [verba(100000, "2026-03-10", "parcela", "parcela")], "pagamentos": pago(100000, "2026-03-10")}
        if foro == "trabalho":
            cfg["ajuizamento"] = "2026-02-01"
        _, r, txt = executar(tmp, cfg)
        if not r or r["saldo_condenacao"] != 0:
            erros.append(f"ataque, pagamento no vencimento em {foro}: restou {r and r['saldo_condenacao']} {'' if r else txt[-200:]}")

    # Fazenda federal: o servidor rende 0,5% ao mês até junho de 2009 (manual, item 4.2.2, nota 3), e os 2% ao ano esperam o início dos juros
    _, a, _ = executar(tmp, {**faz, "corte": "2026-11-30", "natureza": "servidor_publico", "verbas": [verba(10000, "2004-12-10", "parcela", "2005-01-10")]})
    _, b, _ = executar(tmp, {**faz, "corte": "2026-11-30", "leitura": "ipca_2_ao_ano", "verbas": [verba(10000, "2025-10-10", "parcela", "2026-06-10")]})
    if a["condenacao"] != 76518.85 or b["condenacao"] != 10559.52:
        erros.append(f"ataque, Fazenda federal: servidor, 76518,85 e {a['condenacao']}; 2% ao ano, 10559,52 e {b['condenacao']}")

    # arquivo que não é JSON: recusa, e não erro do Python
    ruim = os.path.join(tmp, "livre", "ruim.json")
    for t in ('{"foro": "tjrs", "foro": "tjpr"}', "", "{", '{"foro": "tjrs",}', "[]"):
        open(ruim, "w").write(t)
        if rodar("calcular.py", ruim)[0] != 2:
            erros.append(f"ataque, arquivo malformado {t!r}: tinha de ser recusado")

    # prestação mensal: juros só desde o vencimento de cada uma. Seis de 100,00, 1% ao mês: 6 + 5 + 4 + 3 + 2 + 1 = 21,00
    _, r, _ = executar(tmp, {**base, "verbas": [{"nome": "M", "mensal": {"inicio": "2024-01", "fim": "2024-06", "valor": 100}, "inicio_correcao": "nenhum", "inicio_juros": "2023-01-01"}]})
    if r["condenacao"] != 621.00:
        erros.append(f"ataque, prestação mensal: o total tinha de ser 621,00 e foi {r['condenacao']}")

    # Justiça Federal, juros anteriores à correção (dano moral): não podem sumir
    cfg = {"foro": "jf_civil", "leitura": "manual", "corte": "2026-06-30", "pasta_series": dados}
    _, a, _ = executar(tmp, {**cfg, "verbas": [verba(1000, "2025-09-10", "parcela", "2020-01-10")]}); _, b, _ = executar(tmp, {**cfg, "verbas": [verba(1000, "2025-09-10", "parcela", "parcela")]})
    if a["condenacao"] <= b["condenacao"]:
        erros.append("ataque, Justiça Federal: os juros anteriores à correção foram ignorados")


def ataques_externos(tmp):
    """Auditoria externa de 28/12/2026: o que ela achou e foi corrigido, e os dois pontos em que a conta estava certa."""
    dados, mao = os.path.join(AQUI, "dados"), os.path.join(AQUI, "dados_de_mao")
    verba = lambda v, d, corr="nenhum", jur="nenhum", nome="X", **k: {"nome": nome, "parcelas": [{"data": d, "valor": v}], "inicio_correcao": corr, "inicio_juros": jur, **k}
    mensal = lambda **k: {"nome": "M", "mensal": {"inicio": "2024-01", "fim": "2024-02", "valor": 10, **k}, "inicio_correcao": "nenhum", "inicio_juros": "nenhum"}
    pago = lambda v, d, **k: [{"data": d, "valor": v, "garantia": False, "descricao": "Pagamento", **k}]
    base = {"foro": "tjrs", "leitura": "um_por_cento", "corte": "2024-06-30", "pasta_series": mao}
    for nome, muda in {"dia que não é número": {"verbas": [mensal(dia=True)]}, "ano da prestação mensal": {"verbas": [mensal(inicio="0001-01")]}, "honorários em lista vazia": {"verbas": [mensal()], "honorarios": []},
                       "pagamentos fora de lista": {"verbas": [mensal()], "pagamentos": {}}, "valor entregue sem a data": {"verbas": [mensal()], "pagamentos": [{"data": "2024-03-01", "valor": 5, "garantia": True, "entrega": "", "valor_entregue": 5}]},
                       "pagamento anterior a toda a dívida": {"verbas": [verba(8000, "2024-05-01", jur="2024-01-01")], "pagamentos": pago(3000, "2024-03-01")}}.items():
        cod, r, _ = executar(tmp, {**base, **muda})
        if cod != 2 or r is not None:
            erros.append(f"ataque externo, {nome}: tinha de ser recusado, e o código foi {cod}")

    def tem(nome, cfg, frase, quer=True):
        _, r, txt = executar(tmp, cfg)
        if not r or any(frase in a for a in r["avisos"]) != quer:
            erros.append(f"ataque externo, {nome}: o aviso {'faltou' if quer else 'sobrou'} {txt[-200:] if not r else ''}")
        return r or {}
    # art. 523: a descrição do pagamento não o transforma em depósito em garantia, e o que abateu verba não intimada não se diz pago no prazo
    a523 = {"art523": {"multa": True, "honorarios": True, "vencimento": "2024-06-20"}}
    tem("descrição que parece garantia", {**base, **a523, "verbas": [verba(1000, "2024-05-31")], "pagamentos": pago(500, "2024-06-05", descricao="PIX entregue ao credor em 05/06")}, "de depósito em garantia", False)
    r = tem("pagamento em verba não intimada", {**base, **a523, "verbas": [verba(1000, "2024-01-01", nome="A", intimada_523=False), verba(1000, "2024-05-31", nome="B")], "pagamentos": pago(1000, "2024-06-05")}, "abateram dívida que a intimação para pagar não alcançou")
    if r.get("total") != 1200.0 or r["art523"]["pago_no_prazo"] != 0:
        erros.append(f"ataque externo, verba não intimada: total {r.get('total')}, pago no prazo {r.get('art523')}")
    # São Paulo: o total repete a planilha, e o aviso diz o dos dias que ela deixa de fora. No padrão, 2/31 da taxa de agosto de 2024
    sp = {"foro": "tjsp", "corte": "2026-11-30", "pasta_series": dados, "ferramenta": os.path.join(dados, "tjsp_planilha_2026-12_recorte.xlsx")}
    pl = c.TJSP(sp["ferramenta"])
    for leit, j, fr in (("cc02", "2024-08-29", 2 / 31), ("selic_menos_correcao", "2024-08-01", 1.0), ("selic_menos_correcao", "2022-06-16", 15 / 30)):
        r = tem(f"dias sem juros em São Paulo, {leit}, {j}", {**sp, "leitura": leit, "verbas": [verba(10000, "2022-01-10", "parcela", j)]}, "deixa dias sem juros")
        d = D(2024, 8, 30) if leit == "cc02" else D.fromisoformat(j); l = r["verbas"][0]["linhas"][0]
        quer = c.brl(round(l["total"] + l["corrigido"] * fr * pl.v("mes", d) / 100, 2))
        if not any(f"para R$ {quer}, e o total" in a for a in r["avisos"]):
            erros.append(f"ataque externo, dias sem juros em São Paulo, {leit}, {j}: o aviso tinha de dizer R$ {quer}")
    tem("São Paulo sem dia perdido", {**sp, "leitura": "cc02", "verbas": [verba(10000, "2022-01-10", "parcela", "2024-09-01")]}, "deixa dias sem juros", False)
    # avisos de leitura
    tr = {"foro": "trabalho", "leitura": "padrao", "corte": "2026-11-30", "ajuizamento": "2021-01-05", "pasta_series": dados, "verbas": [verba(10000, "2020-03-01", "parcela", "parcela")]}
    r = tem("Selic na base, trabalho", tr, "passaria de R$ 17.690,59 para R$ 18.456,06")
    tem("deflação na subtração, trabalho", {**tr, "leitura": "selic_menos_ipca"}, "08/2024, 08/2025, 08/2026")
    fz = {"foro": "jf_fazenda", "leitura": "manual", "corte": "2026-11-30", "pasta_series": dados, "natureza": "condenacao_em_geral", "requisitorio_expedido": False}
    tem("Selic única contra a Fazenda", {**fz, "verbas": [verba(10000, "2022-01-10", "parcela", "2025-01-10")]}, "a Selic corre desde o início da correção")
    tem("Selic única sem intervalo", {**fz, "verbas": [verba(10000, "2022-01-10", "parcela", "parcela")]}, "a Selic corre desde o início da correção", False)
    pr = {"foro": "tjpr", "leitura": "tema1368", "corte": "2026-11-30", "pasta_series": dados, "verbas": [verba(10000, "2020-01-10", "parcela", "2022-06-25")]}
    tem("dias sem índice no Paraná", pr, "ficam sem índice"); tem("agosto de 2024 no Paraná", pr, "entra inteiro ao lado de 29 dias"); tem("Paraná por dia", {**pr, "contagem": "por_dia"}, "em meses cheios", False)
    # Justiça Federal, pagamento de agosto de 2024: a parte paga rende 1% no mês, e a que fica segue a conta sem pagamento, com a Selic verdadeira
    jf = {"foro": "jf_civil", "leitura": "manual", "corte": "2024-09-30", "pasta_series": dados, "verbas": [verba(100000, "2024-01-10", "parcela", "parcela")]}
    _, sem, _ = executar(tmp, jf); _, com, _ = executar(tmp, {**jf, "pagamentos": pago(0.01, "2024-08-15")})
    if not 0 <= sem["condenacao"] - com["saldo_condenacao"] <= 0.03:
        erros.append(f"Justiça Federal, saldo depois do pagamento de agosto de 2024: {sem['condenacao']} e {com['saldo_condenacao']}")
    # deflação de 2% e inflação de 1,5%: a dívida inteira fica no nominal, e a metade que sobra do pagamento também, porque pagar não pode aumentar o que resta
    baixa = os.path.join(tmp, "baixa"); os.makedirs(baixa)
    json.dump([{"data": f"01/{m:02d}/2024", "valor": {2: "-2", 5: "1.5"}.get(m, "0")} for m in range(1, 7)], open(os.path.join(baixa, "serie_433.json"), "w"))
    df = {**base, "pasta_series": baixa, "verbas": [verba(10000, "2024-01-01", "parcela")]}
    _, sem, _ = executar(tmp, df); _, com, _ = executar(tmp, {**df, "pagamentos": pago(5000, "2024-03-31")})
    if sem["condenacao"] != 10000 or com["saldo_condenacao"] != 5000:
        erros.append(f"deflação com pagamento: {sem['condenacao']} e {com['saldo_condenacao']}")


def ataques_ao_memorial(tmp):
    """O memorial só sai do resultado da mesma entrada, e o conferidor acha o valor trocado em qualquer lugar do cálculo."""
    from docx import Document
    cfg = absoluto(ler(os.path.join(AQUI, "casos", "deposito_em_garantia.json")))
    cfg.update(memorial=MEMORIAL, honorarios={"percentual": 10}, custas=[{"data": "2022-01-10", "valor": 100}], art523={"multa": True, "honorarios": True, "vencimento": "2023-07-15"})
    pasta = os.path.join(tmp, "livre", "memorial"); executar(tmp, cfg, "memorial"); q = os.path.join(pasta, "caso.json")
    for nome, muda in (("outro processo", {"memorial": {**MEMORIAL, "processo": "1111111-11.2025.8.00.0000"}}), ("outro valor", {"custas": [{"data": "2022-01-10", "valor": 900}]})):
        json.dump({**cfg, **muda}, open(q, "w", encoding="utf-8"), ensure_ascii=False)
        cod, txt = rodar("gerar_memorial.py", q)
        if cod != 2 or os.path.isfile(os.path.join(pasta, "memorial_de_calculo.docx")):
            erros.append(f"ataque, memorial com {nome} e resultado antigo: tinha de ser recusado, e o código foi {cod}")
    json.dump(cfg, open(q, "w", encoding="utf-8"), ensure_ascii=False)
    r = os.path.join(pasta, "resultado.json"); res = ler(r)
    for nome, muda, selar in (("aviso grave não conferido", {"graves": ["aviso de teste"]}, True), ("resultado alterado à mão", {"total": res["total"] + 1000}, False)):
        x = {**res, **muda}
        if selar:
            x["resultado_sha256"] = c.selo(x)
        json.dump(x, open(r, "w", encoding="utf-8"), ensure_ascii=False)
        if rodar("gerar_memorial.py", q)[0] != 2:
            erros.append(f"ataque, memorial com {nome}: tinha de ser recusado")
    json.dump(res, open(r, "w", encoding="utf-8"), ensure_ascii=False)
    rodar("gerar_memorial.py", q); m = os.path.join(pasta, "memorial_de_calculo.docx"); z = os.path.join(pasta, "trocado.docx")
    if rodar("conferir_memorial.py", m, r)[0]:
        erros.append("ataque: o memorial certo foi acusado: " + rodar("conferir_memorial.py", m, r)[1]); return
    # memorial íntegro que o conferidor recusava: OAB suplementar, colchete na transcrição do título e apêndice, o órgão; e 28 ressalvas
    certo = {**MEMORIAL, "patrono": {**MEMORIAL["patrono"], "oab": "OAB/SC n.º 12.345-A"}, "criterio_transcricao": "Correção desde o laudo do evento [45], na forma da lei.",
             "sintese": ["A autora operou o apêndice e pediu indenização [[titulo]]."], "ressalvas": [f"Ressalva {i}." for i in range(28)]}
    executar(tmp, {**cfg, "memorial": certo}, "certo"); q2 = os.path.join(tmp, "livre", "certo"); g = rodar("gerar_memorial.py", os.path.join(q2, "caso.json"), "--sem-pdf")
    cod, txt = rodar("conferir_memorial.py", os.path.join(q2, "memorial_de_calculo.docx"), os.path.join(q2, "resultado.json"))
    if cod:
        erros.append(f"ataque externo, memorial íntegro recusado: {g} {txt}")
    elif not any(p.text.startswith("ab) ") for p in Document(os.path.join(q2, "memorial_de_calculo.docx")).paragraphs):
        erros.append("ataque externo, alínea da vigésima oitava ressalva: tinha de ser ab)")
    for nome, muda in (("data que não existe", {"data": "2026-02-30"}), ("credor sem objeto", {"credor": "Maria"})):
        json.dump({**cfg, "memorial": {**MEMORIAL, **muda}}, open(q, "w", encoding="utf-8"), ensure_ascii=False)
        cod, txt = rodar("gerar_memorial.py", q, "--sem-pdf")
        if cod != 2 or "Traceback" in txt:
            erros.append(f"ataque externo, memorial com {nome}: tinha de ser recusado, e o código foi {cod}")
    json.dump(cfg, open(q, "w", encoding="utf-8"), ensure_ascii=False)
    so = os.path.join(tmp, "livre", "sem_caso"); os.makedirs(so, exist_ok=True)
    for f in (m, r):
        open(os.path.join(so, os.path.basename(f)), "wb").write(open(f, "rb").read())
    if rodar("conferir_memorial.py", os.path.join(so, os.path.basename(m)), os.path.join(so, os.path.basename(r)))[0] != 3:
        erros.append("ataque: a conferência sem caso.json tinha de sair com o código 3, de conferência parcial")
    total = f"{res['total']:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    def troca(filtro, de, para):
        d = Document(m); n = 0
        for x in list(d.paragraphs) + [p for t in d.tables for l in t.rows for k in l.cells for p in k.paragraphs]:
            if de in x.text and filtro(x.text):
                novo = x.text.replace(de, para)
                for r_ in x.runs[1:]:
                    r_.text = ""
                x.runs[0].text = novo; n += 1
        d.save(z); return n
    d = Document(m); from docx.oxml import OxmlElement
    alvo = next(p for p in d.paragraphs if "Pelos critérios" in p.text); ins = OxmlElement("w:ins"); r_ = OxmlElement("w:r"); t_ = OxmlElement("w:t"); t_.text = "R$ 99.999,99"; r_.append(t_); ins.append(r_); alvo._p.append(ins); d.save(z)
    if rodar("conferir_memorial.py", z, r)[0] != 1:
        erros.append("ataque, inserção com controle de alterações: o conferidor não viu")
    for marca, texto in (("instrText", 'QUOTE "R$ 999.999,00"'), ("endnoteReference", None)):
        d = Document(m); alvo = next(p for p in d.paragraphs if "Pelos critérios" in p.text); r_ = OxmlElement("w:r"); t_ = OxmlElement("w:" + marca); t_.text = texto; r_.append(t_); alvo._p.append(r_); d.save(z)
        if rodar("conferir_memorial.py", z, r)[0] != 1:
            erros.append(f"ataque externo, {marca}: o conferidor não viu")
    for nome, filtro, de, para in (("total na conclusão", lambda t: "Pelos critérios" in t, total, "999,99"), ("total no resumo", lambda t: t.strip() == total, total, "999,99"),
                                   ("base do art. 523", lambda t: "calculam-se, cada um" in t, "sobre R$", "sobre R$ 777,77 e R$"), ("valor da verba no item 7", lambda t: "A verba tem" in t, "no valor original de R$", "no valor original de R$ 123,45 ou R$"),
                                   ("processo do quadro", lambda t: MEMORIAL["processo"] in t, MEMORIAL["processo"], "2222222-22.2025.8.00.0000"),
                                   ("data de corte", lambda t: "Pelos critérios" in t, "30/06/2024", "31/05/2024"), ("percentual dos honorários", lambda t: "O título fixa honorários" in t, "10%", "20%"),
                                   ("data de parcela", lambda t: t.strip() == "01/01/2022", "01/01/2022", "01/02/2022"), ("fator", lambda t: t.strip() == "1,000000", "1,000000", "1,100000")):
        if not troca(filtro, de, para):
            erros.append(f"ataque, {nome}: o teste não achou o texto a trocar"); continue
        if rodar("conferir_memorial.py", z, r)[0] != 1:
            erros.append(f"ataque, {nome}: o conferidor não viu a troca")


DE_MAO = {
    # Duas parcelas de R$ 5.000,00, de 01/01/2022 e de 01/01/2023, com juros de 1% ao mês e inflação zero (séries de
    # testes/dados_de_mao); corte em 30/06/2024. Em 31/12/2023 os juros somam 1.200,00 e 600,00, e o devido, 11.800,00.
    # Pagamento de 6.000,00. Art. 354: 1.800,00 de juros e 4.200,00 do principal da primeira; restam 800,00 e
    # 5.000,00, que rendem 6% em seis meses: 848,00 + 5.300,00. Parcela a parcela: a primeira recebe 1.200,00 e
    # 4.800,00 e fica com 200,00 (212,00 no corte); a segunda segue inteira, com 18%: 5.900,00.
    "imputacao_juros_e_principal": {"saldo_condenacao": 6148.00, "imputacao": {"art354": 6148.00, "parcela_a_parcela": 6112.00}},
    # Pagamento de 1.500,00. Art. 354: 1.200,00 de juros da primeira e 300,00 dos 600,00 da segunda; no corte,
    # 5.300,00 + 5.300,00 + 300,00 de juros que restaram. Parcela a parcela: 1.200,00 de juros e 300,00 do principal
    # da primeira, que fica com 4.700,00 (4.982,00 no corte); a segunda segue inteira: 5.900,00.
    "imputacao_so_juros": {"saldo_condenacao": 10900.00, "imputacao": {"art354": 10900.00, "parcela_a_parcela": 10882.00}},
    # Depósito de 6.000,00 em garantia, em 30/06/2023, entregue ao credor em 31/12/2023 com saldo de 6.150,00
    # (Tema 677 do STJ). Na entrega: 1.800,00 de juros e 4.350,00 de principal; restam 650,00 e 5.000,00, com 6%:
    # 5.989,00. Se abatesse no depósito: juros de 900,00 e 300,00, principal de 4.800,00; 200,00 e 5.000,00, com 12%.
    "deposito_em_garantia": {"saldo_condenacao": 5989.00, "deposito_em_garantia": 5824.00},
}


def de_mao(novo):
    """Valores calculados à mão, nos comentários de DE_MAO: não dependem de esperado.json."""
    for n, alvo in DE_MAO.items():
        if n not in novo:
            erros.append(f"{n}: caso de mão não rodou"); continue
        comparar(alvo, {k: novo[n].get(k) for k in alvo}, f"conta de mão, {n}")


def indice_do_rs(tmp):
    """No TJRS, o índice anterior a 30/08/2024 sai do título: o nome da leitura e o memorial têm de dizer o índice usado."""
    cfg = ler(os.path.join(AQUI, "casos", "tjrs.json")); cfg.update(indice_ate_2024="INPC", pasta_series=os.path.join(AQUI, "dados"), memorial=MEMORIAL)
    pasta = os.path.join(tmp, "tjrs_inpc"); os.makedirs(pasta); q = os.path.join(pasta, "caso.json")
    json.dump(cfg, open(q, "w", encoding="utf-8"), ensure_ascii=False)
    if rodar("calcular.py", q)[0] not in (0, 3) or rodar("gerar_memorial.py", q)[0] not in (0, 3):
        erros.append("TJRS com INPC: a conta ou o memorial não rodaram"); return
    r = ler(os.path.join(pasta, "resultado.json"))
    if not r["nomes_leituras"][r["leitura"]].startswith("INPC"):
        erros.append("TJRS com INPC: o nome da leitura não diz o índice usado")
    from docx import Document
    d = Document(os.path.join(pasta, "memorial_de_calculo.docx"))
    txt = "\n".join([p.text for p in d.paragraphs] + [c.text for t in d.tables for l in t.rows for c in l.cells])
    if "inpc até 29/08/2024 e ipca depois" not in txt.lower().replace("\u00a0", " "):     # as siglas saem em versalete, com letra minúscula
        erros.append("TJRS com INPC: o memorial não diz o índice usado")


def fichas():
    """A data e a lista do que vigiar têm de ser as mesmas em vigencia.json e na ficha de cada órgão, e o aviso de ficha velha tem de sair."""
    ref = os.path.join(os.path.dirname(AQUI), "references"); v = ler(os.path.join(ref, "vigencia.json"))
    onde = {"jf_civil": "justica-federal.md", "jf_fazenda": "justica-federal.md", "trabalho": "justica-do-trabalho.md"}
    for k in ["todos", *c.LEITURAS]:
        if k not in v:
            erros.append(f"vigencia.json não tem {k}"); continue
        linha = f"**Lida em {c.br(D.fromisoformat(v[k]['lida_em']))}. Vigiar:** " + "; ".join(v[k]["vigiar"]) + "."
        if linha not in open(os.path.join(ref, onde.get(k, "tribunais.md")), encoding="utf-8").read():
            erros.append(f"a ficha de {k} não repete a data e a lista de vigencia.json")
        lida = D.fromisoformat(min(v["todos"]["lida_em"], v[k]["lida_em"]))
        for dias, quer in ((v["prazo_dias"], 0), (v["prazo_dias"] + 1, 1)):
            c.avisos.clear(); c.graves.clear()
            if k != "todos" and (c.vigencia(k, lida + dias * c.UM) is None or len(c.graves) != quer):
                erros.append(f"aviso de ficha velha errado em {k}, {dias} dias depois da leitura")


MEMORIAL = {"processo": "0000000-00.2025.8.00.0000", "juizo": "a 1ª Vara de Exemplo", "credor": {"nome": "Maria Exemplo da Silva", "documento": "CPF n.º 000.000.000-00"},
            "devedor": {"nome": "Empresa Exemplo S.A.", "documento": "CNPJ n.º 00.000.000/0001-00"}, "patrono": {"nome": "Fulano de Tal Advogado", "oab": "OAB/SC n.º 00.000"},
            "titulo_executivo": "Sentença de 10 de março de 2026", "titulo_referencia": "BRASIL. 1ª Vara de Exemplo. Processo n.º 0000000-00.2025.8.00.0000. Sentença, 10 mar. 2026.",
            "versao_ferramenta": "dezembro de 2026", "sintese": ["Caso fictício, escrito para testar o programa [[titulo]]."], "criterio_transcricao": "Correção monetária e juros de mora na forma da lei.",
            "criterio_local": "no dispositivo da sentença", "analise_criterio": ["Texto fictício."], "local": "Exemplo/SC", "data": "2026-12-26"}


def main():
    esp_arq = os.path.join(AQUI, "esperado.json"); novo = {}
    esperado = ler(esp_arq) if os.path.isfile(esp_arq) else {}
    casos = sorted(f[:-5] for f in os.listdir(os.path.join(AQUI, "casos")) if f.endswith(".json"))
    with tempfile.TemporaryDirectory(prefix="testes_calculo_") as tmp:
        for n in casos:
            pasta = os.path.join(tmp, n); os.makedirs(pasta); q = os.path.join(pasta, "caso.json")
            cfg = absoluto(ler(os.path.join(AQUI, "casos", n + ".json"))); cfg["memorial"] = MEMORIAL
            json.dump(cfg, open(q, "w", encoding="utf-8"), ensure_ascii=False)
            cod, txt = rodar("calcular.py", q, "--hoje", HOJE)
            if cod != 0:
                erros.append(f"{n}: calcular.py terminou com {cod}, e tinha de terminar com 0: {txt.strip()[-300:]}"); continue
            novo[n] = resumo(ler(os.path.join(pasta, "resultado.json")))
            antes = len(erros); comparar(esperado.get(n, {}), novo[n], n)
            print(f"{'igual    ' if len(erros) == antes else 'DIFERENTE'} {n}: {folhas(novo[n])} valores, total {novo[n]['total']:.2f}")
            if "--memorial" in sys.argv:
                cod, txt = rodar("gerar_memorial.py", q, "--saida", pasta)
                sem_pdf = "PDF: nem o Word" in txt
                if cod not in (0, 3) or txt.count("COMPLETAR ") > (2 if sem_pdf else 0) or (sem_pdf and "--pdf" in sys.argv):
                    erros.append(f"{n}: gerar_memorial.py terminou com {cod}: {txt.strip()[-300:]}"); continue
                cod, txt = rodar("conferir_memorial.py", os.path.join(pasta, "memorial_de_calculo.docx"), os.path.join(pasta, "resultado.json"))
                print(f"          memorial e nota {'sem PDF' if sem_pdf else 'com PDF'}; conferidor: {txt.strip().splitlines()[-1]}")
                if cod:
                    erros.append(f"{n}: conferidor do memorial: {txt.strip()}")
        ruim = os.path.join(tmp, "recusa.json")
        for cfg, que in (({**ler(os.path.join(AQUI, "casos", "tjrs.json")), "pasta_series": os.path.join(AQUI, "dados"), "fazenda_publica": True}, "Fazenda Pública na Justiça Estadual"),
                         ({**ler(os.path.join(AQUI, "casos", "justica_federal_fazenda.json")), "pasta_series": os.path.join(AQUI, "dados"),
                           "pagamentos": [{"data": "2025-01-31", "valor": 100}]}, "pagamento feito pela Fazenda Pública na Justiça Federal"),
                         ({**ler(os.path.join(AQUI, "casos", "justica_federal_privado.json")), "pasta_series": os.path.join(AQUI, "dados"),
                           "fazenda_publica": True}, "Fazenda Pública no foro de devedor privado da Justiça Federal")):
            json.dump(cfg, open(ruim, "w", encoding="utf-8"))
            if rodar("calcular.py", ruim)[0] != 2:
                erros.append(f"recusa: {que} tinha de ser recusado")
        cfg = ler(os.path.join(AQUI, "casos", "deposito_em_garantia.json"))
        # A multa incide sobre o saldo (5.989,00) e sobre os 6.150,00 entregues depois do prazo: 10% de 12.139,00
        for a523, quer, multa in (({"multa": True, "vencimento": "2023-07-15"}, 0, 1213.90), ({"multa": True, "vencimento": "2024-01-15"}, 0, 598.90)):
            cfg.update(pasta_series=os.path.join(AQUI, "dados_de_mao"), art523=a523)
            json.dump(cfg, open(ruim, "w", encoding="utf-8"))
            cod, txt = rodar("calcular.py", ruim)
            if cod != quer or f"multa523 {multa}" not in txt:
                erros.append(f"art. 523 com depósito em garantia, {a523}: código {cod}, e a multa tinha de ser {multa:.2f}")
        fichas()
        de_mao(novo)
        ataques(tmp)
        ataques_externos(tmp)
        ataques_ao_memorial(tmp)
        if "--memorial" in sys.argv:
            indice_do_rs(tmp)
    for n in sorted(set(esperado) - set(casos)):
        erros.append(f"{n}: está em esperado.json e não tem caso")
    if "--gravar" in sys.argv:
        json.dump(novo, open(esp_arq, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("gravado:", esp_arq); erros.clear()
    print()
    for nome, v, alvo in provas_externas():
        print(f"{nome}: fonte {alvo:.2f}, programa {v:.2f}, diferença {v - alvo:+.2f}")
    print()
    for x in erros:
        print("DIFERENÇA", x)
    print(f"casos: {len(casos)}; diferenças: {len(erros)}")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
