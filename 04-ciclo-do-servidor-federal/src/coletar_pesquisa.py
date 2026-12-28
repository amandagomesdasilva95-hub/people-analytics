"""Lê a Pesquisa Vozes por tipo de órgão no painel público do Ministério da Gestão.

Só entram os temas que o painel oficial exibe. O resultado são contagens de respostas.
"""
from pathlib import Path

import pandas as pd
import requests

URL = "https://wabi-brazil-south-b-primary-api.analysis.windows.net/public/reports/querydata?synchronous=true"
CHAVE, MODELO = "5f6af873-eeab-4edf-a477-bf3512e32d9e", 8282926
DADOS = Path(__file__).resolve().parents[1] / "dados"
OCULTOS = [
    "Engajamento (Dedicação)", "Intenção de rotatividade - macro", "Segurança psicológica", "Segurança psicológica (reverso)",
    "Intenção de rotatividade - meso", "Envolvimento (OCDE)", "Engajamento no Trabalho", "Desempenho organizacional - ENAP",
    "Desempenho de equipes", "Carga de Trabalho", "Justiça organizacional (Distributiva)",
]
# início da pergunta: (tema do painel, texto curto, concordar é sinal ruim?)
PERGUNTAS = {
    "Entendo claramente como meu trabalho": ("Propósito e equipe", "Sei como contribuo para a missão", False),
    "Entendo claramente como o meu trabalho": ("Propósito e equipe", "Sei como contribuo para as metas da equipe", False),
    "As pessoas com quem trabalho colaboram": ("Propósito e equipe", "Os colegas colaboram", False),
    "Quando tenho um bom desempenho": ("Propósito e equipe", "Bom desempenho gera reconhecimento", False),
    "Eu me identifico com a missão": ("Engajamento", "Identifico-me com a missão da organização", False),
    "Eu recomendaria a organização": ("Engajamento", "Recomendaria a organização para trabalhar", False),
    "Eu recomendaria a unidade": ("Engajamento", "Recomendaria a unidade para trabalhar", False),
    "Sinto um forte apego": ("Engajamento", "Sinto apego à organização", False),
    "Estou satisfeito": ("Engajamento", "Estou satisfeito com meu trabalho", False),
    "É importante para mim": ("Engajamento", "É importante contribuir para o interesse público", False),
    "Eu tenho autonomia": ("Autonomia", "Tenho autonomia sobre como faço o trabalho", False),
    "Em meu trabalho, sinto-me encorajado": ("Autonomia", "Sou encorajado a encontrar novos métodos", False),
    "Regras e regulamentos": ("Autonomia", "Regras excessivas impedem meu trabalho", True),
    "Minha tomada de decisão": ("Autonomia", "Políticos influenciam minhas decisões", True),
    "Tenho as habilidades": ("Desenvolvimento", "Tenho as habilidades necessárias", False),
    "Recebo treinamento": ("Desenvolvimento", "Recebo treinamento suficiente", False),
    "O feedback que recebo": ("Desenvolvimento", "O feedback me ajuda a melhorar", False),
    "Incentiva membros": ("Desenvolvimento", "A liderança incentiva a capacitação", False),
    "Assegura que a equipe": ("Liderança", "Deixa claro o propósito da equipe", False),
    "Sugere novas formas": ("Liderança", "Sugere novas formas de trabalhar", False),
    "Fomenta um ambiente": ("Liderança", "Valoriza a comunicação transparente", False),
    "Ajuda diferentes equipes": ("Liderança", "Ajuda equipes a se comunicarem", False),
    "Promove interesses": ("Liderança", "Equilibra unidade e usuários", False),
    "Age como um mentor": ("Liderança", "Age como mentor", False),
    "Busca constantemente": ("Liderança", "Busca o próprio desenvolvimento", False),
    "Ajuda a equipe a desenvolver": ("Liderança", "Ajuda a resolver conflitos", False),
    "Comunica o que": ("Liderança", "Comunica o que espera da equipe", False),
}
NIVEIS = {"Discordo totalmente": "discorda", "Discordo": "discorda", "Nem concordo nem discordo": "neutro",
          "Concordo": "concorda", "Concordo totalmente": "concorda"}
TIPOS = {"Agências reguladoras": "Agências reguladoras", "Indireta sem IFES": "Autarquias e fundações",
         "Instituições de ensino": "Instituições de ensino", "Ministérios, PR e VPR": "Ministérios e Presidência"}


