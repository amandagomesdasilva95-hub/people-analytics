"""Reúne as tabelas gold em um arquivo para o painel web (docs/ciclo/dados.json)."""
import json
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
TABELAS = {
    "ciclos": "tb_gold_ciclos_mensais", "vinculos": "tb_gold_vinculos_mensais", "tempo": "tb_gold_desligamentos_tempo",
    "pesquisa": "tb_gold_pesquisas_clima", "geracoes": "tb_gold_engajamento_geracoes",
    "concursos": "tb_gold_concursos", "mercado": "tb_gold_mercado_trabalho_mensal",
}

if __name__ == "__main__":
    saida = {k: json.loads(pd.read_csv(RAIZ / f"dados/{t}.csv").to_json(orient="records", force_ascii=False))
             for k, t in TABELAS.items()}
    destino = RAIZ.parent / "docs/ciclo/dados.json"
    destino.write_text(json.dumps(saida, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(destino.name, destino.stat().st_size, "bytes")
