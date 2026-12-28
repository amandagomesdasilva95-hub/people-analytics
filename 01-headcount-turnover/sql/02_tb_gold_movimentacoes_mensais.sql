-- GOLD: regra de negócio pronta para análise.
-- Granularidade: 1 linha por mês e área.
-- Ativo em uma data = admitido até a data e não desligado até a data.
CREATE OR REPLACE TABLE tb_gold_movimentacoes_mensais AS
WITH meses AS (
    SELECT CAST(dt_mes AS DATE) AS mes_inicio, LAST_DAY(dt_mes) AS mes_fim
    FROM generate_series(DATE '2022-01-01', DATE '2025-12-01', INTERVAL 1 MONTH) AS t(dt_mes)
),
areas AS (
    SELECT DISTINCT nm_area FROM tb_silver_colaboradores
)
SELECT
    m.mes_inicio AS dt_mes,
    a.nm_area,
    COUNT(*) FILTER (WHERE c.dt_admissao < m.mes_inicio
        AND (c.dt_desligamento IS NULL OR c.dt_desligamento >= m.mes_inicio)) AS qt_headcount_inicial,
    COUNT(*) FILTER (WHERE c.dt_admissao BETWEEN m.mes_inicio AND m.mes_fim)     AS qt_admissao,
    COUNT(*) FILTER (WHERE c.dt_desligamento BETWEEN m.mes_inicio AND m.mes_fim) AS qt_desligamento,
    COUNT(*) FILTER (WHERE c.dt_desligamento BETWEEN m.mes_inicio AND m.mes_fim
        AND c.tp_desligamento = 'Voluntário')                                    AS qt_desligamento_voluntario,
    COUNT(*) FILTER (WHERE c.dt_admissao <= m.mes_fim
        AND (c.dt_desligamento IS NULL OR c.dt_desligamento > m.mes_fim))      AS qt_headcount_final
FROM meses AS m
CROSS JOIN areas AS a
JOIN tb_silver_colaboradores AS c ON c.nm_area = a.nm_area
GROUP BY m.mes_inicio, m.mes_fim, a.nm_area;
