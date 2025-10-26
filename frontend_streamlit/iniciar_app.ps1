# Script PowerShell para iniciar a aplicação Streamlit
# Sistema de Gerenciamento de Apólices v2.0.0

Write-Host "========================================" -ForegroundColor Cyan
Write-Host " Sistema de Gerenciamento de Apólices" -ForegroundColor Yellow
Write-Host " Frontend Streamlit v2.0.0" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Verificar Python
Write-Host "[1/4] Verificando Python..." -ForegroundColor Green
try {
    $pythonVersion = python --version 2>&1
    Write-Host "Python encontrado: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "ERRO: Python não encontrado!" -ForegroundColor Red
    Write-Host "Instale o Python e tente novamente." -ForegroundColor Red
    Read-Host "Pressione Enter para sair"
    exit 1
}

# Verificar Streamlit
Write-Host "[2/4] Verificando Streamlit..." -ForegroundColor Green
try {
    $streamlitVersion = python -c "import streamlit; print('Streamlit versão:', streamlit.__version__)" 2>&1
    Write-Host $streamlitVersion -ForegroundColor Green
} catch {
    Write-Host "ERRO: Streamlit não encontrado!" -ForegroundColor Red
    Write-Host "Instalando Streamlit..." -ForegroundColor Yellow
    pip install streamlit
}

# Verificar dependências
Write-Host "[3/4] Verificando dependências..." -ForegroundColor Green
try {
    python -c "import pandas, plotly, mysql.connector, pymongo; print('Dependências OK')" 2>&1
    Write-Host "Dependências verificadas com sucesso!" -ForegroundColor Green
} catch {
    Write-Host "AVISO: Algumas dependências podem estar faltando" -ForegroundColor Yellow
    Write-Host "Execute: pip install -r requirements.txt" -ForegroundColor Yellow
}

# Iniciar aplicação
Write-Host "[4/4] Iniciando aplicação..." -ForegroundColor Green
Write-Host ""
Write-Host "A aplicação será aberta em: http://localhost:8501" -ForegroundColor Cyan
Write-Host "Pressione Ctrl+C para parar" -ForegroundColor Cyan
Write-Host ""

try {
    python -m streamlit run app.py --server.port=8501 --server.address=localhost --browser.gatherUsageStats=false
} catch {
    Write-Host "Erro ao iniciar a aplicação!" -ForegroundColor Red
    Write-Host "Verifique se todas as dependências estão instaladas." -ForegroundColor Red
}

Read-Host "Pressione Enter para sair"
