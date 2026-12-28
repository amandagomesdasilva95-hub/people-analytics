"""Desenha o protótipo das 4 páginas do painel (HTML), com os mesmos dados do Power BI."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from conferencia import AREA, indicadores, t  # noqa: E402

ROXO, AZUL, ROSA, CINZA = "#5b2fd0", "#2a8cf0", "#e0457b", "#c9c6d6"
LOGO = '<svg viewBox="12 14 72 72" width="48" height="48"><g fill="none" stroke-linecap="round" stroke-width="11"><path d="M22 76 48 24" stroke="#8f6bff"/><path d="M48 24 74 76" stroke="#4ba3ff"/></g><circle cx="48" cy="62" r="7.5" fill="#ff6f9c"/></svg>'
n = lambda v, c=1: f"{v:,.{c}f}".replace(",", "_").replace(".", ",").replace("_", ".")
mov, orc, clima = t["tb_gold_fato_movimentacoes"], t["tb_gold_fato_orcamentos"], t["tb_gold_fato_pesquisas_clima"]
A25, A24 = indicadores(2025), indicadores(2024)
POR_AREA = {AREA[i]: indicadores(2025, i) for i in AREA.index}
rotulo = t["tb_gold_dim_calendarios"].drop_duplicates("no_ano_mes").set_index("no_ano_mes")["ds_mes_ano"]
mes = lambda d: rotulo[d.year * 100 + d.month]


def texto(x, y, s, tam=11, cor="#5e5a70", anc="start", peso=400):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{tam}" fill="{cor}" text-anchor="{anc}" font-weight="{peso}">{s}</text>'


def quadro(titulo, desenho, w, h, legenda=None):
    leg = "".join(f'<span><i style="background:{c}"></i>{nome}</span>' for nome, c in (legenda or []))
    return (f'<section style="width:{w}px;height:{h}px"><h2>{titulo}</h2><div class="leg">{leg}</div>'
            f'<svg width="{w - 32}" height="{h - 76}">{desenho(w - 32, h - 76)}</svg></section>')


def barras(dados, fmt, destaque=()):
    def d(w, h):
        mx, passo, s = max(dados.values()), h / len(dados), ""
        for i, (k, v) in enumerate(dados.items()):
            y, larg = i * passo + passo / 2, (w - 190) * v / mx
            s += texto(108, y + 4, k, anc="end")
            s += f'<rect x="116" y="{y - 10}" width="{larg:.1f}" height="20" rx="3" fill="{ROSA if k in destaque else ROXO}"/>'
            s += texto(122 + larg, y + 4, fmt(v), cor="#1c1830", peso=600)
        return s
    return d


def linhas(rot, series, fmt, ymin=0.0):
    """series = [(valores, cor)]; rótulo só no primeiro e no último ponto."""
    def d(w, h):
        todos = [v for vs, _ in series for v in vs]
        mx = max(todos) * 1.08 if ymin == 0 else max(todos) + (max(todos) - ymin) * .15
        X = lambda i: 44 + i * (w - 96) / (len(rot) - 1)
        Y = lambda v: h - 26 - (v - ymin) / (mx - ymin) * (h - 50)
        s = f'<line x1="30" x2="{w - 20}" y1="{h - 26}" y2="{h - 26}" stroke="{CINZA}"/>'
        salto = max(1, len(rot) // 6)
        s += "".join(texto(X(i), h - 8, r, anc="middle") for i, r in enumerate(rot) if i % salto == 0)
        for j, (vs, cor) in enumerate(series):
            s += f'<polyline fill="none" stroke="{cor}" stroke-width="2" points="{" ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(vs))}"/>'
            for i in (0, len(vs) - 1):
                acima = vs[i] >= max(o[0][i] for o in series)
                s += f'<circle cx="{X(i):.1f}" cy="{Y(vs[i]):.1f}" r="4" fill="{cor}"/>'
                s += texto(X(i), Y(vs[i]) + (-10 if acima else 19), fmt(vs[i]), cor="#1c1830", anc="middle", peso=600)
        return s
    return d


def colunas(rot, a, b):
    def d(w, h):
        mx, passo = max(a + b), (w - 10) / len(rot)
        s = f'<line x1="0" x2="{w}" y1="{h - 24}" y2="{h - 24}" stroke="{CINZA}"/>'
        for i, r in enumerate(rot):
            x = i * passo + passo / 2
            for v, dx, cor in ((a[i], -15, ROXO), (b[i], 1, AZUL)):
                alt = (h - 46) * v / mx
                s += f'<rect x="{x + dx:.1f}" y="{h - 24 - alt:.1f}" width="14" height="{alt:.1f}" rx="2" fill="{cor}"/>'
                s += texto(x + dx + 7, h - 28 - alt, v, 10, anc="middle")
            s += texto(x, h - 7, r, anc="middle")
        return s
    return d


def cartao(nome, valor, detalhe):
    return f'<div class="k"><p>{nome}</p><b>{valor}</b><small>{detalhe}</small></div>'


def pagina(num, titulo, conclusao, cartoes, corpo):
    return (f'<main id="p{num}"><header>{LOGO}<div><h1>{titulo}</h1><p>{conclusao}</p></div><div class="f"><span>Ano: 2025</span>'
            f'<span>Área: todas</span></div></header><div class="ks">{"".join(cartoes)}</div><div class="g">{"".join(corpo)}</div>'
            f'<footer>Protótipo do painel. Dados simulados.</footer></main>')


g = mov.assign(custo=mov["vl_salario_brl"] + mov["vl_hora_extra_brl"] + mov["vl_encargo_brl"]).groupby("data_mes").sum()
g["medio"] = (g["qt_ativo_inicial"] + g["qt_ativo_final"]) / 2
g["t12"] = 100 * g["qt_desligamento"].rolling(12).sum() / g["medio"].rolling(12).mean()
g25, m24 = g[g.index.year == 2025], [mes(d) for d in g.index]
m25 = [mes(d) for d in g25.index]
t12 = g.loc[g.index.year == 2025, "t12"]
orc25 = orc[orc["data_mes"].dt.year == 2025].groupby("data_mes")["vl_orcado_brl"].sum()
he = mov[mov["id_area_fk"] == 2].groupby("data_mes")[["vl_hora_extra_brl", "vl_salario_brl"]].sum()
he = 100 * he["vl_hora_extra_brl"] / he["vl_salario_brl"]
fav = clima.assign(f=clima["no_nota_engajamento"] >= 4)
fav_t = 100 * fav.groupby("data_mes")["f"].mean()
fav_op = 100 * fav[fav["id_area_fk"] == 2].groupby("data_mes")["f"].mean()
area = lambda k: dict(sorted(((a, v[k]) for a, v in POR_AREA.items()), key=lambda x: -x[1]))
p1 = lambda v: n(v) + "%"
var = lambda k, u=" p.p.": f"{A25[k] - A24[k]:+.1f}{u} vs. 2024".replace(".", ",", 1)
s2 = lambda ini, fim: he[(he.index >= ini) & (he.index <= fim)].mean()

paginas = [
    pagina(1, "Resumo executivo", "O quadro está estável, mas o custo passou do orçamento e o engajamento caiu.",
           [cartao("Headcount", n(A25["Headcount"], 0), f"{A25['Headcount'] - A24['Headcount']:+.0f} vs. 2024"),
            cartao("Turnover", p1(A25["Turnover %"]), var("Turnover %")),
            cartao("Custo total", f"R$ {n(A25['Custo total (R$ mi)'])} mi", f"{n(A25['Desvio %'])}% acima do orçado"),
            cartao("Hora extra / salário", p1(A25["Hora extra % do salário"]), var("Hora extra % do salário")),
            cartao("Favorabilidade", p1(A25["Favorabilidade %"]), var("Favorabilidade %"))],
           [quadro("Headcount no fim do mês", linhas(m25, [(list(g25["qt_ativo_final"]), ROXO)], lambda v: n(v, 0)), 600, 448),
            quadro("Turnover em 2025 por área", barras(area("Turnover %"), p1, ["Vendas"]), 600, 448)]),
    pagina(2, "Movimentação de pessoas", "Vendas concentra a perda de pessoas e mantém a pressão por reposição.",
           [cartao("Admissões", n(A25["Admissões"], 0), f"{A25['Admissões'] - A24['Admissões']:+.0f} vs. 2024"),
            cartao("Desligamentos", n(A25["Desligamentos"], 0), f"{A25['Desligamentos'] - A24['Desligamentos']:+.0f} vs. 2024"),
            cartao("Turnover", p1(A25["Turnover %"]), var("Turnover %")),
            cartao("Turnover voluntário", p1(A25["Turnover voluntário %"]), var("Turnover voluntário %"))],
           [quadro("Admissões e desligamentos por mês", colunas(m25, list(g25["qt_admissao"]), list(g25["qt_desligamento"])), 700, 448,
                   [("Admissões", ROXO), ("Desligamentos", AZUL)]),
            quadro("Turnover acumulado em 12 meses", linhas([mes(d) for d in t12.index], [(list(t12), ROXO)], p1), 500, 448)]),
    pagina(3, "Custos de pessoal", "A hora extra em Operações puxou o estouro do orçamento no segundo semestre.",
           [cartao("Custo total", f"R$ {n(A25['Custo total (R$ mi)'])} mi", "salários, hora extra e encargos"),
            cartao("Custo orçado", f"R$ {n(A25['Custo orçado (R$ mi)'])} mi", "plano do ano"),
            cartao("Desvio", f"R$ {n(A25['Custo total (R$ mi)'] - A25['Custo orçado (R$ mi)'], 2)} mi", f"{n(A25['Desvio %'])}% acima do orçado"),
            cartao("Hora extra / salário", p1(A25["Hora extra % do salário"]), var("Hora extra % do salário"))],
           [quadro("Realizado e orçado (R$ mi, eixo a partir de 4,5)", linhas(m25, [(list(g25["custo"] / 1e6), ROXO), (list(orc25 / 1e6), AZUL)],
                   lambda v: n(v, 2), 4.5), 420, 448, [("Realizado", ROXO), ("Orçado", AZUL)]),
            quadro("Desvio do orçamento por área", barras(area("Desvio %"), p1, ["Operações"]), 380, 448),
            quadro("Hora extra sobre o salário", linhas(m25, [(list(100 * g25["vl_hora_extra_brl"] / g25["vl_salario_brl"]), ROXO)], p1), 380, 448)]),
    pagina(4, "Engajamento e desempenho", "Operações teve a menor favorabilidade de 2025, no ano em que as horas extras subiram.",
           [cartao("Engajamento médio", n(A25["Engajamento médio"], 2), "nota de 1 a 5"),
            cartao("Favorabilidade", p1(A25["Favorabilidade %"]), var("Favorabilidade %")),
            cartao("Desempenho médio", n(A25["Desempenho médio"], 2), "nota de 1 a 5")],
           [quadro("Favorabilidade por pesquisa", linhas([mes(d) for d in fav_t.index if d.year == 2025], [(list(fav_t[fav_t.index.year == 2025]), ROXO)], p1), 600, 448),
            quadro("Favorabilidade em 2025 por área", barras(area("Favorabilidade %"), p1, ["Operações"]), 600, 448)])]

CAPA = (f'<main id="p0">{LOGO}<h1>People Analytics</h1><p>Dados de pessoas para decidir melhor. Por Amanda Gomes.</p><div class="bs">'
        + "".join(f"<b>{x}</b>" for x in ("Resumo executivo", "Movimentação de pessoas", "Custos de pessoal", "Engajamento e desempenho"))
        + '</div><footer>Empresa fictícia, dados simulados. Os filtros de ano e área valem para todas as páginas.</footer></main>')
CSS = """body{margin:0;font-family:"Segoe UI",system-ui,sans-serif;color:#1c1830}main{width:1280px;height:720px;box-sizing:border-box;padding:24px 32px;background:#f6f5fb;position:relative}
header{display:flex;justify-content:space-between;gap:16px;align-items:center;margin:-24px -32px 0;padding:0 32px;height:88px;background:#1e1546;color:#fff}header>div:nth-of-type(1){flex:1}h1{font-size:24px;margin:0;color:#fff}.f{color:#1c1830}header p{margin:4px 0 0;font-size:15px}.f span{background:#fff;border:1px solid #c9c6d6;border-radius:4px;padding:7px 12px;font-size:12px;margin-left:8px}.f{padding-top:8px}
.ks{display:flex;gap:16px;margin:18px 0 16px}.k{flex:1;background:#fff;border:1px solid #e4e1ef;border-radius:6px;padding:12px 16px}.k p{margin:0;font-size:12px;color:#5e5a70}.k b{display:block;font-size:26px;margin:2px 0}.k small{color:#5e5a70;font-size:12px}
.g{display:flex;gap:16px}section{background:#fff;border:1px solid #e4e1ef;border-radius:6px;padding:14px 16px;box-sizing:border-box;overflow:hidden}h2{font-size:14px;margin:0}.leg{height:20px;font-size:12px;color:#5e5a70;padding-top:6px}.leg span{margin-right:14px}.leg i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px}
#p0{background:#1e1546;color:#cfc8ee;padding:96px 56px}#p0>svg{position:absolute;width:168px;height:168px}#p0 h1{font-size:64px;margin:12px 0 0 200px}#p0>p{font-size:21px;margin:8px 0 0 200px}.bs{position:absolute;top:400px;display:flex;gap:16px}.bs b{width:280px;height:120px;border-radius:6px;background:#fff;color:#5b2fd0;font-size:19px;display:flex;align-items:center;justify-content:center;text-align:center}#p0 footer{color:#cfc8ee;font-size:13px;bottom:36px}
footer{position:absolute;bottom:14px;font-size:11px;color:#5e5a70}"""
saida = Path(sys.argv[1] if len(sys.argv) > 1 else "prototipo.html")
saida.write_text(f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Protótipo</title><style>{CSS}</style>{CAPA}{"".join(paginas)}</html>', encoding="utf-8")
print("Hora extra em Operações: 1º sem {} | 2º sem {}".format(p1(s2("2025-01-01", "2025-06-30")), p1(s2("2025-07-01", "2025-12-31"))))
print("Favorabilidade em Operações:", [p1(v) for v in fav_op], "| empresa:", [p1(v) for v in fav_t])
print("Turnover 12 meses:", p1(t12.iloc[0]), "->", p1(t12.iloc[-1]))
