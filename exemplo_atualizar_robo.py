#!/usr/bin/env python3
"""
Script de exemplo para atualizar um robô e notificar automaticamente todos os assinantes.

Este script demonstra como:
1. Fazer login como admin
2. Atualizar a versão de um robô
3. O sistema automaticamente cria notificações para todos os usuários que contrataram o robô

Uso:
    python exemplo_atualizar_robo.py
"""

import requests
import sys

# Configuração
BASE_URL = 'http://localhost:5000'
ADMIN_EMAIL = 'admin@painel.com'
ADMIN_PASSWORD = 'admin123'


def fazer_login_admin():
    """Faz login como administrador e retorna o token JWT"""
    print("🔐 Fazendo login como administrador...")
    
    response = requests.post(f'{BASE_URL}/api/auth/login', json={
        'email': ADMIN_EMAIL,
        'password': ADMIN_PASSWORD
    })
    
    if response.status_code != 200:
        print(f"❌ Erro ao fazer login: {response.json()}")
        sys.exit(1)
    
    data = response.json()
    print(f"✅ Login realizado com sucesso! Usuário: {data['user']['nome']}")
    return data['access_token']


def listar_robos(token):
    """Lista todos os robôs cadastrados"""
    print("\n📦 Listando robôs cadastrados...")
    
    response = requests.get(
        f'{BASE_URL}/api/robos',
        headers={'Authorization': f'Bearer {token}'}
    )
    
    if response.status_code != 200:
        print(f"❌ Erro ao listar robôs: {response.json()}")
        return []
    
    robos = response.json()
    
    if not robos:
        print("⚠️  Nenhum robô cadastrado ainda.")
        return []
    
    print(f"✅ {len(robos)} robô(s) encontrado(s):")
    for robo in robos:
        print(f"   ID: {robo['id']} | Nome: {robo['nome']} | Versão: {robo['versao']}")
    
    return robos


def atualizar_versao_robo(token, robo_id, nova_versao):
    """
    Atualiza a versão de um robô.
    
    Quando a versão é atualizada, o backend automaticamente:
    - Cria notificações para todos os assinantes do robô
    - Marca que há uma nova versão disponível
    """
    print(f"\n🔄 Atualizando robô ID {robo_id} para versão {nova_versao}...")
    
    response = requests.put(
        f'{BASE_URL}/api/robos/{robo_id}',
        headers={'Authorization': f'Bearer {token}'},
        data={'versao': nova_versao}
    )
    
    if response.status_code != 200:
        print(f"❌ Erro ao atualizar robô: {response.json()}")
        return False
    
    data = response.json()
    print(f"✅ Robô atualizado com sucesso!")
    print(f"   Nome: {data['robo']['nome']}")
    print(f"   Nova versão: {data['robo']['versao']}")
    print(f"   Data de atualização: {data['robo']['data_atualizacao']}")
    print("\n📧 Notificações automáticas foram enviadas para todos os assinantes!")
    
    return True


def criar_robo_exemplo(token):
    """Cria um robô de exemplo para demonstração"""
    print("\n➕ Criando robô de exemplo...")
    
    # Criar arquivo temporário de exemplo
    import tempfile
    with tempfile.NamedTemporaryFile(mode='w', suffix='.ex4', delete=False) as f:
        f.write("// Arquivo de exemplo do robô\n")
        arquivo_temp = f.name
    
    try:
        with open(arquivo_temp, 'rb') as f:
            response = requests.post(
                f'{BASE_URL}/api/robos',
                headers={'Authorization': f'Bearer {token}'},
                files={'arquivo': ('robo_exemplo.ex4', f, 'application/octet-stream')},
                data={
                    'nome': 'Robô Exemplo',
                    'descricao': 'Robô de exemplo para demonstração do sistema',
                    'versao': '1.0.0',
                    'video_url': 'https://www.youtube.com/watch?v=exemplo'
                }
            )
        
        if response.status_code != 201:
            print(f"❌ Erro ao criar robô: {response.json()}")
            return None
        
        data = response.json()
        print(f"✅ Robô criado com sucesso!")
        print(f"   ID: {data['robo']['id']}")
        print(f"   Nome: {data['robo']['nome']}")
        print(f"   Versão: {data['robo']['versao']}")
        
        return data['robo']
    
    finally:
        import os
        os.unlink(arquivo_temp)


def main():
    """Função principal"""
    print("=" * 60)
    print("Sistema de Atualização de Robôs com Notificações Automáticas")
    print("=" * 60)
    
    # 1. Fazer login
    token = fazer_login_admin()
    
    # 2. Listar robôs existentes
    robos = listar_robos(token)
    
    # 3. Se não houver robôs, criar um de exemplo
    if not robos:
        print("\n⚠️  Nenhum robô encontrado. Criando robô de exemplo...")
        robo = criar_robo_exemplo(token)
        if not robo:
            print("❌ Não foi possível criar robô de exemplo.")
            return
        robo_id = robo['id']
        versao_atual = robo['versao']
    else:
        # Usar o primeiro robô da lista
        robo_id = robos[0]['id']
        versao_atual = robos[0]['versao']
    
    # 4. Atualizar versão do robô
    print(f"\n📝 Versão atual: {versao_atual}")
    
    # Incrementar versão (exemplo: 1.0.0 -> 1.0.1)
    partes = versao_atual.split('.')
    if len(partes) == 3:
        partes[2] = str(int(partes[2]) + 1)
        nova_versao = '.'.join(partes)
    else:
        nova_versao = versao_atual + '.1'
    
    sucesso = atualizar_versao_robo(token, robo_id, nova_versao)
    
    if sucesso:
        print("\n" + "=" * 60)
        print("✅ PROCESSO CONCLUÍDO COM SUCESSO!")
        print("=" * 60)
        print("\nO que aconteceu:")
        print("1. ✅ Robô foi atualizado para a nova versão")
        print("2. ✅ Notificações foram criadas automaticamente")
        print("3. ✅ Usuários verão badge 'Nova versão' no painel")
        print("4. ✅ Usuários receberão notificação ao fazer login")
        print("\nPróximos passos:")
        print("- Acesse o painel como usuário para ver as notificações")
        print("- Faça download da nova versão do robô")
    else:
        print("\n❌ Erro ao atualizar robô.")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Operação cancelada pelo usuário.")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Erro inesperado: {e}")
        sys.exit(1)

