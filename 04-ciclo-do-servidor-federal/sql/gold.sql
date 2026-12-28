-- Camada gold: indicadores prontos para o painel, sem dados individuais.
create or replace table tb_gold_ciclos_mensais as
with estoque as (
    select dt_mes, tp_orgao, count(*) as qt_headcount,
        count(*) filter (where datediff('year', dt_ingresso_servico_publico, dt_mes) >= 30) as qt_servidor_30_anos,
        count(*) filter (where datediff('year', dt_ingresso_servico_publico, dt_mes) < 5)   as qt_servidor_ate_5_anos,
        count(dt_ingresso_servico_publico) as qt_servidor_com_ingresso
    from tb_silver_servidores_mensais group by all
), fluxo as (
    select dt_mes, tp_orgao,
        count(*) filter (where tp_movimentacao = 'Admissão')           as qt_admissao,
        count(*) filter (where tp_movimentacao = 'Outra entrada')      as qt_outra_entrada,
        count(*) filter (where tp_movimentacao = 'Aposentadoria')      as qt_aposentadoria,
        count(*) filter (where tp_movimentacao = 'Outro desligamento') as qt_outro_desligamento,
        count(*) filter (where tp_movimentacao = 'Outra saída')        as qt_outra_saida
    from tb_silver_movimentacoes group by all
)
select e.*, coalesce(qt_admissao, 0) as qt_admissao, coalesce(qt_outra_entrada, 0) as qt_outra_entrada,
    coalesce(qt_aposentadoria, 0) as qt_aposentadoria, coalesce(qt_outro_desligamento, 0) as qt_outro_desligamento,
    coalesce(qt_outra_saida, 0) as qt_outra_saida
from estoque e left join fluxo f using (dt_mes, tp_orgao) order by 1, 2;

-- Desligamentos por tempo de serviço, para saber em que momento as pessoas saem.
create or replace table tb_gold_desligamentos_tempo as
with faixas as (
    select 'headcount' as tp_medida, year(dt_mes) as no_ano, datediff('year', dt_ingresso_servico_publico, dt_mes) as qt_ano_servico
    from tb_silver_servidores_mensais where dt_ingresso_servico_publico is not null and month(dt_mes) = 6
    union all
    select tp_movimentacao, year(dt_mes), datediff('year', dt_ingresso_servico_publico, dt_mes)
    from tb_silver_movimentacoes where tp_movimentacao in ('Aposentadoria', 'Outro desligamento') and dt_ingresso_servico_publico is not null
)
select no_ano, case when qt_ano_servico < 5 then '0 a 4 anos' when qt_ano_servico < 10 then '5 a 9 anos'
        when qt_ano_servico < 20 then '10 a 19 anos' when qt_ano_servico < 30 then '20 a 29 anos' else '30 anos ou mais' end as tp_faixa_tempo,
    min(qt_ano_servico) as qt_ano_servico_min,
    count(*) filter (where tp_medida = 'headcount') as qt_headcount,
    count(*) filter (where tp_medida = 'Aposentadoria') as qt_aposentadoria,
    count(*) filter (where tp_medida = 'Outro desligamento') as qt_outro_desligamento
from faixas group by 1, 2 order by 1, 3;

-- Força de trabalho por tipo de vínculo. Cada pessoa conta uma vez, pelo vínculo principal.
create or replace table tb_gold_vinculos_mensais as
with pessoas as (
    select cast(strptime(ANO_MES, '%Y%m') as date) as dt_mes, Id_SERVIDOR_PORTAL,
        min(case when SITUACAO_VINCULO = 'ATIVO PERMANENTE' then 1
                 when SITUACAO_VINCULO like '%CELETISTA%' or SITUACAO_VINCULO like 'EMPREG%' or SITUACAO_VINCULO like 'CLT%' then 2
                 when SITUACAO_VINCULO like 'CONT%' then 3
                 when SITUACAO_VINCULO like 'RESIDENCIA%' then 4
                 when SITUACAO_VINCULO like 'NOMEADO CARGO COMIS%' then 5
                 else 6 end) as cd_vinculo
    from vw_bronze_servidores where SITUACAO_VINCULO <> 'Sigiloso' group by 1, 2
)
select dt_mes, case cd_vinculo when 1 then 'Servidor permanente' when 2 then 'Empregado público' when 3 then 'Contrato temporário'
        when 4 then 'Residência e Mais Médicos' when 5 then 'Cargo em comissão' else 'Cedidos e outros' end as tp_vinculo,
    count(*) as qt_pessoa
from pessoas group by all order by 1, 3 desc;
