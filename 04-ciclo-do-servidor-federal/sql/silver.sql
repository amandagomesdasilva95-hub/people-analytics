-- Agrupa os órgãos em oito categorias.
create or replace macro fn_classificar_orgao(nome) as case
    when strip_accents(upper(nome)) similar to '.*(UNIVERSIDADE|UNIV\.|UNIV ).*'          then 'Universidades'
    when strip_accents(upper(nome)) similar to '.*(INSTITUTO FEDERAL|INST\. ?FED|INST FED|CENTRO FED|COLEGIO PEDRO II).*' then 'Institutos federais'
    when strip_accents(upper(nome)) like 'INSTITUTO NACIONAL DO SEGURO SOCIAL%'          then 'INSS'
    when strip_accents(upper(nome)) like 'MINISTERIO DA SAUDE%'                          then 'Saúde'
    when strip_accents(upper(nome)) like 'MINISTERIO DA FAZENDA%'                        then 'Fazenda'
    when strip_accents(upper(nome)) like 'MIN GESTAO E INOV%'                            then 'Gestão e Inovação'
    when strip_accents(upper(nome)) like '%EX-TERRITORIO%'                               then 'Ex-territórios'
    else 'Demais órgãos' end;

-- Camada silver: uma linha por servidor e mês. Entrada: view vw_bronze_servidores.
-- População: servidores ativos permanentes, com cargo efetivo.
create or replace table tb_silver_servidores_mensais as
select *, fn_classificar_orgao(nm_orgao) as tp_orgao from (
select
    Id_SERVIDOR_PORTAL                                         as id_servidor_fk,
    cast(strptime(ANO_MES, '%Y%m') as date)                    as dt_mes,
    -- quem acumula dois cargos conta uma vez, pelo vínculo mais antigo
    arg_min(ORG_LOTACAO, (coalesce(try_strptime(DATA_INGRESSO_ORGAO, '%d/%m/%Y'), date '2999-01-01'), ORG_LOTACAO)) as nm_orgao,
    min(cast(try_strptime(DATA_DIPLOMA_INGRESSO_SERVICOPUBLICO, '%d/%m/%Y') as date)) as dt_ingresso_servico_publico
from vw_bronze_servidores
where TIPO_VINCULO = 'Cargo' and SITUACAO_VINCULO = 'ATIVO PERMANENTE'
group by 1, 2);

-- Entradas e saídas: compara cada servidor com o mês anterior e o seguinte.
create or replace table tb_silver_movimentacoes as
with historico as (
    select *,
        lag(dt_mes)  over (partition by id_servidor_fk order by dt_mes) as dt_mes_anterior,
        lead(dt_mes) over (partition by id_servidor_fk order by dt_mes) as dt_mes_seguinte
    from tb_silver_servidores_mensais
), limite as (select min(dt_mes) as dt_min, max(dt_mes) as dt_max from tb_silver_servidores_mensais)
select id_servidor_fk, dt_mes, tp_orgao, dt_ingresso_servico_publico,
    case when dt_mes_anterior is null and datediff('month', dt_ingresso_servico_publico, dt_mes) between 0 and 3
         then 'Admissão' else 'Outra entrada' end as tp_movimentacao
from historico, limite
where dt_mes > dt_min and (dt_mes_anterior is null or dt_mes_anterior < dt_mes - interval 1 month)
union all
select h.id_servidor_fk, cast(h.dt_mes + interval 1 month as date), h.tp_orgao, h.dt_ingresso_servico_publico,
    case when h.dt_mes_seguinte is not null      then 'Outra saída'          -- voltou depois
         when a.id_servidor_fk is not null       then 'Aposentadoria'
         when v.id_servidor_fk is not null       then 'Outra saída'          -- segue no cadastro, com outro vínculo
         else 'Outro desligamento' end
from historico h cross join limite
left join (select distinct Id_SERVIDOR_PORTAL as id_servidor_fk from vw_bronze_aposentados) a using (id_servidor_fk)
left join (select distinct Id_SERVIDOR_PORTAL as id_servidor_fk from vw_bronze_servidores
           where ANO_MES = (select max(ANO_MES) from vw_bronze_servidores)) v using (id_servidor_fk)
where h.dt_mes < dt_max and (h.dt_mes_seguinte is null or h.dt_mes_seguinte > h.dt_mes + interval 1 month);
