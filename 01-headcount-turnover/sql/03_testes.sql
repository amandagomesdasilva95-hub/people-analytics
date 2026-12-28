-- TESTES DE QUALIDADE: cada consulta conta linhas com erro. O esperado é 0.
SELECT 'colaborador duplicado na silver' AS teste, COUNT(*) AS erros
FROM (SELECT id_colaborador_pk FROM tb_silver_colaboradores GROUP BY 1 HAVING COUNT(*) > 1)
UNION ALL
SELECT 'colaborador perdido entre bronze e silver',
       (SELECT COUNT(DISTINCT id_colaborador) FROM tb_bronze_colaboradores)
     - (SELECT COUNT(*) FROM tb_silver_colaboradores)
UNION ALL
SELECT 'área fora da lista esperada', COUNT(*) FROM tb_silver_colaboradores
WHERE nm_area NOT IN ('Vendas', 'Oficina', 'Administrativo', 'Atendimento', 'Tecnologia')
UNION ALL
SELECT 'desligamento antes da admissão', COUNT(*) FROM tb_silver_colaboradores
WHERE dt_desligamento < dt_admissao
UNION ALL
SELECT 'headcount não fecha no mês', COUNT(*) FROM tb_gold_movimentacoes_mensais
WHERE qt_headcount_inicial + qt_admissao - qt_desligamento <> qt_headcount_final
UNION ALL
SELECT 'headcount inicial diferente do final anterior', COUNT(*) FROM (
    SELECT qt_headcount_inicial,
           LAG(qt_headcount_final) OVER (PARTITION BY nm_area ORDER BY dt_mes) AS qt_headcount_final_anterior
    FROM tb_gold_movimentacoes_mensais)
WHERE qt_headcount_inicial <> qt_headcount_final_anterior;
