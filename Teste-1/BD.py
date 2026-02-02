import mysql.connector
from mysql.connector import Error

def criar_conexao():
    conexao = None
    try:
        conexao = mysql.connector.connect(
            host="localhost",
            user="root",
            password="Jenny210702@",
            database="banco"
        )
        print("Conexão ao banco de dados MySQL bem-sucedida")
    except Error as e:
        print(f"Ocorreu um erro ao conectar ao MySQL: {e}")
    return conexao
