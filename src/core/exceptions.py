"""
Hierarquia de Exceções para confluence-bridge-mcp.

Este módulo define exceções personalizadas para o servidor MCP.
Todas as exceções herdam de McpBaseException para tratamento consistente.
"""

from __future__ import annotations

from typing import Optional


class McpBaseException(Exception):
    """
    Exceção base para todos os erros do servidor MCP.
    
    Todas as exceções customizadas herdam desta classe, permitindo
    tratamento catch-all quando necessário.
    
    Attributes:
        message: Descrição do erro legível para humanos/LLM.
        details: Contexto adicional opcional sobre o erro.
    """
    
    def __init__(self, message: str, details: Optional[str] = None) -> None:
        self.message = message
        self.details = details
        super().__init__(self.message)
    
    def __str__(self) -> str:
        if self.details:
            return f"{self.message} - {self.details}"
        return self.message
    
    def format_user_message(self) -> str:
        """
        Formata mensagem amigável para o usuário/LLM.
        
        Returns:
            Mensagem formatada com emoji e detalhes.
        """
        if self.details:
            return f"❌ **Erro:** {self.message}\n\n**Detalhes:** {self.details}"
        return f"❌ **Erro:** {self.message}"


class ConfigurationException(McpBaseException):
    """
    Exceção para erros de configuração.
    
    Lançada quando variáveis de ambiente obrigatórias estão ausentes
    ou possuem valores inválidos.
    """
    
    def format_user_message(self) -> str:
        return (
            "❌ **Erro de Configuração**\n\n"
            f"{self.message}\n\n"
            "Por favor, verifique se o arquivo `.env` contém:\n"
            "- `ATLASSIAN_URL`\n"
            "- `ATLASSIAN_USER_EMAIL`\n"
            "- `ATLASSIAN_API_TOKEN`\n\n"
            f"Detalhes: {self.details or 'N/A'}"
        )


class ConfluenceAuthException(McpBaseException):
    """
    Exceção para erros de autenticação no Confluence (HTTP 401/403).
    
    Lançada quando:
    - Token de API é inválido ou expirado
    - Email do usuário está incorreto
    - Conta não possui acesso à API
    """
    
    def format_user_message(self) -> str:
        return (
            "❌ **Erro de Autenticação**\n\n"
            "Não foi possível autenticar no Confluence. Verifique:\n"
            "- Se o `ATLASSIAN_URL` está correto\n"
            "- Se o `ATLASSIAN_USER_EMAIL` é o email da sua conta Atlassian\n"
            "- Se o `ATLASSIAN_API_TOKEN` é um token válido\n\n"
            "💡 **Dica:** Gere um novo token em:\n"
            "https://id.atlassian.com/manage-profile/security/api-tokens"
        )


class ConfluenceResourceException(McpBaseException):
    """
    Exceção para recursos não encontrados no Confluence (HTTP 404).
    
    Lançada quando:
    - Espaço (Space) não existe ou usuário não tem acesso
    - Página não existe
    
    Attributes:
        resource_type: Tipo do recurso ('space', 'page').
        resource_id: Identificador do recurso não encontrado.
    """
    
    def __init__(
        self,
        resource_type: str,
        resource_id: str,
        details: Optional[str] = None,
    ) -> None:
        self.resource_type = resource_type
        self.resource_id = resource_id
        
        message = f"{resource_type.capitalize()} '{resource_id}' não encontrado"
        super().__init__(message, details)
    
    def format_user_message(self) -> str:
        if self.resource_type == "space":
            return (
                f"❌ **Espaço Não Encontrado**\n\n"
                f"O espaço `{self.resource_id}` não foi encontrado no Confluence.\n\n"
                "**Possíveis causas:**\n"
                "- A chave do espaço está incorreta\n"
                "- Você não tem permissão para acessar este espaço\n"
                "- O espaço foi removido\n\n"
                "💡 **Dica:** Use a ferramenta `list_spaces` para ver os espaços disponíveis."
            )
        elif self.resource_type == "page":
            return (
                f"❌ **Página Não Encontrada**\n\n"
                f"A página `{self.resource_id}` não foi encontrada no Confluence.\n\n"
                "Verifique se o ID da página está correto."
            )
        else:
            return (
                f"❌ **Recurso Não Encontrado**\n\n"
                f"O recurso `{self.resource_id}` ({self.resource_type}) não foi encontrado."
            )


class ConfluencePermissionException(McpBaseException):
    """
    Exceção para erros de permissão no Confluence (HTTP 403).
    
    Lançada quando o usuário não tem permissão para realizar
    uma operação em um espaço ou página.
    
    Attributes:
        space_key: Chave do espaço onde a permissão foi negada.
        operation: Operação que foi negada.
    """
    
    def __init__(
        self,
        space_key: str,
        operation: str = "acessar",
    ) -> None:
        self.space_key = space_key
        self.operation = operation
        super().__init__(
            f"Permissão negada para {operation} o espaço '{space_key}'",
            details="Contate o administrador do Confluence para obter acesso"
        )
    
    def format_user_message(self) -> str:
        return (
            f"❌ **Permissão Negada**\n\n"
            f"Você não tem permissão para {self.operation} o espaço `{self.space_key}`.\n\n"
            "Contate o administrador do Confluence para obter acesso."
        )


class ContentConversionException(McpBaseException):
    """
    Exceção para falhas na conversão de Markdown para Confluence.
    
    Lançada quando o parse do Markdown falha, geralmente devido
    a conteúdo malformado.
    """
    
    def __init__(self, details: Optional[str] = None) -> None:
        super().__init__(
            "Falha ao converter Markdown para formato Confluence",
            details=details
        )
    
    def format_user_message(self) -> str:
        return (
            "❌ **Erro de Conversão**\n\n"
            "Não foi possível converter o conteúdo Markdown para o formato do Confluence.\n\n"
            f"Detalhes: {self.details or 'Verifique se o Markdown está bem formatado'}"
        )


class PageOperationException(McpBaseException):
    """
    Exceção para falhas em operações de página (criar, atualizar, deletar).
    
    Attributes:
        operation: Operação que falhou ('create', 'update', 'delete').
        page_title: Título da página envolvida.
    """
    
    def __init__(
        self,
        operation: str,
        page_title: str,
        details: Optional[str] = None,
    ) -> None:
        self.operation = operation
        self.page_title = page_title
        super().__init__(
            f"Falha ao {operation} página '{page_title}'",
            details=details
        )
    
    def format_user_message(self) -> str:
        operation_pt = {
            "create": "criar",
            "update": "atualizar",
            "delete": "excluir",
            "list": "listar",
        }.get(self.operation, self.operation)
        
        return (
            f"❌ **Operação Falhou**\n\n"
            f"Não foi possível {operation_pt} a página `{self.page_title}`.\n\n"
            f"Detalhes: {self.details or 'Erro desconhecido'}"
        )
