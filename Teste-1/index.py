import sys
import requests
import os
import zipfile
from urllib.parse import urlparse
import pandas as pd
from BD import criar_conexao



def baixar_extrair_zip():
    arquivos_trimestres = ['1T2025.zip', '2T2025.zip', '3T2025.zip']   
    i = 0
    for i in range(len(arquivos_trimestres)):
        url="https://dadosabertos.ans.gov.br/FTP/PDA/demonstracoes_contabeis/2025/" + arquivos_trimestres[i]

        response = requests.get(url, stream=True)

        if response.status_code == 200:
            pasta_arquivos='arquivos'
            if not os.path.exists(pasta_arquivos):
                os.makedirs(pasta_arquivos)

            caminho_arquivo_zip = os.path.join('./', pasta_arquivos, arquivos_trimestres[i])
        
            with open(caminho_arquivo_zip,'wb') as arquivo:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        arquivo.write(chunk)
            
            pasta_extracao= 'extraidos'

            pasta_extracao = arquivos_trimestres[i].replace('.zip', '')
            pasta_extracao = os.path.join('./', 'extraidos')

            if not os.path.exists(pasta_extracao):
                os.makedirs(pasta_extracao)

            with zipfile.ZipFile(caminho_arquivo_zip, 'r') as zip_ref:
                zip_ref.extractall(pasta_extracao)
               
    

def carregar_dados_csv():
    lista_dfs = []
    arquivos_csv = ['1T2025.csv', '2T2025.csv', '3T2025.csv']
    
    i=0
    for i in range (len(arquivos_csv)):
        df = pd.read_csv('./extraidos/' + arquivos_csv[i], sep=';', 
                        decimal=',',
                        encoding='utf-8')
        
        df = df[df["DESCRICAO"] == "Despesas com Eventos / Sinistros"]
        df=df[["REG_ANS", "VL_SALDO_FINAL"]]
        
       
        df.rename(columns={"VL_SALDO_FINAL": "ValorDespesas"}, inplace=True)
        
       
        df['Trimestre'] = int(arquivos_csv[i][:1])   
        df['Ano'] = 2025
        

        lista_dfs.append(df)
        
    df_csv = pd.concat(lista_dfs)

    df_invalido = df_csv[df_csv["ValorDespesas"] < 0]
    df_csv = df_csv[df_csv["ValorDespesas"] >= 0]
    df_csv = df_csv.drop_duplicates('REG_ANS', keep='first')
        
    df_csv.to_csv("./extraidos/consolidado_despesas.csv", sep=';', decimal=',', index=False)
    df_invalido.to_csv("./extraidos/consolidado_invalidos.csv", sep=';', decimal=',', index=False)

    zip = 'zips'

    if not os.path.exists(zip):
                os.makedirs(zip)

    csv_path = "./extraidos/consolidado_despesas.csv"
    zip_path = "./zips/consolidado_despesas.zip"

    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        zipf.write(csv_path, arcname=os.path.basename(csv_path))


def validar_cnpj(cnpj):
    
    cnpj = str(cnpj)
    cnpj = cnpj.replace(".", "").replace("-", "").replace("/", "").strip()

    if len(cnpj) == 14 and cnpj.isdigit() and cnpj != cnpj[0] * 14 and float(cnpj)>0:
        return calcular_digitos_verificadores(cnpj)
    else:
        return False
    
def calcular_digitos_verificadores(cnpj):

    multiplicadores_1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    multiplicadores_2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    i=0
    l=0
    soma_1=0
    soma_2=0
    resto_1=0
    resto_2=0
    digito_1=0
    digito_2=0  

    for i in range(12):
        soma_1 += int(cnpj[i]) * multiplicadores_1[i]
        resto_1 = soma_1 % 11
    if resto_1 < 2:
        digito_1 = 0
    else:
        digito_1 = 11 - resto_1
    
    for l in range(13):
        soma_2 += int(cnpj[l]) * multiplicadores_2[l]
        resto_2 = soma_2 % 11
    if resto_2 < 2:
        digito_2 = 0
    else:
        digito_2 = 11 - resto_2
    
    return int(cnpj[12]) == digito_1 and int(cnpj[13]) == digito_2  


