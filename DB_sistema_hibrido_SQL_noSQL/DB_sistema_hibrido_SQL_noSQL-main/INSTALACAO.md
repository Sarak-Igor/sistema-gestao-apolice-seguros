# 🚀 GUIA DE INSTALAÇÃO - SISTEMA HÍBRIDO DE SEGUROS

## 📋 PRÉ-REQUISITOS

### **Sistema Operacional**
- Windows 10/11, macOS 10.15+, ou Linux Ubuntu 18.04+
- Mínimo 4GB RAM
- 2GB espaço em disco

### **Software Necessário**
1. **Python 3.8+** - [Download](https://www.python.org/downloads/)
2. **MySQL 8.0+** - [Download](https://dev.mysql.com/downloads/)
3. **MongoDB 5.0+** - [Download](https://www.mongodb.com/try/download/community)
4. **Git** - [Download](https://git-scm.com/downloads)

---

## 🔧 INSTALAÇÃO PASSO A PASSO

### **ETAPA 1: CLONAR O REPOSITÓRIO**
```bash
git clone https://github.com/[seu-usuario]/sistema-hibrido-seguros.git
cd sistema-hibrido-seguros
```

### **ETAPA 2: CONFIGURAR AMBIENTE PYTHON**
```bash
# Criar ambiente virtual
python -m venv venv

# Ativar ambiente virtual
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Instalar dependências
pip install -r 05_configuracao/requirements.txt
```

### **ETAPA 3: CONFIGURAR MYSQL**
1. **Instalar MySQL Server**
2. **Criar banco de dados:**
```sql
CREATE DATABASE sistema_seguros;
CREATE USER 'seguros_user'@'localhost' IDENTIFIED BY 'seguros123';
GRANT ALL PRIVILEGES ON sistema_seguros.* TO 'seguros_user'@'localhost';
FLUSH PRIVILEGES;
```

3. **Executar scripts SQL em ordem:**
```bash
# Conectar ao MySQL e executar:
mysql -u seguros_user -p sistema_seguros < 01_sql_database/Banco\ Challenge.sql
mysql -u seguros_user -p sistema_seguros < 01_sql_database/01_estrutura_dados_melhorias.sql
mysql -u seguros_user -p sistema_seguros < 01_sql_database/02_procedures_operacoes_criticas.sql
mysql -u seguros_user -p sistema_seguros < 01_sql_database/03_views_relatorios_consolidados.sql
mysql -u seguros_user -p sistema_seguros < 01_sql_database/04_indices_otimizacao_performance.sql
mysql -u seguros_user -p sistema_seguros < 01_sql_database/05_script_testes_validacao.sql
```

### **ETAPA 4: CONFIGURAR MONGODB**
1. **Instalar MongoDB Community Server**
2. **Iniciar serviço MongoDB:**
```bash
# Windows (como administrador):
net start MongoDB

# macOS (com Homebrew):
brew services start mongodb-community

# Linux:
sudo systemctl start mongod
```

3. **Verificar se MongoDB está rodando:**
```bash
mongosh --eval "db.adminCommand('ismaster')"
```

### **ETAPA 5: CONFIGURAR ARQUIVOS DE CONFIGURAÇÃO**

**Editar `05_configuracao/config_mysql.py`:**
```python
MYSQL_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'seguros_user',  # Usuário criado
    'password': 'seguros123',  # Senha definida
    'database': 'sistema_seguros',
    'charset': 'utf8mb4',
    'autocommit': True,
    'raise_on_warnings': True
}
```

**Editar `05_configuracao/config_mongodb.py`:**
```python
MONGODB_CONFIG = {
    'host': 'localhost',
    'port': 27017,
    'database': 'somposeguros_mongo',
    'username': '',  # Deixar vazio para desenvolvimento
    'password': '',  # Deixar vazio para desenvolvimento
    'auth_source': 'admin'
}
```

---

## 🧪 EXECUÇÃO E TESTES

### **ETAPA 6: EXECUTAR SISTEMA**

**1. Configurar MongoDB:**
```bash
python 02_nosql_database/01_script_mongodb_integracao.py
```

**2. Testar operações CRUD:**
```bash
python 02_nosql_database/02_operacoes_crud.py
```

**3. Testar consultas agregadas:**
```bash
python 02_nosql_database/03_consultas_agregadas.py
```

**4. Executar casos de teste:**
```bash
python 02_nosql_database/04_casos_teste_mongodb.py
```

**5. Testar integração híbrida:**
```bash
python 03_integracao_hibrida/01_consultas_hibridas.py
python 03_integracao_hibrida/02_sincronizacao_dados.py
python 03_integracao_hibrida/03_relatorios_combinados.py
```

**6. Executar testes de integração:**
```bash
python 03_integracao_hibrida/04_casos_teste_integracao.py
```

---

## 🔍 VERIFICAÇÃO DA INSTALAÇÃO

### **Testar Conexões:**
```bash
# Testar MySQL
python 04_scripts_utilitarios/teste_conexao_mysql.py

# Testar MongoDB
python 04_scripts_utilitarios/teste_conexao_mongodb.py

# Verificar dados
python 04_scripts_utilitarios/verificador_dados.py
```

### **Explorar MongoDB:**
```bash
python 04_scripts_utilitarios/explorador_mongodb.py
```

---

## 🚨 SOLUÇÃO DE PROBLEMAS

### **Erro de Conexão MySQL:**
- Verificar se MySQL está rodando: `net start mysql` (Windows)
- Verificar credenciais em `config_mysql.py`
- Verificar se banco `sistema_seguros` existe

### **Erro de Conexão MongoDB:**
- Verificar se MongoDB está rodando: `mongosh`
- Verificar porta 27017 disponível
- Verificar configurações em `config_mongodb.py`

### **Erro de Dependências Python:**
```bash
pip install --upgrade pip
pip install -r 05_configuracao/requirements.txt --force-reinstall
```

### **Erro de Permissões:**
- Executar terminal como administrador (Windows)
- Verificar permissões de escrita na pasta do projeto

---

## 📊 ESTRUTURA FINAL ESPERADA

```
sistema-hibrido-seguros/
├── 01_sql_database/          # Scripts MySQL
├── 02_nosql_database/        # Scripts MongoDB
├── 03_integracao_hibrida/    # Integração SQL + NoSQL
├── 04_scripts_utilitarios/   # Utilitários
├── 05_configuracao/          # Configurações
├── 06_dados_exemplo/         # Dados gerados
├── Readme.md                 # Documentação principal
├── INSTALACAO.md            # Este guia
├── integrantes.txt          # Identificação do grupo
└── requirements.txt          # Dependências Python
```

---

## ✅ VERIFICAÇÃO FINAL

Após seguir todos os passos, você deve conseguir:

1. ✅ **MySQL** rodando com banco `sistema_seguros` populado
2. ✅ **MongoDB** rodando com coleções `somposeguros_mongo`
3. ✅ **Python** executando todos os scripts sem erros
4. ✅ **Integração híbrida** funcionando entre SQL e NoSQL
5. ✅ **Testes** passando com sucesso

---

## 📞 SUPORTE

Em caso de problemas:
1. Verificar logs de erro nos scripts
2. Confirmar se todos os serviços estão rodando
3. Verificar configurações de conexão
4. Consultar documentação no `Readme.md`

**Status:** ✅ Projeto totalmente recriável e portável
