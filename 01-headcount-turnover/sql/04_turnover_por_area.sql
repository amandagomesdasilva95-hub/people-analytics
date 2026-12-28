-- Qual área mais perde gente em 2025?
-- Turnover anual = desligamentos do ano / headcount médio do ano.
SELECT
    nm_area,
    SUM(qt_desligamento) AS qt_desligamento,
    ROUND(AVG((qt_headcount_inicial + qt_headcount_final) / 2.0), 1) AS qt_headcount_med,
    ROUND(100.0 * SUM(qt_desligamento)
        / AVG((qt_headcount_inicial + qt_headcount_final) / 2.0), 1) AS pc_turnover,
    ROUND(100.0 * SUM(qt_desligamento_voluntario)
        / AVG((qt_headcount_inicial + qt_headcount_final) / 2.0), 1) AS pc_turnover_voluntario
FROM tb_gold_movimentacoes_mensais
WHERE dt_mes BETWEEN DATE '2025-01-01' AND DATE '2025-12-01'
GROUP BY nm_area
ORDER BY pc_turnover DESC;
