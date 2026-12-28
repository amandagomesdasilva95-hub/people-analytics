-- O turnover está subindo ou caindo?
-- Janela móvel de 12 meses: suaviza a oscilação de um mês isolado.
WITH empresa AS (
    SELECT mes, SUM(desligamentos) AS desligamentos,
           SUM(headcount_inicial + headcount_final) / 2.0 AS headcount_medio
    FROM gold_movimentacao_mensal
    GROUP BY mes
),
janela AS (
    SELECT mes,
        SUM(desligamentos)   OVER w AS desligamentos_12m,
        AVG(headcount_medio) OVER w AS headcount_medio_12m,
        COUNT(*)             OVER w AS meses_na_janela
    FROM empresa
    WINDOW w AS (ORDER BY mes ROWS BETWEEN 11 PRECEDING AND CURRENT ROW)
)
SELECT mes, ROUND(100.0 * desligamentos_12m / headcount_medio_12m, 1) AS turnover_12m_pct
FROM janela
WHERE meses_na_janela = 12
ORDER BY mes;
