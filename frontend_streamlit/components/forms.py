"""
Componentes de Formulários Reutilizáveis
Funções para criar formulários com validação e máscaras
"""

import re
from datetime import date
from typing import Any, Dict, List

import streamlit as st
import validators


class FormComponents:
    """Componentes de formulários reutilizáveis"""

    @staticmethod
    def validate_cpf(cpf: str) -> bool:
        """
        Valida CPF brasileiro

        Args:
            cpf: CPF para validar

        Returns:
            True se CPF é válido
        """
        # Remove caracteres não numéricos
        cpf = re.sub(r"[^0-9]", "", cpf)

        # Verifica se tem 11 dígitos
        if len(cpf) != 11:
            return False

        # Verifica se todos os dígitos são iguais
        if cpf == cpf[0] * 11:
            return False

        # Calcula primeiro dígito verificador
        soma = sum(int(cpf[i]) * (10 - i) for i in range(9))
        resto = soma % 11
        digito1 = 0 if resto < 2 else 11 - resto

        # Calcula segundo dígito verificador
        soma = sum(int(cpf[i]) * (11 - i) for i in range(10))
        resto = soma % 11
        digito2 = 0 if resto < 2 else 11 - resto

        # Verifica se os dígitos calculados conferem
        return cpf[9] == str(digito1) and cpf[10] == str(digito2)

    @staticmethod
    def format_cpf(cpf: str) -> str:
        """
        Formata CPF com máscara

        Args:
            cpf: CPF sem formatação

        Returns:
            CPF formatado (xxx.xxx.xxx-xx)
        """
        cpf = re.sub(r"[^0-9]", "", cpf)
        if len(cpf) == 11:
            return f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}"
        return cpf

    @staticmethod
    def validate_email(email: str) -> bool:
        """
        Valida email

        Args:
            email: Email para validar

        Returns:
            True se email é válido
        """
        return validators.email(email)

    @staticmethod
    def validate_phone(phone: str) -> bool:
        """
        Valida telefone brasileiro

        Args:
            phone: Telefone para validar

        Returns:
            True se telefone é válido
        """
        phone = re.sub(r"[^0-9]", "", phone)
        return len(phone) >= 10 and len(phone) <= 11

    @staticmethod
    def format_phone(phone: str) -> str:
        """
        Formata telefone com máscara

        Args:
            phone: Telefone sem formatação

        Returns:
            Telefone formatado
        """
        phone = re.sub(r"[^0-9]", "", phone)
        if len(phone) == 11:
            return f"({phone[:2]}) {phone[2:7]}-{phone[7:]}"
        elif len(phone) == 10:
            return f"({phone[:2]}) {phone[2:6]}-{phone[6:]}"
        return phone

    @staticmethod
    def validate_cep(cep: str) -> bool:
        """
        Valida CEP brasileiro

        Args:
            cep: CEP para validar

        Returns:
            True se CEP é válido
        """
        cep = re.sub(r"[^0-9]", "", cep)
        return len(cep) == 8

    @staticmethod
    def format_cep(cep: str) -> str:
        """
        Formata CEP com máscara

        Args:
            cep: CEP sem formatação

        Returns:
            CEP formatado (xxxxx-xxx)
        """
        cep = re.sub(r"[^0-9]", "", cep)
        if len(cep) == 8:
            return f"{cep[:5]}-{cep[5:]}"
        return cep

    @staticmethod
    def create_text_input(
        label: str,
        key: str,
        placeholder: str = "",
        help_text: str = "",
        required: bool = False,
        max_chars: int = None,
        disabled: bool = False,
    ) -> str:
        """
        Cria campo de entrada de texto

        Args:
            label: Rótulo do campo
            key: Chave única
            placeholder: Texto placeholder
            help_text: Texto de ajuda
            required: Se é obrigatório
            max_chars: Máximo de caracteres
            disabled: Se está desabilitado

        Returns:
            Valor inserido
        """
        if required:
            label += " *"

        value = st.text_input(
            label=label, placeholder=placeholder, help=help_text, key=key, max_chars=max_chars, disabled=disabled
        )

        # Validação de campo obrigatório
        if required and not value:
            st.error(f"Campo '{label.replace(' *', '')}' é obrigatório")

        return value

    @staticmethod
    def create_cpf_input(label: str = "CPF", key: str = "cpf", required: bool = True) -> str:
        """
        Cria campo de entrada de CPF com validação

        Args:
            label: Rótulo do campo
            key: Chave única
            required: Se é obrigatório

        Returns:
            CPF inserido
        """
        if required:
            label += " *"

        cpf = st.text_input(
            label=label, placeholder="000.000.000-00", help="Digite o CPF com ou sem formatação", key=key
        )

        if cpf:
            # Formatar CPF
            cpf_formatted = FormComponents.format_cpf(cpf)
            if cpf_formatted != cpf:
                st.text(f"CPF formatado: {cpf_formatted}")

            # Validar CPF
            if not FormComponents.validate_cpf(cpf):
                st.error("CPF inválido")
            else:
                st.success("CPF válido")

        return cpf

    @staticmethod
    def create_email_input(label: str = "Email", key: str = "email", required: bool = True) -> str:
        """
        Cria campo de entrada de email com validação

        Args:
            label: Rótulo do campo
            key: Chave única
            required: Se é obrigatório

        Returns:
            Email inserido
        """
        if required:
            label += " *"

        email = st.text_input(label=label, placeholder="exemplo@email.com", help="Digite um email válido", key=key)

        if email:
            if not FormComponents.validate_email(email):
                st.error("Email inválido")
            else:
                st.success("Email válido")

        return email

    @staticmethod
    def create_phone_input(label: str = "Telefone", key: str = "telefone", required: bool = False) -> str:
        """
        Cria campo de entrada de telefone com validação

        Args:
            label: Rótulo do campo
            key: Chave única
            required: Se é obrigatório

        Returns:
            Telefone inserido
        """
        if required:
            label += " *"

        phone = st.text_input(
            label=label, placeholder="(11) 99999-9999", help="Digite o telefone com ou sem formatação", key=key
        )

        if phone:
            # Formatar telefone
            phone_formatted = FormComponents.format_phone(phone)
            if phone_formatted != phone:
                st.text(f"Telefone formatado: {phone_formatted}")

            # Validar telefone
            if not FormComponents.validate_phone(phone):
                st.error("Telefone inválido")
            else:
                st.success("Telefone válido")

        return phone

    @staticmethod
    def create_date_input(
        label: str = "Data", key: str = "data", required: bool = True, min_date: date = None, max_date: date = None
    ) -> date:
        """
        Cria campo de entrada de data

        Args:
            label: Rótulo do campo
            key: Chave única
            required: Se é obrigatório
            min_date: Data mínima
            max_date: Data máxima

        Returns:
            Data selecionada
        """
        if required:
            label += " *"

        return st.date_input(label=label, key=key, min_value=min_date, max_value=max_date)

    @staticmethod
    def create_selectbox(label: str, options: List[str], key: str, required: bool = True, help_text: str = "") -> str:
        """
        Cria campo de seleção

        Args:
            label: Rótulo do campo
            options: Lista de opções
            key: Chave única
            required: Se é obrigatório
            help_text: Texto de ajuda

        Returns:
            Opção selecionada
        """
        if required:
            label += " *"

        return st.selectbox(label=label, options=options, key=key, help=help_text)

    @staticmethod
    def create_multiselect(
        label: str, options: List[str], key: str, default: List[str] = None, help_text: str = ""
    ) -> List[str]:
        """
        Cria campo de seleção múltipla

        Args:
            label: Rótulo do campo
            options: Lista de opções
            key: Chave única
            default: Valores padrão
            help_text: Texto de ajuda

        Returns:
            Lista de opções selecionadas
        """
        return st.multiselect(label=label, options=options, default=default or [], key=key, help=help_text)

    @staticmethod
    def create_textarea(
        label: str, key: str, placeholder: str = "", help_text: str = "", required: bool = False, height: int = 100
    ) -> str:
        """
        Cria campo de texto longo

        Args:
            label: Rótulo do campo
            key: Chave única
            placeholder: Texto placeholder
            help_text: Texto de ajuda
            required: Se é obrigatório
            height: Altura do campo

        Returns:
            Texto inserido
        """
        if required:
            label += " *"

        return st.text_area(label=label, placeholder=placeholder, help=help_text, key=key, height=height)

    @staticmethod
    def create_number_input(
        label: str,
        key: str,
        min_value: float = None,
        max_value: float = None,
        step: float = 1.0,
        format: str = None,
        required: bool = True,
    ) -> float:
        """
        Cria campo de entrada numérica

        Args:
            label: Rótulo do campo
            key: Chave única
            min_value: Valor mínimo
            max_value: Valor máximo
            step: Incremento
            format: Formato de exibição
            required: Se é obrigatório

        Returns:
            Valor numérico inserido
        """
        if required:
            label += " *"

        return st.number_input(label=label, min_value=min_value, max_value=max_value, step=step, format=format, key=key)

    @staticmethod
    def create_currency_input(
        label: str, key: str, min_value: float = 0.0, step: float = 0.01, required: bool = True
    ) -> float:
        """
        Cria campo de entrada de moeda

        Args:
            label: Rótulo do campo
            key: Chave única
            min_value: Valor mínimo
            step: Incremento
            required: Se é obrigatório

        Returns:
            Valor monetário inserido
        """
        if required:
            label += " *"

        return st.number_input(label=label, min_value=min_value, step=step, format="%.2f", key=key)

    @staticmethod
    def create_file_uploader(
        label: str, key: str, file_types: List[str] = None, help_text: str = "", required: bool = False
    ) -> Any:
        """
        Cria campo de upload de arquivo

        Args:
            label: Rótulo do campo
            key: Chave única
            file_types: Tipos de arquivo aceitos
            help_text: Texto de ajuda
            required: Se é obrigatório

        Returns:
            Arquivo carregado
        """
        if required:
            label += " *"

        return st.file_uploader(
            label=label, type=file_types or ["pdf", "jpg", "jpeg", "png", "doc", "docx"], help=help_text, key=key
        )

    @staticmethod
    def create_form_section(title: str, description: str = "") -> None:
        """
        Cria seção de formulário

        Args:
            title: Título da seção
            description: Descrição da seção
        """
        st.subheader(title)
        if description:
            st.write(description)
        st.divider()

    @staticmethod
    def validate_form(form_data: Dict[str, Any], required_fields: List[str]) -> Dict[str, Any]:
        """
        Valida dados do formulário

        Args:
            form_data: Dados do formulário
            required_fields: Campos obrigatórios

        Returns:
            Dicionário com resultado da validação
        """
        errors = []
        warnings = []

        # Verificar campos obrigatórios
        for field in required_fields:
            if field not in form_data or not form_data[field]:
                errors.append(f"Campo '{field}' é obrigatório")

        # Validações específicas
        if "cpf" in form_data and form_data["cpf"] and not FormComponents.validate_cpf(form_data["cpf"]):
            errors.append("CPF inválido")

        if "email" in form_data and form_data["email"] and not FormComponents.validate_email(form_data["email"]):
            errors.append("Email inválido")

        if (
            "telefone" in form_data
            and form_data["telefone"]
            and not FormComponents.validate_phone(form_data["telefone"])
        ):
            warnings.append("Telefone pode estar inválido")

        return {"valid": len(errors) == 0, "errors": errors, "warnings": warnings}

    @staticmethod
    def create_submit_button(label: str = "Salvar", key: str = "submit", type: str = "primary") -> bool:
        """
        Cria botão de submissão

        Args:
            label: Texto do botão
            key: Chave única
            type: Tipo do botão

        Returns:
            True se botão foi clicado
        """
        return st.button(label=label, key=key, type=type)
