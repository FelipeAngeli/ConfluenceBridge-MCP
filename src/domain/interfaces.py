"""
Domain Interfaces for confluence-bridge-mcp.

Este módulo define os contratos (interfaces) que a camada de
infraestrutura deve implementar. Segue o Dependency Inversion Principle.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional

from src.domain.models import PageResult, SpaceInfo, PageContent


class IConfluenceRepository(ABC):
    """
    Interface para operações no Confluence.
    
    Define o contrato que qualquer implementação de repositório
    Confluence deve seguir. Permite substituir a implementação
    real por mocks em testes.
    """
    
    @abstractmethod
    def get_page_by_title(self, space: str, title: str) -> Optional[dict]:
        """
        Busca uma página pelo título dentro de um espaço.
        
        Args:
            space: Chave do espaço Confluence.
            title: Título da página.
        
        Returns:
            Dados da página se encontrada, None caso contrário.
        """
        ...
    
    @abstractmethod
    def get_page_by_id(self, page_id: str, expand: str = "") -> dict:
        """
        Busca uma página pelo ID.
        
        Args:
            page_id: ID da página.
            expand: Campos a expandir na resposta.
        
        Returns:
            Dados da página.
        
        Raises:
            ConfluenceResourceException: Se página não existir.
        """
        ...
    
    @abstractmethod
    def create_page(
        self,
        space: str,
        title: str,
        body: str,
        parent_id: Optional[str] = None,
    ) -> PageResult:
        """
        Cria uma nova página no Confluence.
        
        Args:
            space: Chave do espaço.
            title: Título da página.
            body: Conteúdo em Storage Format.
            parent_id: ID da página pai (opcional).
        
        Returns:
            PageResult com detalhes da página criada.
        """
        ...
    
    @abstractmethod
    def update_page(
        self,
        page_id: str,
        title: str,
        body: str,
        current_version: int,
        space: str,
        version_comment: Optional[str] = None,
    ) -> PageResult:
        """
        Atualiza uma página existente.
        
        Args:
            page_id: ID da página.
            title: Título da página.
            body: Novo conteúdo em Storage Format.
            current_version: Versão atual (será incrementada).
            space: Chave do espaço.
            version_comment: Comentário da versão (opcional).
        
        Returns:
            PageResult com detalhes da página atualizada.
        """
        ...
    
    @abstractmethod
    def delete_page(self, page_id: str) -> bool:
        """
        Remove uma página do Confluence.
        
        Args:
            page_id: ID da página a remover.
        
        Returns:
            True se removida com sucesso.
        """
        ...
    
    @abstractmethod
    def get_spaces(self, limit: int = 50) -> list[SpaceInfo]:
        """
        Lista espaços disponíveis.
        
        Args:
            limit: Número máximo de espaços.
        
        Returns:
            Lista de SpaceInfo.
        """
        ...
    
    @abstractmethod
    def get_pages_in_space(self, space_key: str, limit: int = 50) -> list[PageContent]:
        """
        Lista páginas em um espaço.
        
        Args:
            space_key: Chave do espaço.
            limit: Número máximo de páginas.
        
        Returns:
            Lista de PageContent.
        """
        ...


class IMarkdownConverter(ABC):
    """
    Interface para conversão de Markdown.
    
    Define o contrato para conversores de Markdown para
    Confluence Storage Format.
    """
    
    @abstractmethod
    def convert(self, markdown_text: str) -> str:
        """
        Converte Markdown para Confluence Storage Format.
        
        Args:
            markdown_text: Texto em Markdown.
        
        Returns:
            HTML compatível com Confluence.
        
        Raises:
            ContentConversionException: Se conversão falhar.
        """
        ...
