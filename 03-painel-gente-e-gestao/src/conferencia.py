"""Recalcula em Python os números que o painel deve mostrar (gabarito das medidas DAX)."""
from pathlib import Path

import pandas as pd

ARQ = Path(__file__).resolve().parents[1] / "dados" / "base_painel.xlsx"
t = pd.read_excel(ARQ, sheet_name=None)
for nome, tabela in t.items():  # 20251231 -> data, para os cálculos por mês
    if "_fato_" in nome:
        tabela["data_mes"] = pd.to_datetime(tabela["id_calendario_fk"].astype(str))
AREA = t["tb_gold_dim_areas"].set_index("id_area_pk")["nm_area"]


def indicadores(ano, id_area=None):
    f = {k: v[(v["data_mes"].dt.year == ano) & (True if id_area is None else v["id_area_fk"] == id_area)]
         for k, v in t.items() if "_fato_" in k}
    m = f["tb_gold_fato_movimentacoes"]
    medio = m.groupby("data_mes")[["qt_ativo_inicial", "qt_ativo_final"]].sum().sum(axis=1).div(2).mean()
    custo = m[["vl_salario_brl", "vl_hora_extra_brl", "vl_encargo_brl"]].sum().sum()
    orcado = f["tb_gold_fato_orcamentos"]["vl_orcado_brl"].sum()
    return {"Headcount": m.loc[m["data_mes"] == m["data_mes"].max(), "qt_ativo_final"].sum(),
            "Admissões": m["qt_admissao"].sum(), "Desligamentos": m["qt_desligamento"].sum(),
            "Turnover %": 100 * m["qt_desligamento"].sum() / medio,
            "Turnover voluntário %": 100 * m["qt_desligamento_voluntario"].sum() / medio,
            "Custo total (R$ mi)": custo / 1e6, "Custo orçado (R$ mi)": orcado / 1e6,
            "Desvio %": 100 * (custo / orcado - 1),
            "Hora extra % do salário": 100 * m["vl_hora_extra_brl"].sum() / m["vl_salario_brl"].sum(),
            "Engajamento médio": f["tb_gold_fato_pesquisas_clima"]["no_nota_engajamento"].mean(),
            "Favorabilidade %": 100 * (f["tb_gold_fato_pesquisas_clima"]["no_nota_engajamento"] >= 4).mean(),
            "Desempenho médio": f["tb_gold_fato_avaliacoes"]["no_nota_desempenho"].mean()}


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    print(pd.DataFrame({a: indicadores(a) for a in (2024, 2025)}).round(2), "\n")
    print(pd.DataFrame({AREA[i]: indicadores(2025, i) for i in AREA.index}).round(2))
