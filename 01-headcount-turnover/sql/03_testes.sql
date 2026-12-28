-- TESTES DE QUALIDADE: cada consulta conta linhas com erro. O esperado é 0.
SELECT 'colaborador duplicado na silver' AS teste, COUNT(*) AS erros
FROM (SELECT id_colaborador FROM silver_colaborador GROUP BY 1 HAVING COUNT(*) > 1)
UNION ALL
SELECT 'colaborador perdido entre bronze e silver',
       (SELECT COUNT(DISTINCT id_colaborador) FROM bronze_colaborador)
     - (SELECT COUNT(*) FROM silver_colaborador)
UNION ALL
SELECT 'área fora da lista esperada', COUNT(*) FROM silver_colaborador
WHERE area NOT IN ('Vendas', 'Oficina', 'Administrativo', 'Atendimento', 'Tecnologia')
UNION ALL
SELECT 'desligamento antes da admissão', COUNT(*) FROM silver_colaborador
WHERE data_desligamento < data_admissao
UNION ALL
SELECT 'headcount não fecha no mês', COUNT(*) FROM gold_movimentacao_mensal
WHERE headcount_inicial + admissoes - desligamentos <> headcount_final
UNION ALL
SELECT 'headcount inicial diferente do final anterior', COUNT(*) FROM (
    SELECT headcount_inicial,
           LAG(headcount_final) OVER (PARTITION BY area ORDER BY mes) AS final_anterior
    FROM gold_movimentacao_mensal)
WHERE headcount_inicial <> final_anterior;
