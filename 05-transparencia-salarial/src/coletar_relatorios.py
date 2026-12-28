"""Lê os totais dos painéis públicos do Relatório de Transparência Salarial (Ministério do Trabalho).

Uso: python src/coletar_relatorios.py

Cada edição é um painel público, com o mesmo modelo de dados. O ministério só divulga
totais com pelo menos três mulheres e três homens, então não há dado individual.
"""
import json
from pathlib import Path

import pandas as pd
import requests

API = "https://wabi-brazil-south-d-primary-api.analysis.windows.net/public/reports"
DADOS = Path(__file__).resolve().parents[1] / "dados"
# edição: (data de referência dos salários, chave pública do painel oficial)
EDICOES = {
    "1º sem/2024": ("2022-12-31", "23acb27e-29e3-4241-86c6-672c94b18241"),
    "2º sem/2024": ("2023-12-31", "96357dde-b1b6-49ab-ab5b-152f55a9daaf"),
    "1º sem/2025": ("2024-12-31", "51aeb435-f6d8-4ca0-8913-b9d8628a0520"),
    "2º sem/2025": ("2025-06-30", "ced52a2f-5d57-4c75-82aa-e62dde4d2f0c"),
    "1º sem/2026": ("2025-12-31", "b00e5858-71f9-4802-8239-a318b362e4bf"),
    "2º sem/2026": ("2026-06-30", "dd6b66bd-a484-4b6f-a1bb-4579fa7b56e3"),
}
UF = ("Dim_Geográfico", "Unidade da Federação")
GRUPO = ("Dim_Categoria_Raça_Cor_Sexo", "Raça Cor x Sexo")
CARGO = ("Dim_Grande_Grupo_CBO", "Grande Grupo Ocupacional")


def modelo(chave):
    """Número do modelo e nome das tabelas que mudam de uma edição para outra."""
    r = requests.get(f"{API}/{chave}/modelsAndExploration?preferReadOnlySession=true",
                     headers={"X-PowerBI-ResourceKey": chave}, timeout=60)
    r.raise_for_status()
    texto = json.dumps(r.json(), ensure_ascii=False).replace('\\', "")
    entidades = {t.split('"')[0] for t in texto.split('"Entity":"')[1:]} | {t.split('"')[0] for t in texto.split('"Entity": "')[1:]}
    return r.json()["models"][0]["id"], entidades


def consultar(chave, id_modelo, colunas, medidas=(), soma=None, filtros=()):
    """Consulta agrupada. filtros: (tabela, coluna, valor)."""
    tabelas = list(dict.fromkeys([t for t, _ in colunas] + (["Métricas"] if medidas else []) + ([soma[0]] if soma else []) + [f[0] for f in filtros]))
    apelido = {t: f"t{i}" for i, t in enumerate(tabelas)}
    col = lambda t, c: {"Column": {"Expression": {"SourceRef": {"Source": apelido[t]}}, "Property": c}}
    sel = [{**col(t, c), "Name": c} for t, c in colunas]
    sel += [{"Measure": {"Expression": {"SourceRef": {"Source": apelido["Métricas"]}}, "Property": m}, "Name": m} for m in medidas]
    if soma:
        sel.append({"Aggregation": {"Expression": col(*soma), "Function": 0}, "Name": "valor"})
    onde = [{"Condition": {"In": {"Expressions": [col(t, c)], "Values": [[{"Literal": {"Value": f"'{v}'"}}]]}}} for t, c, v in filtros]
    comando = {"SemanticQueryDataShapeCommand": {
        "Query": {"Version": 2, "From": [{"Name": a, "Entity": t, "Type": 0} for t, a in apelido.items()], "Select": sel, "Where": onde},
        "Binding": {"Primary": {"Groupings": [{"Projections": list(range(len(sel)))}]},
                    "DataReduction": {"DataVolume": 4, "Primary": {"Window": {"Count": 5000}}}, "Version": 1}}}
    r = requests.post(f"{API}/querydata?synchronous=true", headers={"X-PowerBI-ResourceKey": chave}, timeout=90, json={
        "version": "1.0.0", "cancelQueries": [], "modelId": id_modelo, "queries": [{"Query": {"Commands": [comando]}}]})
    r.raise_for_status()
    dados = r.json()["results"][0]["result"]["data"]
    if "dsr" not in dados or "DS" not in dados["dsr"]:
        raise RuntimeError(json.dumps(dados, ensure_ascii=False)[:600])
    return abrir(dados["dsr"]["DS"][0], [s["Name"] for s in sel])


