-- SILVER: dado limpo. Granularidade: 1 linha por colaborador.
-- Regra: padroniza o nome da área e remove linhas duplicadas.
CREATE OR REPLACE TABLE silver_colaborador AS
WITH padronizado AS (
    SELECT
        id_colaborador,
        UPPER(SUBSTR(TRIM(area), 1, 1)) || LOWER(SUBSTR(TRIM(area), 2)) AS area,
        CAST(data_admissao AS DATE)            AS data_admissao,
        CAST(data_desligamento AS DATE)        AS data_desligamento,
        NULLIF(TRIM(tipo_desligamento), '')    AS tipo_desligamento,
        NULLIF(TRIM(motivo_desligamento), '')  AS motivo_desligamento
    FROM bronze_colaborador
),
numerado AS (
    -- ROW_NUMBER numera as repetições de cada colaborador; ficamos só com a 1ª
    SELECT *,
        ROW_NUMBER() OVER (PARTITION BY id_colaborador ORDER BY data_admissao) AS ordem
    FROM padronizado
)
SELECT id_colaborador, area, data_admissao, data_desligamento,
       tipo_desligamento, motivo_desligamento
FROM numerado
WHERE ordem = 1;
