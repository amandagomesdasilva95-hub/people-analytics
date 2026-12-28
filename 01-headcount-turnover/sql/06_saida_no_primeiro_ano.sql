-- De cada 100 admitidos, quantos saem antes de completar 1 ano?
-- Só entram admitidos de 2021 a 2024: quem entrou em 2025 ainda não teve
-- 12 meses para ser observado e puxaria a taxa para baixo.
SELECT
    area,
    COUNT(*) AS admitidos,
    COUNT(*) FILTER (WHERE data_desligamento < data_admissao + INTERVAL 1 YEAR) AS saidas_1o_ano,
    ROUND(100.0 * COUNT(*) FILTER (WHERE data_desligamento < data_admissao + INTERVAL 1 YEAR)
        / COUNT(*), 1) AS saida_1o_ano_pct
FROM silver_colaborador
WHERE data_admissao BETWEEN DATE '2021-01-01' AND DATE '2024-12-31'
GROUP BY area
ORDER BY saida_1o_ano_pct DESC;
