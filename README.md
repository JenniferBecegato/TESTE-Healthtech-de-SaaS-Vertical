# Análise de Despesas com Eventos/Sinistros 

Este projeto automatiza download e processamento de arquivo ZIP, e análise de dados de despesas com eventos/sinistros

# Objetivo

Extrair e consolidar dados trimestrais de despesas com eventos/sinistros, realizando tratamento de dados inconsistentes.

# Dados de Origem

Os dados obtidos são do portal de dados:
https://dadosabertos.ans.gov.br/FTP/PDA/demonstracoes_contabeis/2025/


# Funcionalidades

- Baixa automaticamente os arquivos ZIP de Demonstrações Contábeis dos últimos 3 trimestres.
- Descompacta os arquivos CSV nos ZIPs
- Filtra apenas registros de "Despesas com Eventos / Sinistros"
- Adiciona colunas de trimestre e ano
- Conversão de valores com vírgula decimal para formato numérico
- Remoção de duplicatas por REG_ANS (mantém primeiro registro)
- Separa registros com valores negativos (inválidos)
- Gera arquivos CSV consolidados com formatação brasileira

# Estratégia de Processamento Incremental

A decisão de implementar o processamento incremental foi adotada, pois essa abordagem permite trabalhar com o volume de dados de forma mais organizada e controlada. Ao realizar o processamento em etapas, torna-se mais fácil acompanhar o progresso, identificar possíveis erros e efetuar correções ao longo do desenvolvimento. Além disso, o processamento incremental reduz o risco de sobrecarga do sistema, favorece a escalabilidade da aplicação e contribui para uma melhor performance, especialmente em cenários que envolvem grandes volumes de dados.

# Tratamento de inconsistências de dados

O tratamento das inconsistências nos dados foi realizado de forma a garantir a organização e a confiabilidade das informações processadas. Os registros com valores negativos, considerados inconsistentes para o contexto da aplicação, foram separados e armazenados em uma pasta específica denominada de "consolidado_invalidos.csv", permitindo sua análise posterior sem comprometer o conjunto principal de dados.

Os dados válidos foram armazenados em uma pasta distinta "consolidado_despesas.csv", assegurando que apenas informações consistentes e adequadas fossem utilizadas no processamento principal.

Em relação aos dados duplicados, optou-se por manter apenas o primeiro registro identificado, descartando as demais ocorrências. Essa decisão foi tomada com o objetivo de evitar redundância, reduzir o volume de dados processados e preservar a consistência das informações, garantindo melhor desempenho e confiabilidade dos resultados.

# Tratamento de CNPJs Inválidos

Durante o processamento dos dados, foram identificados registros com CNPJs inválidos, decorrentes de erros de formato, sequências inválidas e falha na validação dos dígitos verificadores.Os registros com CNPJs inválidos não foram utilizados nas análises, eles foram separados e armazenados em um arquivo específico denominado "dados_invalidos.csv". Essa decisão visa garantir a confiabilidade dos resultados obtidos, evitando que informações inconsistentes impactem as análises e para fins de auditoria e possível tratamento futuro. A separação dos registros inválidos foi escolhida por conta que a correção automática pode introduzir erros, enquanto o descarte completo compromete a rastreabilidade e a transparência do processo.
Portanto, essa tomada de decisão garante maior integridade e confiabilidade dos dados analisados, mantém a rastreabilidade dos registros inconsistentes, permite auditoria e correção posterior e segue boas práticas de processamento. Mas nesse cenário há a necessidade de armazenamento adicional para os dados inválidos e exige análise posterior caso os registros inválidos precisem ser reaproveitados.

# Estratégia de Processamento do Join

Para a integração dos conjuntos de dados, foi adotada a estratégia de inner join, utilizando o campo REGISTRO_OPERADORA como chave de junção. Essa abordagem mantém apenas os registros que possuem correspondência em ambos os conjuntos de dados. O resultado do join foi armazenado no arquivo “Operadoras_validas”, no qual foram
posteriormente adicionados os campos faltantes: CNPJ, Razao_Social, Modalidade, UF e CNPJ_Valido.
A escolha do inner join foi motivada pelo objetivo de trabalhar exclusivamente com registros completos e consistentes.Como a análise depende da existência de informações em ambos os conjuntos, registros sem correspondência não agregariam valor analítico e poderiam comprometer a interpretação dos resultados.Além disso, considerando o tamanho estimado dos dados, o uso do inner join reduz o volume final de dados, contribuindo para melhor desempenho e menor consumo de recursos.

# Estratégia de Ordenação

A ordenação dos dados foi realizada utilizando as funções nativas da biblioteca Pandas, por meio do método "sort_values". Essa abordagem foi escolhida por ser eficiente para o volume de dados trabalhado e adequada ao processamento em memória. Além disso, o uso de funções nativas garante maior legibilidade do código e facilidade de manutenção.


# Normalização

A escolha por utilizar tabelas normalizadas e separadas foi baseada no volume de dados e na complexidade das consultas. Considerando o volume de dados, a normalização reduz a redundância de informações, permitindo melhor organização e menor consumo de armazenamento. Em relação às atualizações, essa abordagem facilita a manutenção dos dados, pois as informações precisam ser alteradas em apenas um lugar, evitando erros e mantendo os dados corretos. Em relação às consultas, a separação das tabelas pode exigir que elas sejam conectadas entre si, o que deixa as consultas um pouco mais complexas. Mesmo assim, essa escolha é adequada, pois ajuda a manter os dados organizados, corretos e mais fáceis de cuidar ao longo do tempo.

# Tipos de Dados

Para o armazenamento de valores monetários, foi utilizado o tipo de dado decimal com duas casas decimais. Essa escolha garante maior precisão nos cálculos financeiros, evitando erros de arredondamento que podem ocorrer com outros tipos numéricos. Além disso, essa escolha facilita o uso futuro dos dados, permitindo análises financeiras sem perda de qualidade ou necessidade de conversões.

# Análise dos Dados na Importação

Durante a importação dos arquivos CSV, foram identificadas algumas inconsistências nos dados. Para cada caso, foi adotada a seguinte abordagem:
- Registros com valores null em campos considerados obrigatórios foram rejeitados. Essa decisão evita a entrada de dados incompletos e garante maior confiabilidade.
- Strings em campos numériocos foram convertidos para inteiro, essa abordagem facilita cálculos, filtros e análises por período, mantendo os dados consistentes.

# Query 3 — Operadoras com Despesas Acima da Média em Múltiplos Trimestres

Para responder a esta consulta, foi adotada uma abordagem em duas etapas utilizando recursos nativos do MySQL. Primeiramente, a média geral das despesas foi calculada e armazenada em uma variável SQL. Em seguida, essa média foi utilizada como referência para identificar as operadoras que apresentaram despesas acima desse valor em pelo menos dois dos três trimestres analisados. A consulta agrupa os registros por operadora e conta o número de trimestres em que a despesa ultrapassou a média geral. Por fim, é retornada a quantidade total de operadoras que atenderam a esse critério.
O uso de uma variável SQL deixa a consulta mais fácil de entender, pois separa o cálculo da média da parte que filtra os dados.
Além disso, a média é calculada apenas uma vez, o que facilita ajustes e evita repetição. Em relação ao desempenho, essa solução é adequada para o tamanho dos dados do projeto, pois evita cálculos desnecessários e mantém a consulta simples.