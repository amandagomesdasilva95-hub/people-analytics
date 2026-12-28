"""Gera a base FICTÍCIA do painel em modelo estrela (um arquivo Excel, uma aba por tabela).

O formato é Excel, e não CSV, para o Power BI ler datas e decimais sem depender
do idioma do computador. Os padrões (mais saídas em Vendas, horas extras subindo
em Operações no 2º semestre de 2025) foram definidos aqui: não são achados reais.
"""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
SAIDA = Path(__file__).resolve().parents[1] / "dados" / "base_painel.xlsx"
MESES = pd.date_range("2024-01-31", "2025-12-31", freq="ME")
ENCARGOS = 0.45  # encargos e benefícios sobre o salário (premissa)

# área: (quadro inicial, risco mensal de saída, % de hora extra sobre o salário)
AREAS = {1: ("Vendas", 260, 0.030, 0.05), 2: ("Operações", 240, 0.016, 0.06),
         3: ("Atendimento", 140, 0.022, 0.04), 4: ("Administrativo", 90, 0.009, 0.02),
         5: ("Tecnologia", 70, 0.012, 0.02)}
NIVEIS = {"Operacional": 2400, "Analista": 4500, "Especialista": 7500, "Liderança": 11000}

pessoas, meses, clima, desempenho = [], [], [], []


def admitir(id_area, data):
    nivel = rng.choice(list(NIVEIS), p=[0.55, 0.27, 0.10, 0.08])
    pessoas.append({"id_colaborador": len(pessoas) + 1, "id_area": id_area, "nivel": nivel,
                    "genero": rng.choice(["Feminino", "Masculino"], p=[0.48, 0.52]),
                    "faixa_etaria": rng.choice(["até 29", "30 a 44", "45 ou mais"], p=[0.33, 0.48, 0.19]),
                    "data_admissao": data, "data_desligamento": pd.NaT, "tipo_desligamento": None,
                    "_salario": round(NIVEIS[nivel] * rng.normal(1, 0.10), -1)})


for id_area, (_, quadro, _, _) in AREAS.items():
    for _ in range(quadro):
        admitir(id_area, MESES[0].replace(day=1) - pd.Timedelta(days=int(rng.exponential(1300)) + 1))

for fim in MESES:
    inicio, vagas = fim.replace(day=1), []
    crise = fim >= pd.Timestamp("2025-07-01")
    if fim.month == 5:  # reajuste anual
        for p in pessoas:
            p["_salario"] = round(p["_salario"] * 1.05, -1)
    ativos = [p for p in pessoas if pd.isna(p["data_desligamento"])]
    for p in ativos:
        _, _, risco, extra = AREAS[p["id_area"]]
        em_crise = crise and p["id_area"] == 2
        novo = (inicio - p["data_admissao"]).days < 365
        if rng.random() < risco * (1.6 if novo else 0.85) * (1.7 if em_crise else 1):
            p["data_desligamento"] = inicio + pd.Timedelta(days=int(rng.integers(0, 28)))
            p["tipo_desligamento"] = "Voluntário" if rng.random() < 0.66 else "Involuntário"
            vagas.append(p["id_area"])
    novos = len(pessoas)
    for id_area in vagas:
        if rng.random() < 0.95:
            admitir(id_area, inicio + pd.Timedelta(days=int(rng.integers(0, 28))))
    for _ in range(rng.poisson(1.5)):
        admitir(int(rng.integers(1, 6)), inicio + pd.Timedelta(days=int(rng.integers(0, 28))))
    for p in ativos + pessoas[novos:]:
        saiu, entrou = pd.notna(p["data_desligamento"]), p["data_admissao"] >= inicio
        em_crise = crise and p["id_area"] == 2
        taxa = AREAS[p["id_area"]][3] * (2.3 if em_crise else 1)
        meses.append({"data_mes": fim, "id_colaborador": p["id_colaborador"], "id_area": p["id_area"],
                      "ativo_inicio": int(not entrou), "ativo_fim": int(not saiu),
                      "admissao": int(entrou), "desligamento": int(saiu),
                      "desligamento_voluntario": int(saiu and p["tipo_desligamento"] == "Voluntário"),
                      "vl_salario": p["_salario"],
                      "vl_hora_extra": round(p["_salario"] * taxa * rng.gamma(2, 0.5), 2),
                      "vl_encargos": round(p["_salario"] * ENCARGOS, 2)})
        if fim.month in (6, 12) and not saiu and rng.random() < 0.85:
            media = {1: 3.5, 2: 3.8, 3: 3.6, 4: 3.9, 5: 4.0}[p["id_area"]] - (0.7 if em_crise else 0)
            clima.append({"data_mes": fim, "id_colaborador": p["id_colaborador"], "id_area": p["id_area"],
                          "nota_engajamento": int(np.clip(round(rng.normal(media, 0.9)), 1, 5))})
        if fim.month == 12 and not saiu:
            desempenho.append({"data_mes": fim, "id_colaborador": p["id_colaborador"], "id_area": p["id_area"],
                               "nota_desempenho": int(np.clip(round(rng.normal(3.4, 0.8)), 1, 5))})