def abrir(ds, nomes):
    """Descompacta a resposta: R marca valores repetidos da linha anterior e Ø marca valores vazios."""
    if ds.get("RT"):
        raise RuntimeError("resposta incompleta: há mais linhas que o limite da consulta")
    dic, linhas, anterior, esquema = ds.get("ValueDicts", {}), [], None, None
    for bruto in ds["PH"][0]["DM0"]:
        esquema = bruto.get("S", esquema)
        valores, itens = iter(bruto.get("C", [])), []
        for i, s in enumerate(esquema):
            if bruto.get("R", 0) >> i & 1:
                itens.append(anterior[i])
            elif bruto.get("Ø", 0) >> i & 1:
                itens.append(None)
            else:
                v = next(valores) if "C" in bruto else bruto.get(s["N"])
                itens.append(dic[s["DN"]][v] if "DN" in s and isinstance(v, int) else v)
        linhas.append(itens)
        anterior = itens
    return pd.DataFrame(linhas, columns=nomes)


NOMES = {
    "Unidade da Federação": "nm_uf", "Raça Cor x Sexo": "tp_grupo", "Grande Grupo Ocupacional": "tp_cargo",
    "Quantidade de Vínculos": "qt_vinculo", "Quantidade de Estabelecimentos": "qt_estabelecimento",
    "Remuneração Média": "vl_remuneracao_med_brl", "Salário Contratual Mediano": "vl_salario_medn_brl",
    "Razão M/H Remuneração Média": "pc_razao_remuneracao", "Razão M/H Salário Mediano": "pc_razao_salario",
    "Respostas Questionário": "ds_politica", "valor": "pc_estabelecimento",
}


def principal():
    grupos, cargos, politicas = [], [], []
    for edicao, (data, chave) in EDICOES.items():
        id_modelo, entidades = modelo(chave)
        # nas edições com setor econômico, a divisão vazia é o total de todos os setores
        rais = [e for e in entidades if "RAIS" in e]
        total = [(rais[0], "DIVISAO", "")] if "Dim_Divisão" in entidades else []
        perguntas = next(e for e in entidades if "Questionários" in e)
        respostas = next(e for e in ("Dim_Questionário", "Respostas Questionário") if e in entidades)
        base = ["Quantidade de Vínculos", "Remuneração Média", "Salário Contratual Mediano"]
        razao = ["Razão M/H Remuneração Média", "Razão M/H Salário Mediano"]
        g = consultar(chave, id_modelo, [UF, GRUPO], base + ["Quantidade de Estabelecimentos"], filtros=total + [(*CARGO, "Total")])
        c = consultar(chave, id_modelo, [UF, CARGO], base + razao, filtros=total + [(*GRUPO, "Total")])
        p = consultar(chave, id_modelo, [UF, (respostas, "Respostas Questionário")], soma=(perguntas, "q"))
        for lista, df in ((grupos, g), (cargos, c), (politicas, p)):
            df.insert(0, "nm_edicao", edicao)
            df.insert(1, "dt_referencia", data)
            lista.append(df)
        print(edicao, len(g), len(c), len(p))
    for nome, lista in (("tb_bronze_grupos", grupos), ("tb_bronze_cargos", cargos), ("tb_bronze_politicas", politicas)):
        df = pd.concat(lista).rename(columns=NOMES)
        for coluna in [x for x in df if x[:3] in ("qt_", "vl_", "pc_")]:
            df[coluna] = pd.to_numeric(df[coluna])
        df.to_csv(DADOS / f"{nome}.csv", index=False)


if __name__ == "__main__":
    principal()
