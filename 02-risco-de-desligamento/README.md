# Risco de desligamento: quem pode sair e onde agir primeiro

Análise completa de rotatividade, da base bruta à recomendação para a liderança, com um modelo que aponta os colaboradores com maior risco de sair nos próximos 12 meses. Segue a metodologia **CRISP-DM**.

> **Todos os dados são simulados.** A empresa é fictícia, e os pesos dos fatores foram definidos no gerador de dados. O projeto demonstra o método, não descreve o mercado.

## Contexto do problema

Uma empresa fictícia de varejo e serviços, com **4.000 colaboradores**, perdeu **11,1%** do quadro em 12 meses: 443 pessoas. O RH só age depois do pedido de demissão, quando já é tarde.

## Demanda do negócio

- Descobrir em quais condições as pessoas saem.
- Identificar os fatores que mais pesam no risco.
- Priorizar quem precisa de atenção antes da saída.
- Estimar se investir em retenção compensa.

## Principais resultados

**20% das pessoas concentram 51% das saídas.** Na faixa de maior risco, 28,5% saíram; na de menor, 1,5%.

![Taxa real de desligamento por faixa de risco](imagens/faixas_de_risco.png)

**Salário abaixo do mercado, horas extras e relação com a liderança são os fatores que mais pesam.** Os três podem ser alterados pela empresa.

![Fatores de risco](imagens/fatores_de_risco.png)

**Os sinais se acumulam.** Sem nenhum, 5,0% saem; com três ou quatro, 34,6%.

![Taxa por quantidade de sinais de alerta](imagens/sinais_de_alerta.png)

## Recomendações

| Decisão | Evidência |
|---|---|
| Limitar horas extras nas equipes com 20 h ou mais por mês | A saída sobe de 6,3% (até 5 h) para 31,1% (30 h ou mais) |
| Revisar primeiro os salários mais de 15% abaixo do mercado | 21,2% de saída, contra 5,4% de quem está 5% ou mais acima |
| Acompanhar os novos aos 30, 90 e 180 dias | 15,9% saem no primeiro ano, a maior taxa entre as faixas |
| Testar o programa de retenção em piloto antes de expandir | Só se paga se evitar mais de 19,3% das saídas da faixa priorizada |

O cálculo financeiro usa premissas declaradas no notebook: reposição a 3 salários por pessoa e programa a R$ 600 por pessoa.

## Desempenho do modelo

| Métrica (1.000 pessoas fora do treino) | Resultado |
|---|---|
| AUC (0,50 = acaso; 1,00 = acerto total) | 0,77, com intervalo de 95% entre 0,72 e 0,81 |
| Saídas encontradas nos 20% de maior risco | 57 de 111 |
| Modelo escolhido | Regressão logística: desempenho equivalente ao da floresta aleatória e mais fácil de explicar |

## Estrutura

| Arquivo | Conteúdo |
|---|---|
| [`01_analise_exploratoria.ipynb`](01_analise_exploratoria.ipynb) | Qualidade dos dados, união em SQL e análise dos fatores |
| [`02_modelo_de_risco.ipynb`](02_modelo_de_risco.ipynb) | Modelo, avaliação, equidade, valor financeiro e recomendações |
| [`src/gerar_dados.py`](src/gerar_dados.py) | Criação das bases simuladas |
| `dados/` | Três bases de origem (bronze) e a base tratada (silver) |

## Dicionário de dados

Tabela `tb_silver_colaboradores`: 1 linha por colaborador. O prefixo indica o tipo da informação: `id_` chave, `st_` situação (sim ou não), `nm_` nome, `tp_` tipo, `qt_` quantidade, `vl_` valor, `tx_` taxa e `no_` número. As bases `tb_bronze_` mantêm os nomes da origem.

| Coluna | Tipo | Descrição |
|---|---|---|
| `id_colaborador_pk` | inteiro | Identificador fictício (chave primária) |
| `st_desligado` | booleano | Saiu nos 12 meses seguintes? É o que o modelo prevê |
| `nm_area`, `nm_nivel` | texto | Área e nível do cargo |
| `tp_genero`, `qt_idade_ano` | texto, inteiro | Usados só na verificação de equidade, fora do modelo |
| `qt_tempo_casa_ano` | decimal | Tempo de empresa, em anos |
| `qt_sem_promocao_ano` | decimal | Anos desde a última promoção |
| `vl_salario_brl` | decimal | Salário mensal, em reais |
| `tx_salario_mercado` | decimal | Salário ÷ referência do cargo (1,00 = igual ao mercado) |
| `qt_distancia_km` | decimal | Distância entre casa e trabalho, em km |
| `qt_hora_extra` | decimal | Média mensal de horas extras |
| `qt_treinamento` | inteiro | Treinamentos no último ano |
| `no_nota_lideranca`, `no_nota_equilibrio`, `no_nota_reconhecimento` | inteiro | Pesquisa de clima, de 1 (muito baixa) a 5 (muito alta); vazia para quem não respondeu |
| `no_nota_desempenho` | inteiro | Avaliação do gestor, de 1 a 5 |

## Uso responsável

- Gênero e idade ficam fora do modelo, e o resultado é comparado entre os grupos.
- A verificação mostrou acerto menor entre mulheres (AUC de 0,70, contra 0,82 entre homens). Isso precisaria ser investigado antes de um uso real.
- O risco serve para apoiar pessoas, nunca para decidir desligamento, promoção ou salário.

## Tecnologias

Python (pandas, scikit-learn, Matplotlib), SQL (DuckDB) e Jupyter.

## Como executar

```bash
cd 02-risco-de-desligamento
pip install -r requirements.txt
python src/gerar_dados.py
jupyter notebook
```

Execute o notebook 01 antes do 02.