def Baixar_aqrquivo_csv():

    relatorio = ['Relatorio_cadop.csv']

    i = 0
    for i in range(len(relatorio)):
        url="https://dadosabertos.ans.gov.br/FTP/PDA/operadoras_de_plano_de_saude_ativas/" + relatorio[i]

        response = requests.get(url, stream=True)

        if response.status_code == 200:
            pasta_Operadoras='Dados_Operadoras_Ativas'
        if not os.path.exists(pasta_Operadoras):
            os.makedirs(pasta_Operadoras)

        caminho_arquivo_csv = os.path.join('./', pasta_Operadoras, relatorio[i])
        
        with open(caminho_arquivo_csv,'wb') as arquivo:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    arquivo.write(chunk)

    df = pd.read_csv(caminho_arquivo_csv,
                     sep=';', 
                     decimal=',', 
                     encoding='utf-8')
    
    df = df[['CNPJ', 'Razao_Social', 'REGISTRO_OPERADORA','Modalidade','UF']]
    df['CNPJ_Valido'] = df['CNPJ'].apply(validar_cnpj)
    df.to_csv("./Dados_Operadoras_Ativas/operadoras_validas.csv", sep=';', decimal=',', index=False)


def uniao_dados():
    df_despesas = pd.read_csv("./extraidos/consolidado_despesas.csv", sep=';', decimal=',')
    df_operadoras = pd.read_csv("./Dados_Operadoras_Ativas/operadoras_validas.csv", sep=';', decimal=',')

    df_unido = pd.merge(df_despesas, df_operadoras, 
                        left_on='REG_ANS', 
                        right_on='REGISTRO_OPERADORA', 
                        how='inner')
    
    df_unido = df_unido.drop_duplicates('CNPJ', keep='first')

    df_invalido = df_unido[df_unido['CNPJ_Valido'] == False]
    df_invalido.to_csv("./Dados_Operadoras_Ativas/dados_invalidos.csv", sep=';', decimal=',', index=False)
    
    df_unido = df_unido[df_unido['CNPJ_Valido'] == True]

    df_unido.to_csv("./Dados_Operadoras_Ativas/dados_unidos.csv", sep=';', decimal=',', index=False)

def agrupamento():
    df_unido = pd.read_csv("./Dados_Operadoras_Ativas/dados_unidos.csv", sep=';', decimal=',')

    df_agrupado = (
    df_unido
    .groupby(['Razao_Social', 'UF', 'CNPJ'])
    .agg(
        TotalDespesas=('ValorDespesas', 'sum'),
        MediaTrimestral=('ValorDespesas', 'mean'),
        DesvioPadrao=('ValorDespesas', 'std'),
        
    )
    .reset_index())

    df_agrupado = df_agrupado.sort_values(['TotalDespesas'], ascending=False)
    

    df_agrupado.to_csv("./Dados_Operadoras_Ativas/despesas_agrupadas.csv", sep=';', decimal=',', index=False)

    despesas_agrupadas = "./Dados_Operadoras_Ativas/despesas_agrupadas.csv"
    zip_path = "./zips/Teste_Jennifer.zip"


    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        zipf.write(despesas_agrupadas, arcname=os.path.basename(despesas_agrupadas))

def salvar_bd():
    conexao= criar_conexao()
    if conexao is not None:
        cursor = conexao.cursor()
    mysql = """
        CREATE TABLE if not exists operadoras_ativas (
        REGISTRO_OPERADORA VARCHAR(20) PRIMARY KEY,
        CNPJ CHAR(14)  unique,
        Razao_Social VARCHAR(255),
        Modalidade VARCHAR(100),
        UF CHAR(2),
        CNPJ_Valido BOOLEAN
    );"""
    cursor.execute(mysql)

    mysql ="""
        CREATE TABLE if not exists despesas_consolidadas (
        id_despesa INT AUTO_INCREMENT PRIMARY KEY,
        REG_ANS VARCHAR(20) NOT NULL,
        ValorDespesas DECIMAL(15,2),
        Trimestre int,
        Ano INT,
        INDEX idx_reg_ans (REG_ANS),
            CONSTRAINT fk_despesas_operadora
                FOREIGN KEY (REG_ANS)
                REFERENCES operadoras_ativas(REGISTRO_OPERADORA)
        );
    """ 
    cursor.execute(mysql)

    mysql= """
        CREATE TABLE if not exists despesas_agrupadas (
        id_agregado INT AUTO_INCREMENT PRIMARY KEY,
        Razao_Social VARCHAR(255),
        UF CHAR(2),
        TotalDespesas DECIMAL(15,2),
        MediaTrimestral DECIMAL(15,2),
        DesvioPadrao DECIMAL(15,2),
        cnpj CHAR(14),
        INDEX idx_cnpj_agrupadas (cnpj),
        CONSTRAINT fk_agrupadas_cnpj
            FOREIGN KEY (cnpj)
            REFERENCES operadoras_ativas(CNPJ)
    );"""
    cursor.execute(mysql)

