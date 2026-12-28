"""Transforma os totais coletados em tabelas gold e testa o resultado.

Uso: python src/processar.py
"""
import json
import sys
from pathlib import Path

import duckdb

RAIZ = Path(__file__).resolve().parents[1]
GOLD = {"grupos": "tb_gold_remuneracoes_grupos", "cargos": "tb_gold_remuneracoes_cargos", "politicas": "tb_gold_politicas_remuneratorias"}
TESTES = {
    "edição sem os 27 estados e o Brasil": """
        select count(*) from (select nm_edicao, count(distinct nm_uf) n from tb_gold_remuneracoes_grupos group by 1) where n <> 28""",
    "linha repetida": "select count(*) - count(distinct (nm_edicao, nm_uf, tp_cargo)) from tb_gold_remuneracoes_cargos",
    # até 0,5%: alguns registros não informam o sexo
    "mulheres + homens difere do total": """
        select count(*) from (select sum(qt_vinculo) filter (where tp_grupo in ('Mulheres', 'Homens')) s, max(qt_vinculo) filter (where tp_grupo = 'Total') t
        from tb_gold_remuneracoes_grupos group by nm_edicao, nm_uf) where abs(s / t - 1) > 0.005""",
    "estados não somam o Brasil": """
        select count(*) from (select sum(qt_vinculo) filter (where nm_uf <> 'Brasil') s, max(qt_vinculo) filter (where nm_uf = 'Brasil') b
        from tb_gold_remuneracoes_grupos where tp_grupo = 'Total' group by nm_edicao) where abs(s / b - 1) > 0.001""",
    "razão publicada difere da recalculada": """
        select count(*) from (select nm_edicao, nm_uf, max(vl_remuneracao_med_brl) filter (where tp_grupo = 'Mulheres')
            / max(vl_remuneracao_med_brl) filter (where tp_grupo = 'Homens') r from tb_gold_remuneracoes_grupos group by all) g
        join tb_gold_remuneracoes_cargos c using (nm_edicao, nm_uf) where tp_cargo = 'Total' and abs(r - pc_razao_remuneracao) > 0.0002""",
    "valor vazio": """
        select (select count(*) from tb_gold_remuneracoes_grupos where vl_remuneracao_med_brl is null or vl_salario_medn_brl is null)
             + (select count(*) from tb_gold_remuneracoes_cargos where pc_razao_remuneracao is null)""",
}

if __name__ == "__main__":
    con = duckdb.connect()
    for t in ("tb_bronze_grupos", "tb_bronze_cargos", "tb_bronze_politicas"):
        con.execute(f"create view {t} as from read_csv('{RAIZ}/dados/{t}.csv')")
    con.execute((RAIZ / "sql/gold.sql").read_text())
    falhas = 0
    for nome, sql in TESTES.items():
        erros = con.execute(sql).fetchall()[0][0]
        falhas += bool(erros)
        print("OK   " if not erros else "FALHA", nome, erros)
    if falhas:
        sys.exit("Os dados não foram exportados.")
    painel = {}
    for chave, tabela in GOLD.items():
        con.sql(f"from {tabela}").write_csv(str(RAIZ / f"dados/{tabela}.csv"))
        r = con.execute(f"select * exclude (dt_referencia) from {tabela}")
        painel[chave] = {"colunas": [d[0] for d in r.description], "linhas": r.fetchall()}
    painel["edicoes"] = [list(x) for x in con.execute(
        "select distinct nm_edicao, cast(dt_referencia as varchar) from tb_gold_remuneracoes_grupos order by 2").fetchall()]
    destino = RAIZ.parent / "docs/salarios/dados.json"
    destino.parent.mkdir(exist_ok=True)
    destino.write_text(json.dumps(painel, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(destino.stat().st_size, "bytes")
