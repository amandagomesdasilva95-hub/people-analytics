"""Prepara as fontes agregadas: Pesquisa Vozes, CPNU, Novo CAGED e estoque de empregos.

A pesquisa e o concurso foram transcritos dos relatórios oficiais, que só existem em PDF.
"""
from pathlib import Path

import pandas as pd
import requests

DADOS = Path(__file__).resolve().parents[1] / "dados"

# Percentuais publicados, de "discordo totalmente" a "concordo totalmente".
# None = rótulo ausente na figura, calculado pela diferença até 100%.
# Invertido = concordar é um sinal ruim (por exemplo, sobrecarga).
V, F = True, False
VOZES = [
    ("Engajamento", 9, F, "Estou entusiasmado com meu trabalho", 10, 10, 24, 29, 28),
    ("Engajamento", 9, F, "Sinto-me cheio de energia no trabalho", 10, 12, 26, 28, 24),
    ("Engajamento", 9, F, "Sinto-me com força e vigor", 10, 10, 24, 29, 27),
    ("Engajamento", 9, F, "Pela manhã, tenho vontade de ir trabalhar", 11, 10, 22, 28, 30),
    ("Engajamento", 9, F, "Sinto-me feliz quando trabalho intensamente", 9, 9, 22, 29, 31),
    ("Engajamento", 9, F, "Tenho orgulho do trabalho que realizo", 5, 4, 15, 28, 48),
    ("Engajamento", 9, F, "Sinto-me envolvido com o trabalho", 5, 5, 14, 28, 48),
    ("Engajamento", 9, F, "Deixo-me levar pelo meu trabalho", 10, 11, 29, 28, 23),
    ("Autonomia", 6, F, "Tenho autonomia sobre como faço o trabalho", 6, 7, 21, 33, 33),
    ("Autonomia", 6, F, "Sou encorajado a encontrar novos métodos", 9, 10, 21, 26, 34),
    ("Autonomia", 6, V, "Regras excessivas impedem meu trabalho", 22, 20, 26, 17, 15),
    ("Autonomia", 6, F, "Tenho as habilidades necessárias", None, 0, 11, 27, 58),
    ("Autonomia", 6, F, "Recebo treinamento suficiente", 16, 16, 27, 23, 19),
    ("Autonomia", 6, F, "Os colegas colaboram", 5, 8, 20, 28, 39),
    ("Autonomia", 6, F, "Estou satisfeito com meu trabalho", 7, 7, 17, 28, 41),
    ("Compromisso", 7, F, "Sinto apego à organização", 10, 9, 21, 24, 36),
    ("Compromisso", 7, F, "Identifico-me com a missão da organização", 4, 4, 14, 24, 53),
    ("Compromisso", 7, F, "É importante contribuir para o interesse público", None, 0, 6, 12, 80),
    ("Compromisso", 7, F, "Recomendaria a unidade para trabalhar", 8, 6, 16, 24, 45),
    ("Compromisso", 7, F, "Recomendaria a organização para trabalhar", 8, 7, 18, 25, 42),
    ("Compromisso", 7, F, "Meu trabalho me inspira", 8, 7, 19, 26, 41),
    ("Intenção de ficar", 8, V, "Quero deixar o setor público", 71, 7, 12, 6, None),
    ("Intenção de ficar", 8, V, "Penso em ir para outra organização pública", 45, 8, 16, 10, 21),
    ("Intenção de ficar", 8, V, "Planejo mudar de equipe", 53, 11, 17, 8, 11),
    ("Reconhecimento e feedback", 4, F, "Bom desempenho gera reconhecimento", 13, 12, 23, 24, 28),
    ("Reconhecimento e feedback", 4, F, "Recebo feedback da chefia", 11, 17, 31, 30, 11),
    ("Reconhecimento e feedback", 4, F, "O feedback me ajuda a melhorar", None, 0, 29, 44, 21),
    ("Liderança", 11, F, "Deixa claro o propósito da equipe", 8, 7, 19, 27, 40),
    ("Liderança", 11, F, "Sugere novas formas de trabalhar", 10, 9, 22, 26, 34),
    ("Liderança", 11, F, "Valoriza a comunicação transparente", 10, 7, 18, 24, 41),
    ("Liderança", 11, F, "Ajuda equipes a se comunicarem", 10, 9, 23, 24, 34),
    ("Liderança", 11, F, "Equilibra unidade e usuários", 8, 7, 21, 26, 37),
    ("Liderança", 11, F, "Age como mentor", 12, 9, 22, 23, 35),
    ("Liderança", 11, F, "Busca o próprio desenvolvimento", 11, 9, 24, 24, 31),
    ("Liderança", 11, F, "Incentiva a equipe a se capacitar", 10, 9, 21, 23, 38),
    ("Liderança", 11, F, "Ajuda a resolver conflitos", 11, 8, 22, 23, 35),
    ("Liderança", 11, F, "Comunica o que espera da equipe", 10, 8, 20, 25, 38),
    ("Segurança psicológica", 12, V, "Erros são usados contra a pessoa", 50, 16, 18, 7, 8),
    ("Segurança psicológica", 12, F, "É fácil discutir problemas difíceis", 12, 11, 28, 25, 24),
    ("Segurança psicológica", 12, V, "Pessoas são rejeitadas por serem diferentes", 62, 11, 14, 6, 7),
    ("Segurança psicológica", 12, F, "Assumir riscos é seguro", 18, 14, 37, 18, 13),
    ("Segurança psicológica", 12, V, "É difícil pedir ajuda", 45, 16, 20, 11, 9),
    ("Segurança psicológica", 12, F, "A equipe valoriza as contribuições", 6, 7, 23, 27, 37),
    ("Carga de trabalho", 13, V, "A sobrecarga leva ao esgotamento", 24, 15, 25, 16, 20),
    ("Carga de trabalho", 13, V, "Há pressão excessiva por metas", 35, 20, 24, 11, 9),
    ("Carga de trabalho", 13, V, "Quem rende mais fica mais sobrecarregado", 20, 10, 25, 18, 28),
    ("Remuneração justa", 14, F, "Salário justo pela minha responsabilidade", 28, 18, 22, 17, 15),
    ("Remuneração justa", 14, F, "Salário justo pela qualidade do trabalho", 30, 19, 21, 16, 14),
    ("Remuneração justa", 14, F, "Salário justo perto dos colegas de equipe", 23, 14, 25, 18, 20),
    ("Remuneração justa", 14, F, "Salário justo perto do restante do órgão", 26, 15, 25, 16, 17),
    ("Remuneração justa", 14, F, "Salário justo perto de cargos semelhantes", 39, 16, 21, 12, 12),
]
CPNU = [
    ("CPNU 1", 2114145, 6640, 21, 0.54, None, None, 0.57, 0.37),
    ("CPNU 2", 761545, 3652, 32, 0.42, 42499, 3649, 0.60, 0.484),
]
# Engajamento médio por geração, de 1 a 5 (Anexo 2 do relatório).
GERACOES = [("Boomer", 3.98), ("X", 3.71), ("Millennial", 3.49), ("Z", 3.50)]


