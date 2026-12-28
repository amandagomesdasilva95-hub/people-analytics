"""Executa o projeto: bronze -> silver -> gold -> testes -> análises -> gráficos."""
import sys
from pathlib import Path

import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parents[1]
ROXO, TINTA, SUAVE, FUNDO = "#5b2fd0", "#1c1830", "#5e5a70", "#ffffff"
con = duckdb.connect()


def sql(nome):
    return con.execute((RAIZ / "sql" / nome).read_text(encoding="utf-8"))


def novo_grafico(titulo, subtitulo):
    fig, ax = plt.subplots(figsize=(9, 4.8), facecolor=FUNDO)
    fig.subplots_adjust(top=0.80, left=0.15, right=0.94, bottom=0.12)
    fig.text(0.03, 0.93, titulo, fontsize=14, weight="bold", color=TINTA)
    fig.text(0.03, 0.87, subtitulo, fontsize=10, color=SUAVE)
    ax.set_facecolor(FUNDO)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#c9c6d6")
    ax.tick_params(colors=SUAVE, length=0)
    return fig, ax


def main():
    # BRONZE: dado como chegou, sem tratamento
    con.read_csv(str(RAIZ / "dados" / "colaboradores.csv"), header=True).create("tb_bronze_colaboradores")
    sql("01_tb_silver_colaboradores.sql")
    sql("02_tb_gold_movimentacoes_mensais.sql")

    testes = sql("03_testes.sql").fetchall()
    for nome, erros in testes:
        print(f"{'OK   ' if erros == 0 else 'FALHA'} {nome}: {erros}")
    if any(erros for _, erros in testes):
        sys.exit("Testes de qualidade falharam; análises não geradas.")

    for nome in ("04_turnover_por_area.sql", "05_turnover_12_meses.sql", "06_saida_no_primeiro_ano.sql"):
        print(f"\n{nome}")
        con.sql((RAIZ / "sql" / nome).read_text(encoding="utf-8")).show(max_rows=50)

    area = sql("04_turnover_por_area.sql").fetchall()[::-1]
    fig, ax = novo_grafico("Turnover por área em 2025",
                           "Desligamentos do ano ÷ headcount médio, em %. Dados simulados.")
    barras = ax.barh([l[0] for l in area], [float(l[3]) for l in area], color=ROXO, height=0.55)
    barras[-1].set_color("#e0457b")  # maior turnover em destaque
    ax.bar_label(barras, labels=[f"{l[3]:.1f}%".replace(".", ",") for l in area], padding=5, color=TINTA)
    ax.set_xticks([])
    fig.savefig(RAIZ / "imagens" / "turnover_por_area.png", dpi=160)

    serie = sql("05_turnover_12_meses.sql").fetchall()
    fig, ax = novo_grafico("Turnover acumulado em 12 meses",
                           "Todas as áreas, em %. Dados simulados.")
    x, y = [l[0] for l in serie], [float(l[1]) for l in serie]
    ax.plot(x, y, color=ROXO, linewidth=2)
    for i in (0, -1):
        ax.plot(x[i], y[i], "o", color=ROXO, markersize=8)
        ax.annotate(f"{y[i]:.1f}%".replace(".", ","), (x[i], y[i]), xytext=(0, 11),
                    textcoords="offset points", ha="center", color=TINTA)
    ax.set_ylim(0, max(y) * 1.25)
    ax.grid(axis="y", color="#e4e1ef", linewidth=0.8)
    ax.set_axisbelow(True)
    fig.savefig(RAIZ / "imagens" / "turnover_12_meses.png", dpi=160)


if __name__ == "__main__":
    main()
