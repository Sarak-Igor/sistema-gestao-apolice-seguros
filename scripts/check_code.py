#!/usr/bin/env python3
"""
Script de Verificação de Código
Verifica formatação e qualidade do código para CI/CD
"""

import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path


class CodeChecker:
    """Verificador de código usando Black + Ruff"""

    def __init__(self):
        self.project_root = Path(__file__).parent.parent
        self.start_time = None
        self.results = {
            "black": {"status": "unknown", "files_checked": 0, "files_need_format": 0},
            "ruff": {"status": "unknown", "issues": 0, "files_with_issues": 0},
        }
        self.exit_code = 0

    def log(self, message: str, level: str = "INFO"):
        """Log com timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {level}: {message}")

    def run_command(self, command: list, description: str) -> tuple[bool, str, int]:
        """Executa comando e retorna (sucesso, output, return_code)"""
        try:
            self.log(f"Executando: {description}")
            result = subprocess.run(
                command,
                cwd=self.project_root,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )

            if result.returncode == 0:
                self.log(f"[OK] {description} - OK")
                return True, result.stdout, result.returncode
            else:
                self.log(f"[WARN] {description} - Problemas encontrados", "WARNING")
                return False, result.stderr, result.returncode

        except Exception as e:
            self.log(f"[ERRO] {description} - Exceção: {str(e)}", "ERROR")
            return False, str(e), 1

    def check_black_formatting(self) -> bool:
        """Verifica formatação com Black (sem modificar arquivos)"""
        self.log("[BLACK] Verificando formatação com Black...")

        command = ["python", "-m", "black", "--check", "--line-length", "120", "--target-version", "py38", "."]

        success, output, return_code = self.run_command(command, "Black verificação")

        # Analisar output do Black
        if return_code == 0:
            self.results["black"]["status"] = "ok"
            self.log("[OK] Black: Código está bem formatado")
        else:
            self.results["black"]["status"] = "needs_format"
            self.log("[WARN] Black: Código precisa de formatação", "WARNING")
            self.exit_code = 1

            # Contar arquivos que precisam de formatação
            lines = output.split("\n")
            for line in lines:
                if "would reformat" in line:
                    self.results["black"]["files_need_format"] += 1
                elif ".py" in line:
                    self.results["black"]["files_checked"] += 1

        return success

    def check_ruff_issues(self) -> bool:
        """Verifica problemas com Ruff"""
        self.log("[RUFF] Verificando problemas com Ruff...")

        command = ["python", "-m", "ruff", "check", "."]

        success, output, return_code = self.run_command(command, "Ruff verificação")

        # Analisar output do Ruff
        if return_code == 0:
            self.results["ruff"]["status"] = "ok"
            self.log("[OK] Ruff: Nenhum problema encontrado")
        else:
            self.results["ruff"]["status"] = "has_issues"
            self.log("[WARN] Ruff: Problemas encontrados", "WARNING")
            self.exit_code = 1

            # Contar problemas
            lines = output.split("\n")
            files_with_issues = set()

            for line in lines:
                if line.strip() and ":" in line and ".py" in line:
                    # Formato: arquivo.py:linha:coluna: código problema
                    parts = line.split(":")
                    if len(parts) >= 2:
                        files_with_issues.add(parts[0])
                        self.results["ruff"]["issues"] += 1

            self.results["ruff"]["files_with_issues"] = len(files_with_issues)

            # Mostrar problemas encontrados
            if output.strip():
                print("\n" + "=" * 60)
                print("PROBLEMAS ENCONTRADOS PELO RUFF:")
                print("=" * 60)
                print(output)
                print("=" * 60 + "\n")

        return success

    def check_all(self) -> bool:
        """Executa verificação completa"""
        self.start_time = time.time()
        self.log("[INICIO] Iniciando verificação de qualidade do código...")
        self.log(f"[INFO] Diretório do projeto: {self.project_root}")

        # 1. Verificar formatação Black
        black_ok = self.check_black_formatting()

        # 2. Verificar problemas Ruff
        ruff_ok = self.check_ruff_issues()

        # 3. Resumo final
        self.print_summary()

        return black_ok and ruff_ok

    def print_summary(self):
        """Imprime resumo da verificação"""
        elapsed = time.time() - self.start_time

        print("\n" + "=" * 60)
        print("RESUMO DA VERIFICAÇÃO")
        print("=" * 60)
        print(f"Tempo total: {elapsed:.2f} segundos")

        # Status Black
        black_status = self.results["black"]["status"]
        if black_status == "ok":
            print("Black: [OK] Código bem formatado")
        else:
            print(f"Black: [WARN] {self.results['black']['files_need_format']} arquivos precisam de formatação")

        # Status Ruff
        ruff_status = self.results["ruff"]["status"]
        if ruff_status == "ok":
            print("Ruff: [OK] Nenhum problema encontrado")
        else:
            print(
                f"Ruff: [WARN] {self.results['ruff']['issues']} problemas em {self.results['ruff']['files_with_issues']} arquivos"
            )

        # Status geral
        if self.exit_code == 0:
            print("[SUCESSO] VERIFICAÇÃO APROVADA - Código está em conformidade!")
        else:
            print("[ERRO] VERIFICAÇÃO FALHOU - Corrija os problemas antes de fazer commit")
            print("[INFO] Execute 'python scripts/format_code.py' para correções automáticas")

        print("=" * 60)

    def get_exit_code(self) -> int:
        """Retorna código de saída apropriado para CI/CD"""
        return self.exit_code


def main():
    """Função principal"""
    checker = CodeChecker()

    try:
        checker.check_all()
        exit_code = checker.get_exit_code()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        checker.log("[ERRO] Verificação interrompida pelo usuário", "ERROR")
        sys.exit(1)
    except Exception as e:
        checker.log(f"[ERRO] Erro inesperado: {str(e)}", "ERROR")
        sys.exit(1)


if __name__ == "__main__":
    main()