def inserir_dados_operadoras():
    conexao= criar_conexao()
    if conexao is not None:
        cursor = conexao.cursor()
    df = pd.read_csv("./Dados_Operadoras_Ativas/operadoras_validas.csv", sep=';', decimal=',')

    df = df.dropna(subset=['REGISTRO_OPERADORA', 'CNPJ'])
            
            
    df = df.fillna({
        'Razao_Social': 'Não informado',
        'Modalidade': 'Não informado',
        'UF': 'XX',
        'CNPJ_Valido': False
        })
    


    for _, row in df.iterrows():
        mysql = """INSERT INTO operadoras_ativas 
                    (REGISTRO_OPERADORA, CNPJ, Razao_Social, Modalidade, UF, CNPJ_Valido) 
                    VALUES (%s, %s, %s, %s, %s, %s)"""
        valores = (
            row['REGISTRO_OPERADORA'], 
            row['CNPJ'], 
            row['Razao_Social'], 
            row['Modalidade'], 
            row['UF'], 
            row['CNPJ_Valido']
            )
        cursor.execute(mysql, valores)
    conexao.commit()


def inserir_dados_despesas_consolidadas():
    
    conexao = criar_conexao()
    if conexao is not None:
            cursor = conexao.cursor()
            df = pd.read_csv("./extraidos/consolidado_despesas.csv", sep=';', decimal=',')
            
            df = df.dropna(subset=['REG_ANS', 'ValorDespesas'])
            df['REG_ANS'] = df['REG_ANS'].astype(str)
            df = df.fillna({
                'Trimestre': 0,
                'Ano': 2025
            })

            for _, row in df.iterrows():
                try:
                    mysql = """INSERT INTO despesas_consolidadas 
                            (REG_ANS, ValorDespesas, Trimestre, Ano) 
                            VALUES (%s, %s, %s, %s)"""
                    valores = (
                        row['REG_ANS'], 
                        row['ValorDespesas'], 
                        row['Trimestre'], 
                        row['Ano']
                    )
                    cursor.execute(mysql, valores)
                except Exception as e:
                    print(f"Erro ao inserir dados para REG_ANS {row['REG_ANS']}: {e}")
            
            conexao.commit()
           

def inserir_dados_despesas_agrupadas():
   
    conexao = criar_conexao()
    if conexao is not None:
        
            cursor = conexao.cursor()
           
            df = pd.read_csv("./Dados_Operadoras_Ativas/despesas_agrupadas.csv", sep=';', decimal=',')
            df = df.dropna(subset=['CNPJ'])
            
            df = df.fillna({
                'Razao_Social': 'Não informado',
                'UF': 'XX',
                'TotalDespesas': 0.0,
                'MediaTrimestral': 0.0,
                'DesvioPadrao': 0.0
            })
            

            for _, row in df.iterrows():
                try:
                    mysql = """INSERT INTO despesas_agrupadas 
                            (Razao_Social, UF, TotalDespesas, MediaTrimestral, DesvioPadrao, cnpj) 
                            VALUES (%s, %s, %s, %s, %s, %s)"""
                    valores = (
                        row['Razao_Social'], 
                        row['UF'], 
                        row['TotalDespesas'], 
                        row['MediaTrimestral'], 
                        row['DesvioPadrao'], 
                        row['CNPJ']
                    )
                    cursor.execute(mysql, valores)
                except Exception as e:
                    print(f"Erro ao inserir dados para CNPJ {row['CNPJ']}: {e}")
            
            conexao.commit()
           

if __name__ == "__main__":
    #baixar_extrair_zip() 
    #carregar_dados_csv()
    #Baixar_aqrquivo_csv()
    #uniao_dados()
    #agrupamento()
    #salvar_bd()
    #inserir_dados_operadoras()
    inserir_dados_despesas_consolidadas()
    #inserir_dados_despesas_agrupadas()
    