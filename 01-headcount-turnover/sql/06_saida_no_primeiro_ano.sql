-- De cada 100 admitidos, quantos saem antes de completar 1 ano?
-- Só entram admitidos de 2021 a 2024: quem entrou em 2025 ainda não teve
-- 12 meses para ser observado e puxaria a taxa para baixo.
SELECT
    nm_area,
    COUNT(*) AS qt_admitido,
    COUNT(*) FILTER (WHERE dt_desligamento < dt_admissao + INTERVAL 1 YEAR) AS qt_saida_primeiro_ano,
    ROUND(100.0 * COUNT(*) FILTER (WHERE dt_desligamento < dt_admissao + INTERVAL 1 YEAR)
        / COUNT(*), 1) AS pc_saida_primeiro_ano
FROM tb_silver_colaboradores
WHERE dt_admissao BETWEEN DATE '2021-01-01' AND DATE '2024-12-31'
GROUP BY nm_area
ORDER BY pc_saida_primeiro_ano DESC;
