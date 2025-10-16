# Guia Rápido - Painel de Assinantes

Este guia apresenta os passos essenciais para começar a usar o sistema.

## 🚀 Início Rápido

### 1. Iniciar o Sistema

```bash
# Entre na pasta do projeto
cd /home/ubuntu/painel_assinantes

# Ative o ambiente virtual
source venv/bin/activate

# Inicie o servidor
python src/main.py
```

O sistema estará disponível em: **http://localhost:5000**

### 2. Primeiro Acesso

Ao iniciar pela primeira vez, um usuário administrador é criado automaticamente:

- **Email**: `admin@painel.com`
- **Senha**: `admin123`

⚠️ **Importante**: Altere essa senha em produção!

### 3. Criar um Robô

Use a API para criar um novo robô (com Postman, Insomnia ou curl):

```bash
# 1. Faça login e obtenha o token
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@painel.com","password":"admin123"}'

# 2. Crie um robô (substitua {TOKEN} pelo token recebido)
curl -X POST http://localhost:5000/api/robos \
  -H "Authorization: Bearer {TOKEN}" \
  -F "nome=Meu Robô EA" \
  -F "descricao=Robô de trading automatizado" \
  -F "versao=1.0.0" \
  -F "video_url=https://youtube.com/watch?v=exemplo" \
  -F "arquivo=@/caminho/para/robo.ex4"
```

### 4. Criar um Usuário e Assinatura

```bash
# 1. Criar usuário
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "usuario@exemplo.com",
    "password": "senha123",
    "nome": "João Silva"
  }'

# 2. Criar assinatura (vincular usuário ao robô)
curl -X POST http://localhost:5000/api/assinaturas \
  -H "Authorization: Bearer {TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 2,
    "robo_id": 1
  }'
```

### 5. Atualizar Robô e Notificar Usuários

Quando você atualiza a versão de um robô, **todos os assinantes são notificados automaticamente**:

```bash
# Atualizar versão do robô
curl -X PUT http://localhost:5000/api/robos/1 \
  -H "Authorization: Bearer {TOKEN}" \
  -F "versao=1.1.0"
```

Ou use o script de exemplo:

```bash
python exemplo_atualizar_robo.py
```

## 📱 Usando o Painel Web

### Como Usuário

1. Acesse **http://localhost:5000**
2. Faça login com suas credenciais
3. Veja seus robôs contratados
4. Clique em **"Baixar Robô"** para fazer download
5. Clique em **"Vídeo de Instalação"** para assistir ao tutorial
6. Verifique o ícone de **"Notificações"** para ver atualizações

### Como Administrador

O administrador usa a mesma interface, mas tem acesso à API para:
- Criar e atualizar robôs
- Gerenciar usuários
- Criar assinaturas
- Enviar notificações

## 🔑 Endpoints da API

| Endpoint | Método | Descrição | Requer Auth |
|:---------|:-------|:----------|:------------|
| `/api/auth/register` | POST | Registrar novo usuário | ❌ |
| `/api/auth/login` | POST | Fazer login | ❌ |
| `/api/auth/me` | GET | Dados do usuário atual | ✅ |
| `/api/robos` | GET | Listar todos os robôs | ✅ |
| `/api/robos/meus` | GET | Listar robôs contratados | ✅ |
| `/api/robos/{id}/download` | GET | Baixar arquivo do robô | ✅ |
| `/api/robos` | POST | Criar robô (admin) | ✅ Admin |
| `/api/robos/{id}` | PUT | Atualizar robô (admin) | ✅ Admin |
| `/api/assinaturas` | POST | Criar assinatura (admin) | ✅ Admin |
| `/api/notificacoes` | GET | Listar notificações | ✅ |
| `/api/notificacoes/nao-lidas` | GET | Notificações não lidas | ✅ |
| `/api/notificacoes/{id}/marcar-lida` | PUT | Marcar como lida | ✅ |
| `/api/notificacoes/marcar-todas-lidas` | PUT | Marcar todas como lidas | ✅ |

## 📂 Estrutura de Arquivos

```
painel_assinantes/
├── src/
│   ├── database/app.db          # Banco de dados SQLite
│   ├── uploads/robos/           # Arquivos dos robôs (.ex4, .ex5, etc)
│   ├── static/                  # Frontend React (build)
│   └── main.py                  # Servidor Flask
├── exemplo_atualizar_robo.py    # Script de demonstração
└── README.md                    # Documentação completa
```

## 🎯 Fluxo Completo de Uso

1. **Admin cria um robô** → Upload do arquivo .ex4/.ex5 e informações
2. **Admin cria assinatura** → Vincula usuário ao robô
3. **Usuário recebe notificação** → "Bem-vindo ao Robô X!"
4. **Usuário faz login** → Vê o robô no painel
5. **Usuário baixa o robô** → Download seguro do arquivo
6. **Usuário assiste ao vídeo** → Tutorial de instalação
7. **Admin atualiza o robô** → Nova versão 1.1.0
8. **Sistema notifica automaticamente** → Todos os assinantes são avisados
9. **Usuário vê badge "Nova versão"** → Faz download da atualização

## ⚡ Dicas

- Use o script `exemplo_atualizar_robo.py` para testar o fluxo de notificações
- O banco de dados é criado automaticamente na primeira execução
- Arquivos dos robôs ficam em `src/uploads/robos/`
- Para produção, use um servidor WSGI como Gunicorn
- Considere usar PostgreSQL em vez de SQLite para ambientes de produção

## 🆘 Problemas Comuns

**Erro ao fazer upload de arquivo grande:**
- Aumente `MAX_CONTENT_LENGTH` no `src/main.py`

**Token expirado:**
- Faça login novamente para obter um novo token
- Tokens expiram em 7 dias por padrão

**Robô não aparece no painel do usuário:**
- Verifique se a assinatura foi criada corretamente
- Verifique se `ativo=True` tanto no robô quanto na assinatura

---

**Desenvolvido por**: Manus AI  
**Versão**: 1.0.0

