"""Gera uma base FICTÍCIA de colaboradores. Nenhum dado é real.

A base sai com problemas de propósito (linhas duplicadas e nomes de área
fora do padrão) para que a camada silver tenha o que tratar.
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)  # mesma semente = mesmos dados a cada execução

INICIO, FIM = date(2021, 1, 1), date(2025, 12, 31)
SAIDA = Path(__file__).resolve().parents[1] / "dados" / "colaboradores.csv"

# área: (quadro inicial, risco mensal de saída no 1º ano, risco mensal depois)
AREAS = {
    "Vendas": (120, 0.050, 0.018),
    "Oficina": (90, 0.028, 0.012),
    "Administrativo": (60, 0.015, 0.009),
    "Atendimento": (50, 0.040, 0.016),
    "Tecnologia": (30, 0.018, 0.012),
}
MOTIVOS_VOLUNTARIOS = ["Nova proposta", "Remuneração", "Liderança", "Motivo pessoal"]
MOTIVOS_INVOLUNTARIOS = ["Desempenho", "Reestruturação"]


def dia_no_mes(ano, mes):
    return date(ano, mes, random.randint(1, 28))


def main():
    pessoas = []

    def admitir(area, data):
        pessoas.append({"id_colaborador": len(pessoas) + 1, "area": area,
                        "data_admissao": data, "data_desligamento": None,
                        "tipo_desligamento": "", "motivo_desligamento": ""})

    for area, (quadro, _, _) in AREAS.items():
        for _ in range(quadro):
            admitir(area, INICIO - timedelta(days=random.randint(1, 1800)))

    for ano in range(INICIO.year, FIM.year + 1):
        for mes in range(1, 13):
            primeiro = date(ano, mes, 1)
            vagas = []
            for p in pessoas:
                if p["data_desligamento"] or p["data_admissao"] >= primeiro:
                    continue
                _, risco_ano1, risco_depois = AREAS[p["area"]]
                casa = (primeiro - p["data_admissao"]).days
                if random.random() < (risco_ano1 if casa < 365 else risco_depois):
                    voluntario = random.random() < 0.65
                    p["data_desligamento"] = dia_no_mes(ano, mes)
                    p["tipo_desligamento"] = "Voluntário" if voluntario else "Involuntário"
                    p["motivo_desligamento"] = random.choice(
                        MOTIVOS_VOLUNTARIOS if voluntario else MOTIVOS_INVOLUNTARIOS)
                    vagas.append(p["area"])
            for area in vagas:  # reposição quase integral
                if random.random() < 0.97:
                    admitir(area, dia_no_mes(ano, mes))
            if random.random() < 0.5:  # crescimento do quadro
                admitir(random.choice(list(AREAS)), dia_no_mes(ano, mes))

    linhas = [dict(p) for p in pessoas]
    for linha in random.sample(linhas, 40):  # nomes fora do padrão
        linha["area"] = random.choice([linha["area"].upper(), f" {linha['area'].lower()} "])
    linhas += [dict(x) for x in random.sample(linhas, 15)]  # duplicatas
    random.shuffle(linhas)

    with SAIDA.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=linhas[0].keys())
        w.writeheader()
        w.writerows(linhas)
    print(f"{len(linhas)} linhas gravadas em {SAIDA.name}")


if __name__ == "__main__":
    main()
