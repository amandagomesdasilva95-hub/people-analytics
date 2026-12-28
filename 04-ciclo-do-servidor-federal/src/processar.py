"""Transforma o cadastro mensal em indicadores (silver e gold) e testa o resultado.

Uso: python src/processar.py <pasta_da_coleta>
"""
import sys
from pathlib import Path

import duckdb

RAIZ = Path(__file__).resolve().parents[1]
TABELAS = ["tb_gold_ciclos_mensais", "tb_gold_tempos_servico_mensais", "tb_gold_vinculos_mensais"]
TESTES = {
    "servidor repetido no mês": "select count(*) - count(distinct (id_servidor_fk, dt_mes)) from tb_silver_servidores_mensais",
    "mês faltando na série": """select datediff('month', min(dt_mes), max(dt_mes)) + 1 - count(distinct dt_mes) from tb_silver_servidores_mensais""",
    "headcount não fecha com entradas e saídas": """
        with t as (select dt_mes, sum(qt_headcount) h, sum(qt_admissao + qt_outra_entrada) e,
                          sum(qt_aposentadoria + qt_outro_desligamento + qt_outra_saida) s from tb_gold_ciclos_mensais group by 1)
        select count(*) from (select h - lag(h) over (order by dt_mes) - e + s as dif from t) where dif <> 0""",
    "desligamento sem mês de referência": "select count(*) from tb_silver_movimentacoes where dt_mes is null or tp_orgao is null",
    "tempo de serviço não fecha com o headcount": """
        select count(*) from (select dt_mes, tp_orgao, sum(qt_headcount) h, sum(qt_desligamento) d from tb_gold_tempos_servico_mensais group by all) t
        join tb_gold_ciclos_mensais g using (dt_mes, tp_orgao)
        where t.h <> g.qt_servidor_com_ingresso or t.d > g.qt_aposentadoria + g.qt_outro_desligamento""",
    "headcount difere entre gold e vínculos": """
        select count(*) from (select dt_mes, sum(qt_headcount) h from tb_gold_ciclos_mensais group by 1) g
        join (select dt_mes, sum(qt_pessoa) as qt_pessoa from tb_gold_vinculos_mensais where tp_vinculo = 'Servidor permanente' group by 1) v using (dt_mes)
        where v.qt_pessoa < g.h or v.qt_pessoa > g.h * 1.01""",
}

if __name__ == "__main__":
    pasta = Path(sys.argv[1])
    con = duckdb.connect()
    con.sql(f"create view vw_bronze_servidores as from read_parquet('{pasta}/tb_bronze_servidores_siape_*.parquet')")
    con.sql(f"create view vw_bronze_aposentados as from read_parquet('{pasta}/tb_bronze_aposentados_siape_*.parquet')")
    con.execute((RAIZ / "sql/silver.sql").read_text())
    con.execute((RAIZ / "sql/gold.sql").read_text())
    falhas = 0
    for nome, sql in TESTES.items():
        erros = con.execute(sql).fetchall()[0][0]
        falhas += bool(erros)
        print("OK   " if not erros else "FALHA", nome, erros)
    if falhas:
        sys.exit("Os dados não foram exportados.")
    for t in TABELAS:
        con.sql(f"from {t}").write_csv(str(RAIZ / f"dados/{t}.csv"))
