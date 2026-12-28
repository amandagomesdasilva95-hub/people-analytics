-- O turnover está subindo ou caindo?
-- Janela móvel de 12 meses: suaviza a oscilação de um mês isolado.
WITH empresa AS (
    SELECT dt_mes, SUM(qt_desligamento) AS qt_desligamento,
           SUM(qt_headcount_inicial + qt_headcount_final) / 2.0 AS qt_headcount_med
    FROM tb_gold_movimentacoes_mensais
    GROUP BY dt_mes
),
janela AS (
    SELECT dt_mes,
        SUM(qt_desligamento)   OVER w AS qt_desligamento_12_meses,
        AVG(qt_headcount_med) OVER w AS qt_headcount_12_meses_med,
        COUNT(*)             OVER w AS qt_mes_janela
    FROM empresa
    WINDOW w AS (ORDER BY dt_mes ROWS BETWEEN 11 PRECEDING AND CURRENT ROW)
)
SELECT dt_mes, ROUND(100.0 * qt_desligamento_12_meses / qt_headcount_12_meses_med, 1) AS pc_turnover_12_meses
FROM janela
WHERE qt_mes_janela = 12
ORDER BY dt_mes;
