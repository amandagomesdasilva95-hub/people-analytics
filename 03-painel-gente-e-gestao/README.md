# Painel de Gente e Gestão no Power BI

Quatro páginas que respondem ao que a liderança pergunta sobre pessoas: quantas são, quem sai, quanto custa e como está o engajamento.

> **Todos os dados são simulados.** A empresa é fictícia, e os padrões foram definidos no gerador de dados.

## O que o painel mostra

| Página | Conclusão em 2025 |
|---|---|
| Resumo executivo | Quadro estável (811 pessoas), com custo 2,3% acima do orçado e favorabilidade 9,1 pontos menor |
| Movimentação | Vendas perde mais gente: 37,3% de turnover, contra 26,2% na empresa |
| Custos de pessoal | A hora extra em Operações passou de 6,0% para 13,2% do salário do 1º para o 2º semestre |
| Engajamento | A favorabilidade em Operações caiu de 64,1% para 34,2% entre junho e dezembro |

**Recomendação:** tratar primeiro a sobrecarga em Operações, onde custo e engajamento pioraram no mesmo período. O painel mostra que os movimentos coincidem, não que um causa o outro. Antes de contratar ou mudar a escala, vale ouvir a área.

## Modelo de dados

Modelo estrela: quatro tabelas de fatos (o que aconteceu) ligadas a três dimensões (quando, onde e quem).

| Tabela | Granularidade (1 linha por) | Chaves |
|---|---|---|
| `tb_gold_dim_calendarios` | dia | `id_calendario_pk` |
| `tb_gold_dim_areas` | área | `id_area_pk` |
| `tb_gold_dim_colaboradores` | colaborador | `id_colaborador_pk` |
| `tb_gold_fato_movimentacoes` | mês e colaborador | `id_calendario_fk`, `id_colaborador_fk`, `id_area_fk` |
| `tb_gold_fato_orcamentos` | mês e área | `id_calendario_fk`, `id_area_fk` |
| `tb_gold_fato_pesquisas_clima` | pesquisa e colaborador | `id_calendario_fk`, `id_colaborador_fk`, `id_area_fk` |
| `tb_gold_fato_avaliacoes` | ano e colaborador | `id_calendario_fk`, `id_colaborador_fk`, `id_area_fk` |

O prefixo indica o tipo da informação: `id_` chave, `nm_` nome, `tp_` tipo, `dt_` data, `ds_` descrição, `qt_` quantidade, `vl_` valor e `no_` número. Os sufixos `_pk` e `_fk` marcam chave primária e estrangeira; `_brl`, valores em reais.

## Regras de cálculo

| Indicador | Regra |
|---|---|
| Headcount | Ativos no último mês do período |
| Turnover | Desligamentos ÷ média do headcount inicial e final de cada mês |
| Custo total | Salários + horas extras + encargos (45% do salário, premissa) |
| Desvio do orçamento | (Custo total − orçado) ÷ orçado |
| Favorabilidade | Respostas com nota 4 ou 5 ÷ total de respostas |

As 20 medidas DAX estão em [`powerbi/medidas.dax`](powerbi/medidas.dax). Os números do painel são conferidos com um cálculo independente em Python ([`src/conferencia.py`](src/conferencia.py)).

## Estrutura

| Arquivo | Conteúdo |
|---|---|
| `dados/base_painel.xlsx` | Base do painel, uma aba por tabela |
| `powerbi/people-analytics.pbip` | Projeto do Power BI: modelo, medidas, capa e 4 páginas |
| `powerbi/medidas.dax`, `powerbi/tema.json` | Medidas para consulta e tema de cores |
| `src/` | Geração da base, conferência e protótipo das páginas |

## Como abrir

1. Baixe o repositório (**Code → Download ZIP**) e extraia em uma pasta de caminho curto.
2. Abra `03-painel-gente-e-gestao/powerbi/people-analytics.pbip` no Power BI Desktop.
3. Clique em **Atualizar agora**. Se pedir credencial, escolha **Anônimo**: a base é lida direto deste repositório.

## Tecnologias

Power BI (DAX e Power Query) e Python.
