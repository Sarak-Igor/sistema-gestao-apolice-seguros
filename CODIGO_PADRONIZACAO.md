# Padronização de Código - Black + Ruff

Este documento descreve a padronização de código implementada no projeto usando **Black** (formatador) e **Ruff** (linter ultrarrápido).

## 🎯 Objetivo

Garantir consistência, qualidade e legibilidade do código Python em todo o projeto através de ferramentas automatizadas de formatação e análise estática.

## 🛠️ Ferramentas Utilizadas

### Black (Formatador)
- **Versão**: 25.9.0+
- **Função**: Formatação automática de código Python
- **Configuração**: Linha máxima de 120 caracteres, Python 3.8+

### Ruff (Linter)
- **Versão**: 0.14.2+
- **Função**: Análise estática ultrarrápida (10-100x mais rápido que Flake8/Pylint)
- **Recursos**: Detecta erros, warnings, organiza imports, sugere melhorias

## 📁 Arquivos de Configuração

### `pyproject.toml`
Configuração centralizada das ferramentas:

```toml
[tool.black]
line-length = 120
target-version = ['py38']

[tool.ruff]
target-version = "py38"
line-length = 120

[tool.ruff.lint]
select = ["E", "W", "F", "I", "N", "UP", "B", "C4", "SIM"]
ignore = ["E501", "B008", "B006", "C901"]
```

## 🚀 Scripts Disponíveis

### 1. Formatação Automática
```bash
python scripts/format_code.py
```
- Aplica Black em todos os arquivos Python
- Executa Ruff com auto-fix
- Mostra resumo das alterações

### 2. Verificação (CI/CD)
```bash
python scripts/check_code.py
```
- Verifica formatação sem modificar arquivos
- Executa análise Ruff
- Retorna exit code apropriado para CI/CD

## 📋 Comandos Manuais

### Formatar arquivo específico
```bash
python -m black --line-length 120 arquivo.py
```

### Verificar formatação
```bash
python -m black --check --line-length 120 .
```

### Linter com auto-fix
```bash
python -m ruff check --fix .
```

### Linter com correções avançadas
```bash
python -m ruff check --fix --unsafe-fixes .
```

### Verificar problemas
```bash
python -m ruff check .
```

## 🔧 Integração com Editores

### VSCode
Adicione ao `settings.json`:
```json
{
    "python.formatting.provider": "black",
    "python.linting.enabled": true,
    "python.linting.ruffEnabled": true,
    "python.linting.lintOnSave": true,
    "editor.formatOnSave": true
}
```

### PyCharm
1. **Black**: File → Settings → Tools → External Tools
   - Program: `python`
   - Arguments: `-m black --line-length 120 $FilePath$`
2. **Ruff**: Instale o plugin Ruff

## 📊 Status Atual

### ✅ Concluído
- [x] Configuração Black + Ruff
- [x] Scripts de formatação e verificação
- [x] Formatação aplicada em todo o projeto
- [x] 99 problemas corrigidos automaticamente
- [x] Testes validados (109/109 passando)

### ⚠️ Pendente (14 problemas restantes)
- Imports não utilizados em alguns arquivos
- Uso de `except:` sem especificar exceção
- Algumas simplificações de código

## 🎨 Padrões Aplicados

### Formatação
- **Linha máxima**: 120 caracteres
- **Aspas**: Duplas (")
- **Indentação**: 4 espaços
- **Quebras de linha**: Automáticas

### Linting
- **PEP 8**: Conformidade com guia de estilo Python
- **Imports**: Organizados automaticamente (stdlib → third-party → local)
- **Nomenclatura**: Convenções Python (snake_case, PascalCase)
- **Simplificações**: Sugestões de código mais limpo

## 🔍 Regras Ignoradas

- `E501`: Linha muito longa (gerenciada pelo Black)
- `B008`: Funções em argumentos padrão
- `B006`: Estruturas mutáveis em argumentos padrão
- `C901`: Complexidade excessiva (casos específicos)

## 📈 Benefícios Alcançados

1. **Consistência**: Código uniforme em todo o projeto
2. **Qualidade**: Detecção automática de problemas
3. **Produtividade**: Formatação automática
4. **Manutenibilidade**: Código mais legível
5. **Performance**: Ruff é extremamente rápido
6. **CI/CD**: Integração pronta para pipelines

## 🚨 Problemas Conhecidos

### Arquivos com problemas restantes:
- `DB_sistema_hibrido_SQL_noSQL/.../02_sincronizacao_dados.py`
- `DB_sistema_hibrido_SQL_noSQL/.../instalar.py`
- `frontend_streamlit/components/forms.py`
- `frontend_streamlit/pages/02_clientes.py`
- `frontend_streamlit/run.py`
- `popular_bancos/limpar_dados.py`
- `tests/test_database_hibrido.py`

### Tipos de problemas:
- `F401`: Imports não utilizados
- `E722`: `except:` sem especificar exceção
- `SIM102`: `if` aninhados que podem ser combinados
- `SIM117`: `with` aninhados que podem ser combinados

## 🔄 Workflow Recomendado

1. **Antes de fazer commit**:
   ```bash
   python scripts/format_code.py
   python scripts/check_code.py
   ```

2. **Durante desenvolvimento**:
   - Configure seu editor para formatação automática
   - Execute `python -m ruff check .` periodicamente

3. **Em CI/CD**:
   ```bash
   python scripts/check_code.py
   ```

## 📚 Recursos Adicionais

- [Black Documentation](https://black.readthedocs.io/)
- [Ruff Documentation](https://docs.astral.sh/ruff/)
- [PEP 8 Style Guide](https://pep8.org/)
- [Python Code Quality](https://realpython.com/python-code-quality/)

---

**Última atualização**: $(date)
**Versão das ferramentas**: Black 25.9.0, Ruff 0.14.2