def consultar():
    col = lambda a, c: {"Column": {"Expression": {"SourceRef": {"Source": a}}, "Property": c}}
    dentro = lambda a, c, vs: {"In": {"Expressions": [col(a, c)], "Values": [[{"Literal": {"Value": f"'{v}'"}}] for v in vs]}}
    selecao = [{**col("g", "agrup_orgao2"), "Name": "tipo"}, {**col("r", "Item"), "Name": "item"}, {**col("r", "Resposta Ajustada"), "Name": "nivel"},
               {"Measure": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": "qtd_total_respostas"}, "Name": "qt"}]
    comando = {"SemanticQueryDataShapeCommand": {
        "Query": {"Version": 2, "Select": selecao, "From": [{"Name": a, "Entity": e, "Type": 0} for a, e in (
            ("r", "n_fato_pesquisa_respostas"), ("t", "tb_medidas"), ("g", "n_fato_pesquisa_geral"), ("p", "PARTICIPANTES"))],
            "Where": [{"Condition": dentro("p", "edicao", ["1"])}, {"Condition": {"Not": {"Expression": dentro("r", "Tema", OCULTOS)}}}]},
        "Binding": {"Primary": {"Groupings": [{"Projections": [0, 1, 2, 3]}]},
                    "DataReduction": {"DataVolume": 4, "Primary": {"Window": {"Count": 5000}}}, "Version": 1}}}
    r = requests.post(URL, headers={"X-PowerBI-ResourceKey": CHAVE}, timeout=60, json={
        "version": "1.0.0", "cancelQueries": [], "modelId": MODELO, "queries": [{"Query": {"Commands": [comando]}}]})
    r.raise_for_status()
    ds = r.json()["results"][0]["result"]["data"]["dsr"]["DS"][0]
    linhas, anterior, esquema = [], None, None
    for bruto in ds["PH"][0]["DM0"]:
        esquema = bruto.get("S", esquema)
        valores = iter(bruto["C"])  # R marca os valores repetidos da linha anterior
        linha = [anterior[i] if bruto.get("R", 0) >> i & 1 else next(valores) for i in range(len(esquema))]
        linhas.append([ds["ValueDicts"][s["DN"]][v] if "DN" in s and isinstance(v, int) else v for s, v in zip(esquema, linha)])
        anterior = linha
    return pd.DataFrame(linhas, columns=["tipo", "item", "nivel", "qt"])


if __name__ == "__main__":
    df = consultar()
    chave = df["item"].map(lambda x: next(k for k in PERGUNTAS if x.startswith(k)))
    df["nm_tema"], df["ds_pergunta"], df["st_invertida"] = zip(*chave.map(PERGUNTAS))
    df["tp_organizacao"] = df["tipo"].map(TIPOS)
    df["sentido"] = df["nivel"].map(NIVEIS)
    df["sentido"] = [{"discorda": "positivo", "concorda": "negativo"}.get(s, s) if inv else {"discorda": "negativo", "concorda": "positivo"}.get(s, s)
                     for s, inv in zip(df["sentido"], df["st_invertida"])]
    saida = df.pivot_table(index=["tp_organizacao", "nm_tema", "ds_pergunta", "st_invertida"], columns="sentido", values="qt", aggfunc="sum", fill_value=0)
    saida = saida[["negativo", "neutro", "positivo"]].add_prefix("qt_resposta_").reset_index()
    # teste: o total de cada pergunta precisa bater com o relatório oficial em PDF, com até 2 pontos de folga,
    # porque o PDF soma níveis já arredondados e o painel foi atualizado depois dele
    total = saida.groupby("ds_pergunta")[["qt_resposta_negativo", "qt_resposta_neutro", "qt_resposta_positivo"]].sum()
    pdf = pd.read_csv(DADOS / "tb_gold_pesquisas_clima.csv").set_index("ds_pergunta")["pc_positivo"]
    dif = (100 * total["qt_resposta_positivo"] / total.sum(axis=1) - pdf).dropna().abs()
    assert len(saida) == 27 * 4 and saida.notna().all().all() and total.sum(axis=1).nunique() == 1
    assert dif.max() <= 2, dif.sort_values().tail()
    print(len(dif), "perguntas conferidas com o relatório; maior diferença", round(dif.max(), 2), "ponto")
    saida.to_csv(DADOS / "tb_gold_pesquisas_organizacoes.csv", index=False)
