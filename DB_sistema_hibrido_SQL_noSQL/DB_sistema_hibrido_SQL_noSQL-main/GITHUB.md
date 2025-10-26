# 🚀 GUIA GITHUB - SISTEMA HÍBRIDO DE SEGUROS

## 📋 PREPARAÇÃO PARA GITHUB

### **1. Estrutura do Repositório**
```
sistema-hibrido-seguros/
├── 01_sql_database/          # Scripts MySQL
├── 02_nosql_database/        # Scripts MongoDB  
├── 03_integracao_hibrida/    # Integração SQL + NoSQL
├── 04_scripts_utilitarios/   # Utilitários
├── 05_configuracao/          # Configurações
├── 06_dados_exemplo/         # Dados gerados (opcional)
├── Readme.md                 # Documentação principal
├── INSTALACAO.md            # Guia de instalação
├── GITHUB.md                # Este guia
├── integrantes.txt          # Identificação do grupo
├── requirements.txt          # Dependências Python
├── .gitignore               # Arquivos ignorados
├── instalar.py              # Instalador automático
├── setup.py                 # Script de setup
└── config_local.py.example  # Exemplo de configuração
```

### **2. Arquivos Incluídos no Git**
- ✅ Todos os scripts Python
- ✅ Scripts SQL
- ✅ Documentação (README, INSTALACAO.md)
- ✅ Arquivos de configuração
- ✅ Requirements.txt
- ✅ .gitignore
- ✅ integrantes.txt

### **3. Arquivos Ignorados pelo Git**
- ❌ `config_local.py` (contém credenciais)
- ❌ `logs/` (arquivos de log)
- ❌ `backups/` (backups de dados)
- ❌ `07_dados_exemplo/` (dados gerados)
- ❌ `__pycache__/` (cache Python)
- ❌ Arquivos temporários

---

## 🔧 CONFIGURAÇÃO INICIAL

### **1. Clonar Repositório**
```bash
git clone https://github.com/[seu-usuario]/sistema-hibrido-seguros.git
cd sistema-hibrido-seguros
```

### **2. Configurar Ambiente**
```bash
# Opção 1: Instalação automática
python instalar.py

# Opção 2: Setup manual
python setup.py
cp config_local.py.example config_local.py
# Edite config_local.py com suas credenciais
```

### **3. Instalar Dependências**
```bash
pip install -r 05_configuracao/requirements.txt
```

### **4. Configurar Bancos de Dados**
- **MySQL:** Configure usuário e senha em `config_local.py`
- **MongoDB:** Inicie o serviço MongoDB

### **5. Executar Sistema**
```bash
python inicializar.py
```

---

## 📊 VERIFICAÇÃO DE PORTABILIDADE

### **Teste de Portabilidade**
```bash
# 1. Verificar ambiente
python 04_scripts_utilitarios/verificar_ambiente.py

# 2. Executar testes
python 02_nosql_database/04_casos_teste_mongodb.py
python 03_integracao_hibrida/04_casos_teste_integracao.py

# 3. Verificar integração
python 03_integracao_hibrida/01_consultas_hibridas.py
```

### **Sistemas Testados**
- ✅ **Windows 10/11** - Python 3.8+
- ✅ **macOS 10.15+** - Python 3.8+
- ✅ **Linux Ubuntu 18.04+** - Python 3.8+

---

## 🛠️ SOLUÇÃO DE PROBLEMAS

### **Problemas Comuns**

#### **1. Erro de Dependências**
```bash
# Solução
pip install --upgrade pip
pip install -r 05_configuracao/requirements.txt --force-reinstall
```

#### **Erro de Conexão MySQL**
```bash
# Verificar se MySQL está rodando
# Windows: net start mysql
# Linux: sudo systemctl start mysql
# macOS: brew services start mysql
```

#### **Erro de Conexão MongoDB**
```bash
# Verificar se MongoDB está rodando
# Windows: net start MongoDB
# Linux: sudo systemctl start mongod
# macOS: brew services start mongodb-community
```

#### **Erro de Permissões**
```bash
# Windows: Executar como administrador
# Linux/macOS: Verificar permissões de escrita
chmod +x *.py
```

---

## 📋 CHECKLIST DE PORTABILIDADE

### **Antes de Enviar para GitHub**
- [ ] ✅ Todos os arquivos Python funcionam
- [ ] ✅ Dependências listadas em requirements.txt
- [ ] ✅ Configurações de exemplo fornecidas
- [ ] ✅ Documentação completa
- [ ] ✅ Scripts de instalação funcionais
- [ ] ✅ .gitignore configurado
- [ ] ✅ Testes passando
- [ ] ✅ Verificação de ambiente funcionando

### **Após Clonar do GitHub**
- [ ] ✅ Python 3.8+ instalado
- [ ] ✅ MySQL configurado e rodando
- [ ] ✅ MongoDB configurado e rodando
- [ ] ✅ Dependências instaladas
- [ ] ✅ Configurações locais criadas
- [ ] ✅ Scripts executando sem erro
- [ ] ✅ Testes passando
- [ ] ✅ Integração funcionando

---

## 🚀 COMANDOS RÁPIDOS

### **Instalação Completa**
```bash
git clone https://github.com/[usuario]/sistema-hibrido-seguros.git
cd sistema-hibrido-seguros
python instalar.py
python 04_scripts_utilitarios/verificar_ambiente.py
```

### **Configuração Manual**
```bash
python setup.py
cp config_local.py.example config_local.py
# Editar config_local.py
pip install -r 05_configuracao/requirements.txt
python inicializar.py
```

### **Teste Completo**
```bash
python 04_scripts_utilitarios/verificar_ambiente.py
python 02_nosql_database/04_casos_teste_mongodb.py
python 03_integracao_hibrida/04_casos_teste_integracao.py
```

---

## 📞 SUPORTE

### **Documentação**
- **README.md** - Documentação principal
- **INSTALACAO.md** - Guia de instalação detalhado
- **GITHUB.md** - Este guia de portabilidade

### **Scripts de Ajuda**
- **verificar_ambiente.py** - Verifica dependências
- **instalar.py** - Instalação automática
- **setup.py** - Configuração inicial

### **Arquivos de Configuração**
- **config_local.py.example** - Exemplo de configuração
- **requirements.txt** - Dependências Python
- **.gitignore** - Arquivos ignorados

---

## ✅ STATUS DE PORTABILIDADE

**🎉 PROJETO TOTALMENTE PORTÁVEL**

- ✅ **Estrutura organizada** e bem documentada
- ✅ **Dependências claras** e versionadas
- ✅ **Scripts de instalação** automatizados
- ✅ **Configurações flexíveis** por ambiente
- ✅ **Testes abrangentes** para validação
- ✅ **Documentação completa** para setup
- ✅ **Compatibilidade multiplataforma** testada

**O projeto pode ser recriado em qualquer computador seguindo as instruções!**
