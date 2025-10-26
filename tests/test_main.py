"""
Testes para main.py
Testa a função main() e execução do CLI
"""

import os
import sys
from unittest.mock import Mock, patch

# Adicionar o diretório raiz ao path para importar main
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import main


class TestMain:
    """Testes para função main()"""

    def test_main_execution(self):
        """Testa execução da função main()"""
        with patch("cli_hibrido.CLIHibrido") as mock_cli:
            mock_cli_instance = Mock()
            mock_cli.return_value = mock_cli_instance
            mock_cli_instance.executar.return_value = None

            # Executar main() não deve gerar exceção
            main()

            # Verificar se CLIHibrido foi instanciado e executado
            mock_cli.assert_called_once()
            mock_cli_instance.executar.assert_called_once()

    def test_main_with_cli_exception(self):
        """Testa main() quando CLI gera exceção"""
        with patch("cli_hibrido.CLIHibrido") as mock_cli:
            mock_cli_instance = Mock()
            mock_cli.return_value = mock_cli_instance
            mock_cli_instance.executar.side_effect = Exception("CLI Error")

            # main() não propaga exceções, apenas as trata internamente
            main()

            # Verificar se CLIHibrido foi instanciado e executado
            mock_cli.assert_called_once()
            mock_cli_instance.executar.assert_called_once()

    def test_main_import_error(self):
        """Testa main() quando há erro de importação"""
        with patch("cli_hibrido.CLIHibrido", side_effect=ImportError("Module not found")):
            # main() não propaga exceções de importação, apenas as trata internamente
            main()

    def test_main_module_execution(self):
        """Testa execução do módulo main.py diretamente"""
        # Simular execução como __main__
        with patch("cli_hibrido.CLIHibrido") as mock_cli:
            mock_cli_instance = Mock()
            mock_cli.return_value = mock_cli_instance
            mock_cli_instance.executar.return_value = None

            # Simular execução do módulo
            with patch("main.__name__", "__main__"):
                # Importar e executar main
                import main

                main.main()

                mock_cli.assert_called_once()
                mock_cli_instance.executar.assert_called_once()
