"""Grava as tabelas gold que cada painel web usa (docs/<painel>/dados.json)."""
import json
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
PAINEIS = {
    "movimentacao": {"ciclos": "tb_gold_ciclos_mensais", "vinculos": "tb_gold_vinculos_mensais", "tempo": "tb_gold_tempos_servico_mensais"},
    "clima": {"pesquisa": "tb_gold_pesquisas_organizacoes"},
    "atracao": {"concursos": "tb_gold_concursos"},
}

if __name__ == "__main__":
    for painel, tabelas in PAINEIS.items():
        saida = {}
        for chave, tabela in tabelas.items():
            t = json.loads(pd.read_csv(RAIZ / f"dados/{tabela}.csv").to_json(orient="split", index=False, force_ascii=False))
            saida[chave] = {"colunas": t["columns"], "linhas": t["data"]}
        destino = RAIZ.parent / f"docs/{painel}/dados.json"
        destino.write_text(json.dumps(saida, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(painel, destino.stat().st_size, "bytes")
