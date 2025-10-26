#!/usr/bin/env python3
"""
Script de Formatação Automática de Código
Aplica Black + Ruff em todo o projeto Python
"""

import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path


class CodeFormatter:
    """Formatador de código usando Black + Ruff"""

    def __init__(self):
        self.project_root = Path(__file__).parent.parent
        self.start_time = None
        self.results = {"black": {"files": 0, "errors": 0}, "ruff": {"files": 0, "errors": 0, "fixes": 0}}

    def log(self, message: str, level: str = "INFO"):
        """Log com timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {level}: {message}")

    def run_command(self, command: list, description: str) -> tuple[bool, str]:
        """Executa comando e retorna (sucesso, output)"""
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
                self.log(f"[OK] {description} - Sucesso")
                return True, result.stdout
            else:
                self.log(f"[ERRO] {description} - Erro: {result.stderr}", "ERROR")
                return False, result.stderr

        except Exception as e:
            self.log(f"[ERRO] {description} - Exceção: {str(e)}", "ERROR")
            return False, str(e)

    def format_with_black(self) -> bool:
        """Aplica formatação com Black"""
        self.log("[BLACK] Iniciando formatação com Black...")

        # Comando Black para formatar todos os arquivos .py
        command = ["python", "-m", "black", "--line-length", "120", "--target-version", "py38", "."]

        success, output = self.run_command(command, "Black formatação")

        if success:
            # Contar arquivos processados (aproximação)
            lines = output.split("\n")
            for line in lines:
                if "reformatted" in line.lower():
                    self.results["black"]["files"] += 1
                elif "error" in line.lower():
                    self.results["black"]["errors"] += 1

        return success

    def fix_with_ruff(self) -> bool:
        """Aplica correções automáticas com Ruff"""
        self.log("[RUFF] Iniciando correções automáticas com Ruff...")

        # Comando Ruff para auto-fix
        command = ["python", "-m", "ruff", "check", "--fix", "."]

        success, output = self.run_command(command, "Ruff auto-fix")

        if success:
            # Contar arquivos e correções
            lines = output.split("\n")
            for line in lines:
                if "Fixed" in line:
                    self.results["ruff"]["fixes"] += 1
                elif "error" in line.lower():
                    self.results["ruff"]["errors"] += 1

        return success

    def check_ruff_issues(self) -> bool:
        """Verifica problemas restantes com Ruff"""
        self.log("[RUFF] Verificando problemas restantes com Ruff...")

        command = ["python", "-m", "ruff", "check", "."]

        success, output = self.run_command(command, "Ruff verificação")

        if not success and output.strip():
            self.log("[WARN] Problemas encontrados que precisam de correção manual:", "WARNING")
            print("\n" + "=" * 60)
            print(output)
            print("=" * 60 + "\n")
            return False

        return True

    def format_all(self) -> bool:
        """Executa formatação completa"""
        self.start_time = time.time()
        self.log("[INICIO] Iniciando formatação completa do código...")
        self.log(f"[INFO] Diretório do projeto: {self.project_root}")

        # 1. Formatar com Black
        if not self.format_with_black():
            self.log("[ERRO] Falha na formatação Black", "ERROR")
            return False

        # 2. Aplicar correções automáticas com Ruff
        if not self.fix_with_ruff():
            self.log("[ERRO] Falha nas correções Ruff", "ERROR")
            return False

        # 3. Verificar problemas restantes
        ruff_clean = self.check_ruff_issues()

        # 4. Resumo final
        self.print_summary(ruff_clean)

        return ruff_clean

    def print_summary(self, ruff_clean: bool):
        """Imprime resumo da formatação"""
        elapsed = time.time() - self.start_time

        print("\n" + "=" * 60)
        print("RESUMO DA FORMATAÇÃO")
        print("=" * 60)
        print(f"Tempo total: {elapsed:.2f} segundos")
        print(f"Black - Arquivos formatados: {self.results['black']['files']}")
        print(f"Ruff - Correções aplicadas: {self.results['ruff']['fixes']}")
        print(f"Erros Black: {self.results['black']['errors']}")
        print(f"Erros Ruff: {self.results['ruff']['errors']}")

        if ruff_clean:
            print("[SUCESSO] Código formatado com sucesso!")
            print("[INFO] Execute 'python scripts/check_code.py' para verificação final")
        else:
            print("[WARN] Formatação concluída, mas há problemas que precisam de correção manual")
            print("[INFO] Verifique os problemas listados acima")

        print("=" * 60)


def main():
    """Função principal"""
    formatter = CodeFormatter()

    try:
        success = formatter.format_all()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        formatter.log("[ERRO] Formatação interrompida pelo usuário", "ERROR")
        sys.exit(1)
    except Exception as e:
        formatter.log(f"[ERRO] Erro inesperado: {str(e)}", "ERROR")
        sys.exit(1)


if __name__ == "__main__":
    main()
