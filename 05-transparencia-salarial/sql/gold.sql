-- Camada gold: uma linha por edição, estado e recorte. Entrada: views tb_bronze_*.
-- "Não identificado" fica fora: são registros sem estado, sexo, raça ou cargo informado.
create or replace table tb_gold_remuneracoes_grupos as
select nm_edicao, dt_referencia, nm_uf, tp_grupo, qt_vinculo, vl_remuneracao_med_brl, vl_salario_medn_brl,
    cast(round(qt_estabelecimento) as int) as qt_estabelecimento
from tb_bronze_grupos
where nm_uf <> 'Não identificado' and tp_grupo <> 'Não Identificado'
order by dt_referencia, nm_uf, tp_grupo;

create or replace table tb_gold_remuneracoes_cargos as
select nm_edicao, dt_referencia, nm_uf,
    case when tp_cargo = 'Total'               then 'Total'
         when tp_cargo like 'Dirigentes%'      then 'Dirigentes e gerentes'
         when tp_cargo like 'Profissionais%'   then 'Nível superior'
         when tp_cargo like 'Técnicos%'        then 'Técnicos de nível médio'
         when tp_cargo like '%Administrativos' then 'Administrativos'
         else 'Operacionais' end as tp_cargo,
    qt_vinculo, vl_remuneracao_med_brl, vl_salario_medn_brl,
    round(pc_razao_remuneracao, 4) as pc_razao_remuneracao, round(pc_razao_salario, 4) as pc_razao_salario
from tb_bronze_cargos
where nm_uf <> 'Não identificado' and tp_cargo not like 'Membros das Forças%'
order by dt_referencia, nm_uf, tp_cargo;

create or replace table tb_gold_politicas_remuneratorias as
select nm_edicao, dt_referencia, nm_uf, ds_politica, round(pc_estabelecimento, 4) as pc_estabelecimento
from tb_bronze_politicas
where nm_uf is not null and nm_uf <> 'Não identificado'
order by dt_referencia, nm_uf, ds_politica;
