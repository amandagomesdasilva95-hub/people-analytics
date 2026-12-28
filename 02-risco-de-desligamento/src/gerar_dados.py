"""Gera as três bases FICTÍCIAS do projeto. Nenhum dado é real.

Fotografia de 4.000 colaboradores ativos em 31/12/2024. A coluna `desligado_12m`
diz quem saiu ao longo de 2025. Todas as outras colunas são anteriores à saída,
para o modelo nunca usar informação do futuro.

Os pesos em `chance` são a "verdade" da simulação: foram escolhidos, não medidos.
"""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
N = 4000
DADOS = Path(__file__).resolve().parents[1] / "dados"

area = rng.choice(["Vendas", "Operações", "Atendimento", "Administrativo", "Tecnologia"],
                  N, p=[0.32, 0.30, 0.18, 0.12, 0.08])
nivel = rng.choice(["Operacional", "Analista", "Especialista", "Liderança"], N, p=[0.52, 0.28, 0.11, 0.09])
idade = np.clip(rng.normal(35, 9, N), 18, 65).round().astype(int)
genero = rng.choice(["Feminino", "Masculino"], N, p=[0.47, 0.53])
anos_casa = np.minimum(np.round(rng.exponential(4.2, N), 1), idade - 17).clip(0.1)
anos_sem_promocao = np.round(anos_casa * rng.beta(2, 1.6, N), 1)
salario_base = pd.Series(nivel).map({"Operacional": 2300, "Analista": 4300,
                                     "Especialista": 7200, "Liderança": 10500}).to_numpy()
salario_vs_mercado = np.clip(rng.normal(0.98, 0.12, N), 0.65, 1.40).round(2)
salario = (salario_base * salario_vs_mercado).round(-1)
distancia = np.clip(rng.gamma(2.0, 6.0, N), 0.5, 60).round(1)
media_extras = pd.Series(area).map({"Vendas": 13, "Operações": 15, "Atendimento": 10,
                                    "Administrativo": 6, "Tecnologia": 9}).to_numpy()
horas_extras = np.clip(rng.gamma(2.0, media_extras / 2), 0, 60).round(1)
treinamentos = rng.poisson(2.2, N)


def nota(media, desvio=1.0):
    """Nota de 1 a 5."""
    return np.clip(np.round(rng.normal(media, desvio, N)), 1, 5).astype(int)


sat_lideranca = nota(3.5)
sat_equilibrio = nota(3.9 - 0.035 * horas_extras)
sat_reconhecimento = nota(3.3 + 2.0 * (salario_vs_mercado - 1))
desempenho = nota(3.4, 0.8)

chance = (-3.05
          + 1.15 * (anos_casa < 1)
          + 0.45 * ((anos_casa >= 1) & (anos_casa < 3))
          + 0.050 * (horas_extras - 12)
          - 4.0 * (salario_vs_mercado - 1)
          - 0.42 * (sat_lideranca - 3)
          - 0.22 * (sat_equilibrio - 3)
          - 0.20 * (sat_reconhecimento - 3)
          + 0.12 * np.minimum(anos_sem_promocao, 6)
          + 0.018 * (distancia - 12)
          + 0.35 * np.isin(area, ["Vendas", "Atendimento"]))
desligado = rng.random(N) < 1 / (1 + np.exp(-chance))

ids = np.arange(1, N + 1)
colaboradores = pd.DataFrame({
    "id_colaborador": ids, "area": area, "nivel": nivel, "idade": idade, "genero": genero,
    "anos_casa": anos_casa, "anos_sem_promocao": anos_sem_promocao, "salario_mensal": salario,
    "salario_vs_mercado": salario_vs_mercado, "distancia_km": distancia,
    "horas_extras_mes": horas_extras, "treinamentos_ano": treinamentos,
    "desligado_12m": np.where(desligado, "Sim", "Não")})
clima = pd.DataFrame({"id_colaborador": ids, "sat_lideranca": sat_lideranca,
                      "sat_equilibrio": sat_equilibrio, "sat_reconhecimento": sat_reconhecimento})
avaliacao = pd.DataFrame({"id_colaborador": ids, "nota_desempenho": desempenho})

# Problemas propositais, como em uma base de verdade
colaboradores = pd.concat([colaboradores, colaboradores.sample(25, random_state=1)])
sujas = rng.choice(len(colaboradores), 120, replace=False)
col = colaboradores.columns.get_loc("area")
for i in sujas:
    colaboradores.iloc[i, col] = f" {colaboradores.iloc[i, col].upper()}"
clima = clima.sample(frac=0.92, random_state=2)  # 8% não responderam à pesquisa

DADOS.mkdir(exist_ok=True)
colaboradores.sample(frac=1, random_state=3).to_csv(DADOS / "tb_bronze_colaboradores.csv", index=False)
clima.sort_values("id_colaborador").to_csv(DADOS / "tb_bronze_pesquisas_clima.csv", index=False)
avaliacao.to_csv(DADOS / "tb_bronze_avaliacoes_gestor.csv", index=False)
print(f"{N} colaboradores | {desligado.mean():.1%} desligados em 12 meses")
