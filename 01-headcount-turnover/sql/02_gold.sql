-- GOLD: regra de negócio pronta para análise.
-- Granularidade: 1 linha por mês e área.
-- Ativo em uma data = admitido até a data e não desligado até a data.
CREATE OR REPLACE TABLE gold_movimentacao_mensal AS
WITH meses AS (
    SELECT CAST(mes AS DATE) AS mes_inicio, LAST_DAY(mes) AS mes_fim
    FROM generate_series(DATE '2022-01-01', DATE '2025-12-01', INTERVAL 1 MONTH) AS t(mes)
),
areas AS (
    SELECT DISTINCT area FROM silver_colaborador
)
SELECT
    m.mes_inicio AS mes,
    a.area,
    COUNT(*) FILTER (WHERE c.data_admissao < m.mes_inicio
        AND (c.data_desligamento IS NULL OR c.data_desligamento >= m.mes_inicio)) AS headcount_inicial,
    COUNT(*) FILTER (WHERE c.data_admissao BETWEEN m.mes_inicio AND m.mes_fim)     AS admissoes,
    COUNT(*) FILTER (WHERE c.data_desligamento BETWEEN m.mes_inicio AND m.mes_fim) AS desligamentos,
    COUNT(*) FILTER (WHERE c.data_desligamento BETWEEN m.mes_inicio AND m.mes_fim
        AND c.tipo_desligamento = 'Voluntário')                                    AS desligamentos_voluntarios,
    COUNT(*) FILTER (WHERE c.data_admissao <= m.mes_fim
        AND (c.data_desligamento IS NULL OR c.data_desligamento > m.mes_fim))      AS headcount_final
FROM meses AS m
CROSS JOIN areas AS a
JOIN silver_colaborador AS c ON c.area = a.area
GROUP BY m.mes_inicio, m.mes_fim, a.area;
