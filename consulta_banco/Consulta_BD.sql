
#1 Quais as 5 operadoras com maior crescimento percentual de despesas entre o primeiro e o último trimestre analisado? 
    select d_atual.REG_ANS,
    SUM(d_atual.ValorDespesas) AS valor_atual,
    SUM(d_ant.ValorDespesas) AS valor_anterior,
    ROUND(
        ((SUM(d_atual.ValorDespesas) - SUM(d_ant.ValorDespesas))
        / SUM(d_ant.ValorDespesas)) * 100, 2
    ) AS crescimento_percentual
FROM despesas_consolidadas d_atual
JOIN despesas_consolidadas d_ant ON d_atual.REG_ANS = d_ant.REG_ANS
WHERE d_atual.trimestre = 3 AND d_ant.trimestre = 1
GROUP BY d_atual.REG_ANS
ORDER BY crescimento_percentual DESC
LIMIT 5;

#2  Qual a distribuição de despesas por UF? Liste os 5 estados com maiores despesas totais. 
select UF, sum(totaldespesas) as 'despesas'
 from despesas_agrupadas
 group by UF
order by despesas desc
limit 5;

#2.1 Desafio Adicional: media de despesas por UF, os 5 estados com maiores médias.
select UF, sum(totaldespesas) as despesas,  AVG(TotalDespesas) as media
from despesas_agrupadas
group by UF
order by despesas
limit 5

#3  Quantas operadoras tiveram despesas acima da média geral em pelo menos 2 dos 3 trimestres analisados? 
set @MEDIA_GERAL = 0.0;
select AVG(ValorDespesas) INTO @MEDIA_GERAL FROM despesas_consolidadas;

select COUNT(*) as 'tot'
FROM (

	select REG_ANS, count(*) as 'total' 
	from despesas_consolidadas 
	where ValorDespesas > @MEDIA_GERAL
	GROUP BY REG_ANS 
    having count(*) >= 2
    
) as total_despesas