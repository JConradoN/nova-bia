import os
import json
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data")

# Definição dos novos usuários e seus perfis
usuarios = {
    "maria_chaves": {
        "perfil": {"nome": "Maria Chaves", "perfil_investidor": "Arrojado", "objetivo_principal": "Aposentadoria precoce"},
        "transacoes": [
            {"data": "2026-01-10", "descricao": "Dividendos", "valor": 1500.00, "tipo": "entrada"},
            {"data": "2026-01-15", "descricao": "Aluguel", "valor": 2000.00, "tipo": "saida"}
        ]
    },
    "carlos_heitor": {
        "perfil": {"nome": "Carlos Heitor", "perfil_investidor": "Conservador", "objetivo_principal": "Comprar casa própria"},
        "transacoes": [
            {"data": "2026-01-05", "descricao": "Salário", "valor": 8000.00, "tipo": "entrada"},
            {"data": "2026-01-20", "descricao": "Parcela Carro", "valor": 1200.00, "tipo": "saida"}
        ]
    },
    "lucia_vasconcelos": {
        "perfil": {"nome": "Lucia Vasconcelos", "perfil_investidor": "Moderado", "objetivo_principal": "Educação dos filhos"},
        "transacoes": [
            {"data": "2026-01-02", "descricao": "Rendimento FII", "valor": 450.00, "tipo": "entrada"},
            {"data": "2026-01-10", "descricao": "Escola", "valor": 800.00, "tipo": "saida"}
        ]
    },
    "paulo_mauricio": {
        "perfil": {"nome": "Paulo Mauricio", "perfil_investidor": "Arrojado", "objetivo_principal": "Viver de renda"},
        "transacoes": [
            {"data": "2026-01-01", "descricao": "Bônus", "valor": 12000.00, "tipo": "entrada"},
            {"data": "2026-01-05", "descricao": "Viagem", "valor": 5000.00, "tipo": "saida"}
        ]
    },
    "dio_mio": {
        "perfil": {"nome": "Dio Mio", "perfil_investidor": "Moderado", "objetivo_principal": "Fundo de Emergência"},
        "transacoes": [
            {"data": "2026-01-01", "descricao": "Depósito", "valor": 3000.00, "tipo": "entrada"},
            {"data": "2026-01-05", "descricao": "Supermercado", "valor": 400.00, "tipo": "saida"}
        ]
    }
}

def setup():
    for pasta, dados in usuarios.items():
        caminho_usuario = os.path.join(DATA_PATH, pasta)
        os.makedirs(caminho_usuario, exist_ok=True)
        
        # Salvar Perfil
        with open(os.path.join(caminho_usuario, 'perfil_investidor.json'), 'w', encoding='utf-8') as f:
            json.dump(dados["perfil"], f, indent=4, ensure_ascii=False)
        
        # Salvar Transações
        df = pd.DataFrame(dados["transacoes"])
        df.to_csv(os.path.join(caminho_usuario, 'transacoes.csv'), index=False, encoding='utf-8')
        
    print(f"✅ Sucesso! 5 novos usuários criados em: {DATA_PATH}")

if __name__ == "__main__":
    setup()