def pesquisa():
    linhas = []
    for tema, figura, invertido, pergunta, *niveis in VOZES:
        falta = 100 - sum(n for n in niveis if n is not None)
        n = [falta if v is None else v for v in niveis]
        assert 98 <= sum(n) <= 102, pergunta
        discorda, concorda = n[0] + n[1], n[3] + n[4]
        positivo, negativo = (discorda, concorda) if invertido else (concorda, discorda)
        linhas.append((tema, pergunta, figura, invertido, concorda, positivo, n[2], negativo))
    return pd.DataFrame(linhas, columns=[
        "nm_tema", "ds_pergunta", "no_figura_relatorio", "st_invertida", "pc_concordancia",
        "pc_positivo", "pc_neutro", "pc_negativo"])


def mercado():
    """Emprego formal no país: fluxo do Novo CAGED (Ipeadata) e estoque (Banco Central)."""
    def ipea(serie):
        r = requests.get(f"http://www.ipeadata.gov.br/api/odata4/ValoresSerie(SERCODIGO='{serie}')", timeout=60)
        r.raise_for_status()
        return pd.Series({v["VALDATA"][:10]: v["VALVALOR"] for v in r.json()["value"]})

    r = requests.get("https://api.bcb.gov.br/dados/serie/bcdata.sgs.28763/dados",
                     params={"formato": "json", "dataInicial": "01/01/2020", "dataFinal": "31/12/2030"}, timeout=60)
    r.raise_for_status()
    estoque = pd.Series({"-".join(reversed(v["data"].split("/"))): float(v["valor"]) for v in r.json()})
    df = pd.DataFrame({"qt_admissao": ipea("CAGED12_ADMISN12"), "qt_desligamento": ipea("CAGED12_DESLIGN12"),
                       "qt_estoque": estoque}).dropna().astype("int64")
    df.index.name = "dt_mes"
    return df.reset_index()


if __name__ == "__main__":
    pesquisa().to_csv(DADOS / "tb_gold_pesquisas_clima.csv", index=False)
    pd.DataFrame(GERACOES, columns=["nm_geracao", "no_engajamento_med"]).to_csv(
        DADOS / "tb_gold_engajamento_geracoes.csv", index=False)
    pd.DataFrame(CPNU, columns=[
        "nm_concurso", "qt_inscrito", "qt_vaga", "qt_orgao", "pc_abstencao", "qt_classificado_segunda_prova",
        "qt_aprovado", "pc_mulher_inscrita", "pc_mulher_aprovada"]).astype(
        {"qt_classificado_segunda_prova": "Int64", "qt_aprovado": "Int64"}).to_csv(DADOS / "tb_gold_concursos.csv", index=False)
    mercado().to_csv(DADOS / "tb_gold_mercado_trabalho_mensal.csv", index=False)
