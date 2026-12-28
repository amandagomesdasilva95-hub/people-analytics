# Ciclo do servidor federal

Do headcount ao turnover e ao clima, com **dados reais e abertos do governo federal**: 410 mil servidores permanentes, 24 meses e uma pesquisa com 49.774 respostas.

| Painel | Abas | Período | Filtros |
|---|---|---|---|
| [Movimentação de pessoas](https://amandagomesdasilva95-hub.github.io/people-analytics/movimentacao/) | Headcount, workforce, admissões, desligamentos e turnover | dez/2024 a nov/2026 | Período e órgão |
| [Clima e desenvolvimento](https://amandagomesdasilva95-hub.github.io/people-analytics/clima/) | Engajamento, liderança, T&D e análise de sentimento | nov/2024 a jan/2025 | Tipo de órgão |
| [Atração e seleção](https://amandagomesdasilva95-hub.github.io/people-analytics/atracao/) | Funil do concurso nacional | 2024 e 2025 | Sem filtro |

As fontes têm períodos diferentes, por isso são três painéis. Dentro de cada um, todas as abas usam o mesmo período e os mesmos filtros.

[![Página de turnover do painel](imagens/painel-turnover.png)](https://amandagomesdasilva95-hub.github.io/people-analytics/movimentacao/)

## O que os dados mostram

Movimentação, de dezembro de 2025 a novembro de 2026:

- **A saída é por aposentadoria.** O turnover foi de 2,8%, e 65% dos desligamentos foram aposentadorias.
- **O total esconde a falta de reposição.** O governo admitiu 144 pessoas para cada 100 desligamentos, mas a Fazenda admitiu 3 e o INSS, 53.
- **O risco continua.** Na Fazenda, 27,3% dos servidores têm 30 anos ou mais de serviço, contra 17,9% no total.

Clima, de novembro de 2024 a janeiro de 2025:

- **Falta desenvolvimento.** 87% dizem ter as habilidades necessárias, mas só 42% recebem treinamento suficiente. Nas agências reguladoras, são 57%; nas instituições de ensino, 40%.
- **O salário é o ponto mais crítico do clima.** Remuneração justa é o único tema com mais sentimento negativo (46%) do que positivo (31%).

**Recomendação:** priorizar Fazenda e INSS no planejamento de concursos e registrar o conhecimento de quem está perto de se aposentar.

## Fontes

| Etapa | Fonte oficial |
|---|---|
| Headcount, workforce, admissões, desligamentos e turnover | [Portal da Transparência, cadastro mensal de servidores](https://portaldatransparencia.gov.br/download-de-dados/servidores) |
| T&D, clima, engajamento e sentimento | [Pesquisa Vozes do Serviço Público, MGI e Enap](https://www.gov.br/gestao/pt-br/assuntos/pesquisa-vozes): relatório e painel estatístico |
| Atração e seleção | [Balanço do Concurso Público Nacional Unificado, MGI](https://www.gov.br/gestao/pt-br/concursonacional/cpnu-2/informacoes-gerais) |

## Regras de cálculo

| Indicador | Regra |
|---|---|
| Headcount | Servidores ativos permanentes, com cargo efetivo. Quem acumula cargos conta uma vez |
| Admissão | Primeira vez no cadastro, com ingresso no serviço público há até 3 meses |
| Aposentadoria | Saiu do quadro permanente, não voltou e consta no cadastro de aposentados |
| Outro desligamento | Saiu e não aparece mais em nenhum cadastro: exoneração, falecimento e outros |
| Turnover | Desligamentos ÷ headcount médio do período |
| Reposição | Admissões para cada 100 desligamentos |
| Sentimento | Notas 4 e 5 são positivas, 3 é neutra, 1 e 2 são negativas. Em frases negativas, a ordem se inverte |

Mudança de órgão ou de vínculo não conta como desligamento.

## Qualidade e privacidade

- Seis testes rodam antes da exportação. O principal confirma que o headcount de cada mês fecha com as entradas e saídas.
- As datas oficiais de ingresso confirmam o método de contagem de admissões.
- Nome, CPF e matrícula são descartados na leitura. Este repositório só tem totais.

## Limites

- O cadastro não informa o motivo do desligamento, então demissão voluntária não é separada.
- Carreiras com dados sigilosos, como a Polícia Federal, não entram.
- Nos meses mais recentes, uma ausência temporária ainda pode aparecer como desligamento.
- A pesquisa teve taxa de resposta de 9,2%. O painel oficial divulga 27 perguntas por tipo de órgão. Remuneração, carga de trabalho e segurança psicológica só saem para o governo todo e ficam fora do painel.
- Painel e relatório oficiais diferem em até 2 pontos na mesma pergunta. O painel deste projeto usa o primeiro.
- A segunda edição da pesquisa já foi realizada, mas ainda não tem resultados detalhados publicados.
- O sentimento vem das notas da pesquisa. Os relatórios consultados não trazem comentários escritos.

## Estrutura

| Arquivo | Conteúdo |
|---|---|
| [`src/coletar_siape.py`](src/coletar_siape.py) | Baixa o cadastro mensal, sem dados pessoais (bronze) |
| [`sql/silver.sql`](sql/silver.sql) | Uma linha por servidor e mês, com entradas e saídas |
| [`sql/gold.sql`](sql/gold.sql) | Indicadores por mês e órgão |
| [`src/processar.py`](src/processar.py) | Executa o SQL e os testes |
| [`src/preparar_fontes.py`](src/preparar_fontes.py) | Pesquisa (governo todo) e concurso |
| [`src/coletar_pesquisa.py`](src/coletar_pesquisa.py) | Pesquisa por tipo de órgão, conferida com o relatório |
| [`src/exportar_web.py`](src/exportar_web.py) | Arquivos usados pelos painéis |
| `dados/` | Tabelas gold em CSV |

## Como executar

```bash
pip install -r requirements.txt
python src/coletar_siape.py coleta 202412 202501 202502 202503 202504 202505 202506 202507 202508 202509 202510 202511 202512 202601 202602 202603 202604 202605 202606 202607 202608 202609 202610 202611
python src/coletar_siape.py coleta --aposentados 202611
python src/processar.py coleta
python src/preparar_fontes.py
python src/coletar_pesquisa.py
python src/exportar_web.py
```

## Tecnologias

SQL (DuckDB), Python (pandas), JavaScript e GitHub Pages.
