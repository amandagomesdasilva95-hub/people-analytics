# Transparência salarial

Mulheres e homens recebem o mesmo? Este projeto reúne as **seis edições do relatório oficial de transparência salarial**, com 19,7 milhões de empregados na mais recente, e mostra a diferença por estado, cargo e raça.

### [Abrir o painel interativo](https://amandagomesdasilva95-hub.github.io/people-analytics/salarios/)

[![Visão geral do painel](imagens/painel-salarios.png)](https://amandagomesdasilva95-hub.github.io/people-analytics/salarios/)

## O que os dados mostram

Edição do 2º semestre de 2026, com salários de junho de 2026:

- **A diferença é de 21,7%.** As mulheres recebem, em média, R$ 4.028 por mês, e os homens, R$ 5.148.
- **A distância não diminuiu.** As mulheres recebiam 79,3% da remuneração dos homens em dezembro de 2023 e 78,3% em junho de 2026.
- **O quadro mudou mais que o salário.** A participação das mulheres subiu de 40,0% para 41,8% no mesmo intervalo.
- **Raça amplia a diferença.** Mulheres negras recebem 45,6% da remuneração média dos homens não negros.
- **Subir de cargo não resolve.** Entre dirigentes e gerentes, as mulheres recebem 73,1% do que recebem os homens.
- **O Espírito Santo tem a maior diferença do país.** Lá, as mulheres recebem 71,0% do que recebem os homens.

**Recomendação:** começar pela presença de mulheres nos cargos mais bem pagos e comparar salários dentro da mesma função. Só 38,0% dos estabelecimentos têm política para promover mulheres à liderança.

## Fonte

[Relatório de Transparência Salarial, Ministério do Trabalho e Emprego](https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/acoes-e-programas/programas-projetos-acoes-obras-e-atividades/estatisticas-trabalho/relatorio-igualdade), criado pela Lei 14.611/2023. Os totais vêm dos painéis públicos de cada edição.

| Edição | Salários de |
|---|---|
| 1º sem/2024 | dez/2022 |
| 2º sem/2024 | dez/2023 |
| 1º sem/2025 | dez/2024 |
| 2º sem/2025 | jun/2025 |
| 1º sem/2026 | dez/2025 |
| 2º sem/2026 | jun/2026 |

## Regras de cálculo

| Indicador | Regra |
|---|---|
| Quanto a mulher recebe | Remuneração média das mulheres ÷ remuneração média dos homens |
| Diferença por mês | Remuneração média dos homens − remuneração média das mulheres |
| Salário mediano | Salário de contrato do meio da fila: metade recebe mais, metade recebe menos |
| Mulheres no quadro | Mulheres ÷ (mulheres + homens) |
| Políticas | Estabelecimentos que declararam ter a política ÷ total |

Edição e estado filtram todas as abas. Os gráficos de evolução mostram as seis edições e destacam a escolhida.

## Qualidade

Seis testes rodam antes da exportação. Eles confirmam, por exemplo, que os 27 estados somam o total do Brasil e que a razão publicada é igual à recalculada.

## Limites

- A comparação usa médias gerais. Ela não prova salário diferente para a mesma função, porque cargo, jornada e tempo de casa também pesam.
- Só entram empresas privadas com 100 ou mais empregados.
- A primeira edição não informa a exclusão de trabalhadores intermitentes e avulsos, que consta nas seguintes. Por isso, a comparação no tempo acima parte da segunda.
- O número de mulheres negras cresceu 47% entre a primeira e a última edição. Parte disso pode ser mudança na declaração de raça, o que afeta a evolução por raça.
- As políticas são declaradas pelas próprias empresas.

## Estrutura

| Arquivo | Conteúdo |
|---|---|
| [`src/coletar_relatorios.py`](src/coletar_relatorios.py) | Lê os totais das seis edições (bronze) |
| [`sql/gold.sql`](sql/gold.sql) | Indicadores por edição, estado e recorte |
| [`src/processar.py`](src/processar.py) | Executa o SQL, os testes e gera o arquivo do painel |
| `dados/` | Tabelas bronze e gold em CSV |

## Como executar

```bash
cd 05-transparencia-salarial
pip install -r requirements.txt
python src/coletar_relatorios.py
python src/processar.py
```

## Tecnologias

Python (pandas), SQL (DuckDB), JavaScript e GitHub Pages.
