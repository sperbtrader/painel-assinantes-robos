# Instruções de Instalação - Painel de Assinantes

Este documento explica como instalar e configurar o sistema em um servidor novo.

## 📋 Requisitos do Sistema

- **Sistema Operacional**: Linux (Ubuntu 20.04+ recomendado) ou macOS
- **Python**: 3.9 ou superior
- **Node.js**: 18.0 ou superior
- **pnpm**: Gerenciador de pacotes Node.js
- **Espaço em disco**: Mínimo 500MB

## 🔧 Instalação Passo a Passo

### 1. Descompactar o Projeto

```bash
# Extrair o arquivo
tar -xzf painel_assinantes.tar.gz

# Entrar na pasta
cd painel_assinantes
```

### 2. Configurar o Backend (Python/Flask)

```bash
# Criar ambiente virtual Python
python3 -m venv venv

# Ativar o ambiente virtual
source venv/bin/activate  # No Windows: venv\Scripts\activate

# Instalar dependências
pip install -r requirements.txt
```

### 3. Configurar o Frontend (React)

```bash
# Entrar na pasta do frontend
cd src/painel-frontend

# Instalar pnpm (se não tiver)
npm install -g pnpm

# Instalar dependências
pnpm install

# Fazer build de produção
pnpm run build

# Copiar build para pasta static do Flask
cd ../..
rm -rf src/static/*
cp -r src/painel-frontend/dist/* src/static/
```

### 4. Iniciar o Sistema

```bash
# Certifique-se de estar na pasta raiz do projeto
cd /caminho/para/painel_assinantes

# Ativar ambiente virtual (se não estiver ativo)
source venv/bin/activate

# Iniciar servidor
python src/main.py
```

O sistema estará disponível em: **http://localhost:5000**

## 🌐 Deploy em Produção

### Opção 1: Usando Gunicorn (Recomendado)

```bash
# Instalar Gunicorn
pip install gunicorn

# Iniciar com Gunicorn
cd src
gunicorn -w 4 -b 0.0.0.0:5000 main:app
```

### Opção 2: Usando Nginx como Proxy Reverso

```nginx
# Configuração do Nginx (/etc/nginx/sites-available/painel)
server {
    listen 80;
    server_name seu-dominio.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    location /static {
        alias /caminho/para/painel_assinantes/src/static;
    }
}
```

```bash
# Ativar configuração
sudo ln -s /etc/nginx/sites-available/painel /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### Opção 3: Usando Systemd (Serviço Linux)

Crie um arquivo de serviço em `/etc/systemd/system/painel.service`:

```ini
[Unit]
Description=Painel de Assinantes
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/painel_assinantes/src
Environment="PATH=/home/ubuntu/painel_assinantes/venv/bin"
ExecStart=/home/ubuntu/painel_assinantes/venv/bin/gunicorn -w 4 -b 0.0.0.0:5000 main:app

[Install]
WantedBy=multi-user.target
```

```bash
# Iniciar serviço
sudo systemctl daemon-reload
sudo systemctl start painel
sudo systemctl enable painel
sudo systemctl status painel
```

## 🔐 Configurações de Segurança

### 1. Alterar Chaves Secretas

Edite o arquivo `src/main.py`:

```python
# ALTERE ESTAS CHAVES EM PRODUÇÃO!
app.config['SECRET_KEY'] = 'sua-chave-secreta-super-forte-aqui'
app.config['JWT_SECRET_KEY'] = 'sua-chave-jwt-super-forte-aqui'
```

### 2. Alterar Senha do Admin

```bash
# Acesse o Python shell
python

>>> from src.models.models import db, User
>>> from src.main import app
>>> with app.app_context():
...     admin = User.query.filter_by(email='admin@painel.com').first()
...     admin.set_password('nova_senha_forte_123')
...     db.session.commit()
...     print("Senha alterada!")
```

### 3. Configurar HTTPS

Use **Let's Encrypt** com Certbot:

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d seu-dominio.com
```

## 🗄️ Migração para PostgreSQL (Opcional)

Para ambientes de produção, recomenda-se usar PostgreSQL:

```bash
# Instalar dependências
pip install psycopg2-binary

# Editar src/main.py
# Substituir:
# app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{...}"
# Por:
# app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://usuario:senha@localhost/painel_db'
```

## 📊 Backup do Banco de Dados

### SQLite (Padrão)

```bash
# Fazer backup
cp src/database/app.db src/database/app.db.backup

# Restaurar backup
cp src/database/app.db.backup src/database/app.db
```

### PostgreSQL

```bash
# Fazer backup
pg_dump painel_db > backup.sql

# Restaurar backup
psql painel_db < backup.sql
```

## 🧪 Testar a Instalação

```bash
# 1. Verificar se o servidor está rodando
curl http://localhost:5000

# 2. Testar login do admin
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@painel.com","password":"admin123"}'

# 3. Verificar logs
tail -f /var/log/painel.log  # Se configurado com systemd
```

## 📝 Checklist de Instalação

- [ ] Python 3.9+ instalado
- [ ] Ambiente virtual criado e ativado
- [ ] Dependências Python instaladas
- [ ] Node.js e pnpm instalados
- [ ] Frontend compilado e copiado para `src/static/`
- [ ] Servidor Flask iniciado com sucesso
- [ ] Usuário admin criado automaticamente
- [ ] Acesso ao painel via navegador funcionando
- [ ] Chaves secretas alteradas (produção)
- [ ] Senha do admin alterada (produção)
- [ ] HTTPS configurado (produção)
- [ ] Backup configurado (produção)

## 🆘 Solução de Problemas

**Erro: "No module named 'flask'"**
- Certifique-se de que o ambiente virtual está ativado
- Execute: `pip install -r requirements.txt`

**Erro: "Address already in use"**
- A porta 5000 já está em uso
- Altere a porta em `src/main.py`: `app.run(port=8000)`

**Erro: "Database is locked"**
- SQLite não suporta muitas conexões simultâneas
- Considere migrar para PostgreSQL

**Frontend não carrega**
- Verifique se o build foi copiado para `src/static/`
- Execute: `cp -r src/painel-frontend/dist/* src/static/`

---

Para mais informações, consulte o **README.md** e o **GUIA_RAPIDO.md**.

