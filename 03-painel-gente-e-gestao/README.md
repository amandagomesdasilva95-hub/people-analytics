# Painel de Gente e Gestão

Painel em duas versões, web e **Power BI**, que responde ao que a liderança pergunta sobre pessoas: quantas são, quem sai, quanto custa e como está o engajamento.

### [Abrir o painel interativo](https://amandagomesdasilva95-hub.github.io/people-analytics/gestao/)

[![Página de custos do painel](imagens/painel-custos.png)](https://amandagomesdasilva95-hub.github.io/people-analytics/gestao/)

> **Todos os dados são simulados.** A empresa é fictícia, e os padrões foram definidos no gerador de dados.

### Versão em Power BI

| Capa | Custos de pessoal |
|---|---|
| ![Capa do painel em Power BI](imagens/prototipo-0-capa.png) | ![Página de custos em Power BI](imagens/prototipo-3-custos.png) |

Projeto completo em [`powerbi/`](powerbi/): modelo estrela com 11 relacionamentos, 20 medidas DAX, capa com navegação e quatro páginas. As imagens são prévias do layout geradas em Python com os mesmos dados. A conferência visual no Power BI Desktop está pendente.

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

Os números do painel foram conferidos com um cálculo independente em Python ([`src/conferencia.py`](src/conferencia.py)).

As 20 medidas DAX estão em [`powerbi/medidas.dax`](powerbi/medidas.dax).

## Estrutura

| Arquivo | Conteúdo |
|---|---|
| `dados/base_painel.xlsx` | Base em modelo estrela, uma aba por tabela |
| [`src/gerar_dados.py`](src/gerar_dados.py) | Geração da base simulada, com verificações |
| [`src/exportar_web.py`](src/exportar_web.py) | Resumo por mês e área usado pelo painel |
| [`powerbi/people-analytics.pbip`](powerbi/people-analytics.pbip) | Projeto do Power BI: modelo, medidas, capa e 4 páginas |
| [`src/prototipo.py`](src/prototipo.py) | Prévia das páginas do Power BI |
| [`docs/gestao/index.html`](../docs/gestao/index.html) | Painel web: regras de cálculo, filtros e gráficos |

## Como abrir no Power BI

1. Baixe o repositório (**Code → Download ZIP**) e extraia em uma pasta de caminho curto, como `C:\painel`.
2. Abra `03-painel-gente-e-gestao/powerbi/people-analytics.pbip` no Power BI Desktop.
3. Clique em **Atualizar agora**. Se pedir credencial, escolha **Anônimo**: a base é lida direto deste repositório.

## Como atualizar o painel web

```bash
cd 03-painel-gente-e-gestao
pip install -r requirements.txt
python src/gerar_dados.py
python src/exportar_web.py
```

O painel mostra os novos números depois que os arquivos são publicados.

## Tecnologias

Power BI (DAX e Power Query), Python (pandas), JavaScript, HTML e GitHub Pages.
