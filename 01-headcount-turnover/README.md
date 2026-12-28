# Headcount e turnover em SQL

Da base bruta de colaboradores até a resposta para a liderança: **onde a empresa perde gente e em que momento?**

> **Todos os dados são simulados.** Não representam nenhuma empresa ou pessoa real. As diferenças entre áreas foram definidas no gerador de dados; o objetivo é demonstrar o método, não tirar conclusões sobre o mercado.

## Resultados

![Turnover por área em 2025](imagens/turnover_por_area.png)

| Pergunta | Resposta na base simulada |
|---|---|
| Qual área mais perde gente? | Vendas: 40,3% de turnover em 2025, 49 desligamentos |
| Em que momento a saída pesa? | No primeiro ano: 44,3% dos admitidos em Vendas e 48,8% em Atendimento saem antes de 12 meses |
| O turnover mudou? | O acumulado de 12 meses foi de 21,4% (dez/2022) para 27,0% (dez/2025) |

![Turnover acumulado em 12 meses](imagens/turnover_12_meses.png)

**Decisão que isso apoiaria:** investigar seleção e integração em Vendas e Atendimento antes de investir em ações gerais de retenção. Os dados mostram onde e quando as pessoas saem, mas não provam a causa.

## Como funciona

```
CSV → bronze (como chegou) → silver (limpo) → testes + gold (regra de negócio) → análises
```

| Arquivo | O que faz |
|---|---|
| `src/gerar_dados.py` | Cria a base fictícia, com duplicatas e nomes fora do padrão de propósito |
| `sql/01_tb_silver_colaboradores.sql` | Padroniza e remove duplicatas: 1 linha por colaborador |
| `sql/02_tb_gold_movimentacoes_mensais.sql` | Calcula headcount e movimentações: 1 linha por mês e área |
| `sql/03_testes.sql` | 6 testes de qualidade; se um falhar, as análises não são geradas |
| `sql/04` a `06` | Turnover por área, acumulado de 12 meses e saída no primeiro ano |

## Regras de cálculo

- **Headcount médio:** média entre o quadro inicial e o final de cada mês.
- **Turnover:** desligamentos do período ÷ headcount médio do período.
- **Saída no primeiro ano:** só considera admitidos de 2021 a 2024, porque quem entrou em 2025 ainda não completou 12 meses.

## Dicionário de dados

O prefixo indica o tipo da informação: `id_` chave, `nm_` nome, `tp_` tipo, `dt_` data, `ds_` descrição, `qt_` quantidade e `pc_` percentual. O sufixo `_pk` marca a chave primária.

**`tb_silver_colaboradores`**: 1 linha por colaborador

| Coluna | Tipo | Descrição |
|---|---|---|
| `id_colaborador_pk` | inteiro | Identificador fictício do colaborador |
| `nm_area` | texto | Área, com nome padronizado |
| `tp_desligamento` | texto | Voluntário ou Involuntário; vazio para quem está ativo |
| `dt_admissao` | data | Data de admissão |
| `dt_desligamento` | data | Data de saída; vazia para quem está ativo |
| `ds_motivo_desligamento` | texto | Motivo da saída |

**`tb_gold_movimentacoes_mensais`**: 1 linha por mês e área

| Coluna | Tipo | Descrição |
|---|---|---|
| `dt_mes` | data | Primeiro dia do mês |
| `nm_area` | texto | Área |
| `qt_headcount_inicial` | inteiro | Ativos no início do mês |
| `qt_admissao` | inteiro | Admissões no mês |
| `qt_desligamento` | inteiro | Desligamentos no mês |
| `qt_desligamento_voluntario` | inteiro | Desligamentos a pedido do colaborador |
| `qt_headcount_final` | inteiro | Ativos no fim do mês |

## Como executar

```bash
cd 01-headcount-turnover
pip install -r requirements.txt
python src/gerar_dados.py
python src/executar.py
```

O SQL roda em [DuckDB](https://duckdb.org), um banco de dados que funciona no próprio computador, sem servidor.

## Limitações

- Cada pessoa permanece na mesma área; não há transferências internas.
- Áreas pequenas oscilam muito: em Tecnologia, 5 desligamentos já representam 13,7%.
