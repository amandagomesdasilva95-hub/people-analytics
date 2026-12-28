-- Qual área mais perde gente em 2025?
-- Turnover anual = desligamentos do ano / headcount médio do ano.
SELECT
    area,
    SUM(desligamentos) AS desligamentos,
    ROUND(AVG((headcount_inicial + headcount_final) / 2.0), 1) AS headcount_medio,
    ROUND(100.0 * SUM(desligamentos)
        / AVG((headcount_inicial + headcount_final) / 2.0), 1) AS turnover_pct,
    ROUND(100.0 * SUM(desligamentos_voluntarios)
        / AVG((headcount_inicial + headcount_final) / 2.0), 1) AS turnover_voluntario_pct
FROM gold_movimentacao_mensal
WHERE mes BETWEEN DATE '2025-01-01' AND DATE '2025-12-01'
GROUP BY area
ORDER BY turnover_pct DESC;
