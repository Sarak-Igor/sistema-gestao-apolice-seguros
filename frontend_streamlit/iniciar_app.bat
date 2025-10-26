@echo off
echo ========================================
echo  Sistema de Gerenciamento de Apolicas
echo  Frontend Streamlit v2.0.0
echo ========================================
echo.

echo [1/4] Verificando Python...
python --version
if %errorlevel% neq 0 (
    echo ERRO: Python nao encontrado!
    echo Instale o Python e tente novamente.
    pause
    exit /b 1
)

echo [2/4] Verificando Streamlit...
python -c "import streamlit; print('Streamlit versao:', streamlit.__version__)"
if %errorlevel% neq 0 (
    echo ERRO: Streamlit nao encontrado!
    echo Instalando Streamlit...
    pip install streamlit
)

echo [3/4] Verificando dependencias...
python -c "import pandas, plotly, mysql.connector, pymongo; print('Dependencias OK')"
if %errorlevel% neq 0 (
    echo AVISO: Algumas dependencias podem estar faltando
    echo Execute: pip install -r requirements.txt
)

echo [4/4] Iniciando aplicacao...
echo.
echo A aplicacao sera aberta em: http://localhost:8501
echo Pressione Ctrl+C para parar
echo.

python -m streamlit run app.py --server.port=8501 --server.address=localhost --browser.gatherUsageStats=false

pause
