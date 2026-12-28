-- SILVER: dado limpo e com nomes padronizados. Granularidade: 1 linha por colaborador.
-- Regra: padroniza o nome da área e remove linhas duplicadas.
CREATE OR REPLACE TABLE tb_silver_colaboradores AS
WITH padronizado AS (
    -- a bronze mantém os nomes da origem; o padrão de colunas começa aqui
    SELECT
        id_colaborador                                                  AS id_colaborador_pk,
        UPPER(SUBSTR(TRIM(area), 1, 1)) || LOWER(SUBSTR(TRIM(area), 2)) AS nm_area,
        NULLIF(TRIM(tipo_desligamento), '')                             AS tp_desligamento,
        CAST(data_admissao AS DATE)                                     AS dt_admissao,
        CAST(data_desligamento AS DATE)                                 AS dt_desligamento,
        NULLIF(TRIM(motivo_desligamento), '')                           AS ds_motivo_desligamento
    FROM tb_bronze_colaboradores
),
numerado AS (
    -- ROW_NUMBER numera as repetições de cada colaborador; ficamos só com a 1ª
    SELECT *,
        ROW_NUMBER() OVER (PARTITION BY id_colaborador_pk ORDER BY dt_admissao) AS no_ordem
    FROM padronizado
)
SELECT id_colaborador_pk, nm_area, tp_desligamento, dt_admissao, dt_desligamento, ds_motivo_desligamento
FROM numerado
WHERE no_ordem = 1;