mov = pd.DataFrame(meses)
# Orçamento: quadro de janeiro x salário médio do mês, com hora extra no nível planejado
quadro_jan = mov[mov["data_mes"].dt.month == 1].groupby(["id_area", mov["data_mes"].dt.year])["ativo_inicio"].sum()
orcamento = []
for (fim, id_area), g in mov.groupby(["data_mes", "id_area"]):
    base = quadro_jan[(id_area, fim.year)] * g["vl_salario"].mean() * 1.01
    orcamento.append({"data_mes": fim, "id_area": id_area,
                      "vl_orcado": round(base * (1 + ENCARGOS + AREAS[id_area][3]), -2)})

NOMES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
dias = pd.date_range("2024-01-01", "2025-12-31")
calendario = pd.DataFrame({
    "id_calendario_pk": dias.strftime("%Y%m%d").astype(int), "no_ano": dias.year,
    "no_ano_mes": dias.year * 100 + dias.month, "dt_calendario": dias,
    "ds_mes_ano": [f"{NOMES[d.month - 1]}/{d:%y}" for d in dias]})

# Padrão de colunas: o prefixo diz o tipo da informação; chaves terminam em _pk ou _fk
PADRAO = {"id_colaborador": "id_colaborador_fk", "id_area": "id_area_fk",
          "ativo_inicio": "qt_ativo_inicial", "ativo_fim": "qt_ativo_final",
          "admissao": "qt_admissao", "desligamento": "qt_desligamento",
          "desligamento_voluntario": "qt_desligamento_voluntario", "vl_salario": "vl_salario_brl",
          "vl_hora_extra": "vl_hora_extra_brl", "vl_encargos": "vl_encargo_brl", "vl_orcado": "vl_orcado_brl",
          "nota_engajamento": "no_nota_engajamento", "nota_desempenho": "no_nota_desempenho"}


def fato(linhas):
    f = pd.DataFrame(linhas)
    f.insert(0, "id_calendario_fk", f.pop("data_mes").dt.strftime("%Y%m%d").astype(int))
    return f.rename(columns=PADRAO)


dim_colaborador = pd.DataFrame(pessoas).rename(columns={
    "id_colaborador": "id_colaborador_pk", "nivel": "nm_nivel", "genero": "tp_genero",
    "tipo_desligamento": "tp_desligamento", "data_admissao": "dt_admissao",
    "data_desligamento": "dt_desligamento", "faixa_etaria": "ds_faixa_etaria"})
dim_colaborador = dim_colaborador[["id_colaborador_pk", "nm_nivel", "tp_genero", "tp_desligamento",
                                   "dt_admissao", "dt_desligamento", "ds_faixa_etaria"]]

tabelas = {"tb_gold_dim_calendarios": calendario,
           "tb_gold_dim_areas": pd.DataFrame([{"id_area_pk": k, "nm_area": v[0]} for k, v in AREAS.items()]),
           "tb_gold_dim_colaboradores": dim_colaborador,
           "tb_gold_fato_movimentacoes": fato(meses), "tb_gold_fato_orcamentos": fato(orcamento),
           "tb_gold_fato_pesquisas_clima": fato(clima), "tb_gold_fato_avaliacoes": fato(desempenho)}

if __name__ == "__main__":
    # verificações: o quadro precisa fechar antes de ir para o painel
    q = mov.groupby(["id_area", "data_mes"])[["ativo_inicio", "admissao", "desligamento", "ativo_fim"]].sum()
    assert (q["ativo_inicio"] + q["admissao"] - q["desligamento"] == q["ativo_fim"]).all(), "quadro não fecha"
    assert not mov.duplicated(["data_mes", "id_colaborador"]).any(), "pessoa repetida no mês"
    with pd.ExcelWriter(SAIDA, engine="openpyxl", datetime_format="yyyy-mm-dd") as arq:
        for nome, t in tabelas.items():
            t.to_excel(arq, sheet_name=nome, index=False)
            print(f"{nome:<30}{len(t):>6} linhas")
