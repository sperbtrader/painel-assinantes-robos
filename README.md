'''
# Painel de Assinantes para Robôs de Trading

Este é um sistema web completo para gerenciar o acesso de assinantes aos seus robôs de trading. Ele fornece um painel seguro onde cada usuário pode baixar os robôs que contratou, assistir a vídeos de instalação e receber notificações automáticas sobre atualizações.

![Exemplo do Painel](https://i.imgur.com/link-para-screenshot.png) <!-- Adicionar um screenshot real aqui -->

## ✨ Funcionalidades

- **Autenticação Segura**: Sistema de registro e login com senhas criptografadas e tokens JWT.
- **Painel Individual**: Cada usuário tem acesso a um painel que lista apenas os robôs que ele contratou.
- **Download Controlado**: O download dos arquivos dos robôs é liberado apenas para usuários com assinatura ativa.
- **Vídeos de Instalação**: Link direto para vídeos de instalação para cada robô.
- **Notificações Automáticas**: Quando uma nova versão de um robô é cadastrada, todos os assinantes recebem uma notificação no painel.
- **Painel de Administração (Integrado)**: Usuários marcados como `admin` podem gerenciar robôs, usuários e assinaturas diretamente pela API.
- **Interface Moderna**: Frontend reativo e amigável construído com React e TailwindCSS.

## 🚀 Tecnologias Utilizadas

| Componente | Tecnologia | Descrição |
| :--- | :--- | :--- |
| **Backend** | Python, Flask, SQLAlchemy | API RESTful para toda a lógica de negócio e acesso ao banco de dados. |
| **Frontend** | React, Vite, TailwindCSS | Interface de usuário moderna, rápida e responsiva. |
| **Banco de Dados** | SQLite | Banco de dados leve e baseado em arquivo, ideal para deploy simplificado. |
| **Autenticação** | JWT (JSON Web Tokens) | Padrão para criação de tokens de acesso que permitem autenticação segura. |
| **Segurança** | Bcrypt, Werkzeug | Criptografia de senhas e proteção contra upload de arquivos maliciosos. |

## ⚙️ Instalação e Execução

Siga os passos abaixo para configurar e executar o projeto em um ambiente de desenvolvimento.

### Pré-requisitos

- Python 3.9+
- Node.js 18+ e pnpm

### 1. Configuração do Backend (Flask)

```bash
# 1. Navegue até a pasta do projeto
cd /home/ubuntu/painel_assinantes

# 2. Ative o ambiente virtual do Python
# (O template já cria um, mas se não, crie com: python -m venv venv)
source venv/bin/activate

# 3. Instale as dependências do Python
pip install -r requirements.txt

# 4. Inicie o servidor backend
# O servidor estará rodando em http://localhost:5000
python src/main.py
```

Ao iniciar o backend pela primeira vez, um usuário **administrador** padrão será criado com as seguintes credenciais:
- **Email**: `admin@painel.com`
- **Senha**: `admin123`

### 2. Configuração do Frontend (React)

O frontend já vem "compilado" na pasta `src/static`. O servidor Flask é configurado para servi-lo automaticamente. Para desenvolvimento, você pode rodar o servidor do Vite separadamente.

```bash
# Abra um novo terminal

# 1. Navegue até a pasta do frontend
cd /home/ubuntu/painel_assinantes/src/painel-frontend

# 2. Instale as dependências do Node.js
pnpm install

# 3. Inicie o servidor de desenvolvimento do Vite
# O frontend estará acessível em http://localhost:5173
pnpm run dev
```

**Importante**: Quando o frontend está rodando em modo de desenvolvimento (`pnpm run dev`), ele fará requisições para a API no backend (`http://localhost:5000`). Portanto, o backend precisa estar rodando simultaneamente.

## 👨‍💻 Uso do Sistema

### Como Administrador

O administrador gerencia o sistema através de requisições à API (usando ferramentas como Insomnia, Postman ou scripts). Abaixo estão os principais endpoints:

| Ação | Método | Endpoint | Exemplo de Body |
| :--- | :--- | :--- | :--- |
| **Criar Robô** | `POST` | `/api/robos` | `FormData` com `nome`, `versao`, `arquivo`, etc. |
| **Atualizar Robô** | `PUT` | `/api/robos/{id}` | `FormData` com `versao`, `nome`, etc. |
| **Criar Assinatura** | `POST` | `/api/assinaturas` | `{"user_id": 1, "robo_id": 1}` |
| **Criar Usuário** | `POST` | `/api/auth/register` | `{"email": "...", "password": "...", "nome": "..."}` |

### Script de Atualização (Exemplo)

Para facilitar a demonstração do fluxo de atualização, utilize o script `exemplo_atualizar_robo.py`.

```bash
# Certifique-se de que o backend está rodando

# Execute o script
python exemplo_atualizar_robo.py
```

Este script irá:
1. Fazer login como admin.
2. Criar um robô de exemplo, se nenhum existir.
3. Atualizar a versão do robô.
4. O backend se encarregará de criar e enviar as notificações para os assinantes.

## 📦 Estrutura do Projeto

```
/painel_assinantes
├── venv/                     # Ambiente virtual do Python
├── src/
│   ├── database/
│   │   └── app.db            # Arquivo do banco de dados SQLite
│   ├── models/
│   │   └── models.py         # Modelos de dados (SQLAlchemy)
│   ├── painel-frontend/      # Código-fonte do frontend React
│   │   ├── dist/             # Build de produção do frontend
│   │   └── src/              # Componentes e lógica do React
│   ├── routes/
│   │   ├── auth.py           # Rotas de autenticação
│   │   ├── robos.py          # Rotas para robôs e assinaturas
│   │   └── notificacoes.py   # Rotas para notificações
│   ├── static/                 # Arquivos estáticos servidos pelo Flask (build do React)
│   ├── main.py                 # Ponto de entrada do backend Flask
│   └── ...
├── exemplo_atualizar_robo.py # Script de exemplo para notificações
├── requirements.txt          # Dependências do Python
└── README.md                 # Esta documentação
```

## 📄 Licença

Este projeto é de código aberto. Sinta-se à vontade para usar, modificar e distribuir.
'''
