"""Resume a base por mês e área e grava docs/gestao/dados.json, lido pelo painel web."""
import json
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
t = pd.read_excel(RAIZ / "03-painel-gente-e-gestao" / "dados" / "base_painel.xlsx", sheet_name=None)
CHAVE = ["id_calendario_fk", "id_area_fk"]

mov = t["tb_gold_fato_movimentacoes"].drop(columns="id_colaborador_fk").groupby(CHAVE).sum()
clima = t["tb_gold_fato_pesquisas_clima"].assign(qt_favoravel=lambda d: d["no_nota_engajamento"] >= 4)
clima = clima.groupby(CHAVE).agg(qt_resposta=("no_nota_engajamento", "size"), qt_favoravel=("qt_favoravel", "sum"),
                                 no_nota_engajamento_sum=("no_nota_engajamento", "sum"))
aval = t["tb_gold_fato_avaliacoes"].groupby(CHAVE)["no_nota_desempenho"].agg(
    qt_avaliacao="size", no_nota_desempenho_sum="sum")
base = mov.join(t["tb_gold_fato_orcamentos"].set_index(CHAVE)).join([clima, aval]).fillna(0).round(2).reset_index()

assert len(base) == base["id_calendario_fk"].nunique() * len(t["tb_gold_dim_areas"]), "falta mês ou área"
saida = {"areas": dict(t["tb_gold_dim_areas"].astype({"id_area_pk": str}).values.tolist()),
         "linhas": base.to_dict("records")}
(RAIZ / "docs" / "gestao" / "dados.json").write_text(json.dumps(saida, ensure_ascii=False), encoding="utf-8")
print(len(base), "linhas exportadas")
