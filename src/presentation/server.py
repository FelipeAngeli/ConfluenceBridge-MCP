"""
confluence-bridge-mcp - MCP Server Entry Point.

This is the main entry point for the Model Context Protocol (MCP) server
that enables AI assistants like Windsurf to write and update technical
documentation directly in Confluence Cloud.

Usage:
    python -m src.presentation.server
    
    Or configure in your MCP client settings.
"""

from __future__ import annotations

from typing import Annotated, Optional

import structlog
from mcp.server.fastmcp import FastMCP

from src.core.decorators import safe_execution
from src.domain.services.page_service import PageService
from src.infrastructure.confluence.repository import ConfluenceRepository
from src.infrastructure.markdown_converter import MarkdownConverter

logger = structlog.get_logger(__name__)

mcp = FastMCP(
    "confluence-bridge",
    dependencies=["atlassian-python-api", "markdown", "python-dotenv", "pydantic-settings"],
)

_page_service: Optional[PageService] = None


def get_page_service() -> PageService:
    """
    Get or create the PageService singleton.
    
    Uses lazy initialization with dependency injection.
    
    Returns:
        Initialized PageService instance.
    """
    global _page_service
    
    if _page_service is None:
        repository = ConfluenceRepository()
        converter = MarkdownConverter()
        _page_service = PageService(repository, converter)
    
    return _page_service


@mcp.tool()
@safe_execution
def create_page(
    space_key: Annotated[str, "A chave do espaço (ex: 'TCD')."],
    title: Annotated[str, "O título da página."],
    content_markdown: Annotated[str, "O conteúdo da página em Markdown."],
    parent_id: Annotated[Optional[str], "ID da página pai para aninhamento."] = None,
) -> str:
    """
    Cria uma nova página em um espaço específico do Confluence.
    
    Use esta ferramenta quando precisar criar uma página explicitamente,
    sem a lógica de 'upsert' (atualizar se existir) do publish_documentation.
    Isso é útil para garantir que você não está sobrescrevendo nada acidentalmente.
    
    Args:
        space_key: Chave do espaço (ex: "TCD", "DEV")
        title: Título da nova página
        content_markdown: Conteúdo em Markdown
        parent_id: ID da página pai (opcional)
        
    Returns:
        Mensagem de sucesso com URL e ID da página criada.
    """
    logger.info(
        "create_page_called",
        space_key=space_key,
        title=title,
        parent_id=parent_id
    )
    
    service = get_page_service()
    result = service.create_page(
        space=space_key,
        title=title,
        content=content_markdown,
        parent_id=parent_id
    )
    
    logger.info("create_page_success", page_id=result.page_id, url=result.url)
    
    return (
        f"✅ Página criada com sucesso!\n\n"
        f"**ID:** `{result.page_id}`\n"
        f"**Título:** {result.title}\n"
        f"**URL:** {result.url}"
    )


@mcp.tool()
@safe_execution
def update_page(
    page_id: Annotated[str, "ID da página a ser atualizada."],
    title: Annotated[str, "Novo título (ou mantenha o atual)."],
    content_markdown: Annotated[str, "Novo conteúdo em Markdown."],
    version_comment: Annotated[Optional[str], "Comentário para o histórico de versões."] = None,
) -> str:
    """
    Atualiza o conteúdo de uma página existente no Confluence.
    
    Use esta ferramenta para editar uma página específica pelo ID.
    O número da versão será incrementado automaticamente.
    
    Args:
        page_id: ID da página no Confluence
        title: Título da página (pode ser alterado)
        content_markdown: Novo conteúdo em Markdown
        version_comment: Comentário sobre a alteração (opcional)
        
    Returns:
        Mensagem de sucesso com a nova versão e URL.
    """
    logger.info("update_page_called", page_id=page_id, title=title)
    
    service = get_page_service()
    result = service.update_page(
        page_id=page_id,
        title=title,
        content=content_markdown,
        version_comment=version_comment
    )
    
    logger.info(
        "update_page_success", 
        page_id=result.page_id, 
        version=result.version
    )
    
    response = (
        f"✅ Página atualizada com sucesso!\n\n"
        f"**Título:** {result.title}\n"
        f"**Nova Versão:** {result.version}\n"
        f"**URL:** {result.url}"
    )
    
    if version_comment:
        response += f"\n**Comentário:** {version_comment}"
        
    return response


@mcp.tool()
@safe_execution
def publish_documentation(
    title: Annotated[str, "Título da página de documentação. Será usado como título da página no Confluence."],
    content_markdown: Annotated[str, "Conteúdo da documentação em formato Markdown. Suporta headers, listas, blocos de código, tabelas e links."],
    space_key: Annotated[str, "Chave do espaço Confluence onde a página será publicada (ex: 'DEV', 'DOCS', 'TECH')."],
    parent_id: Annotated[Optional[str], "ID opcional da página pai para criar hierarquia. Se não informado, a página será criada na raiz do espaço."] = None,
) -> str:
    """
    Publica ou atualiza documentação técnica no Confluence Cloud.
    
    Use esta ferramenta quando o usuário pedir para:
    - Documentar código, APIs ou especificações técnicas
    - Criar ou atualizar páginas wiki
    - Publicar documentação no Confluence
    - Enviar conteúdo técnico para a wiki do time
    - Criar documentação estilo README no Confluence
    
    A ferramenta implementa lógica "upsert":
    - Se uma página com o mesmo título existir no espaço: será ATUALIZADA
    - Se não existir página com esse título: será CRIADA uma nova
    
    O conteúdo markdown será automaticamente convertido para o formato
    storage do Confluence, preservando formatação como headers, blocos
    de código, tabelas e listas.
    
    Args:
        title: Título da página (identificador único no espaço)
        content_markdown: Conteúdo em Markdown
        space_key: Chave do espaço Confluence
        parent_id: ID da página pai (opcional, para hierarquia)
    
    Returns:
        Mensagem de sucesso com a URL da página criada/atualizada,
        ou mensagem de erro se a operação falhar.
    
    Examples:
        - "Documente esta API e envie para o Confluence"
        - "Crie uma página wiki para o módulo de autenticação"
        - "Atualize a documentação de deploy no espaço DEV"
    """
    logger.info(
        "publish_documentation_called",
        title=title,
        space_key=space_key,
        content_length=len(content_markdown),
        parent_id=parent_id,
    )
    
    service = get_page_service()
    
    result = service.publish_page(
        space=space_key,
        title=title,
        content=content_markdown,
        parent_id=parent_id,
    )
    
    operation_verb = "criada" if result.operation == "created" else "atualizada"
    
    logger.info(
        "publish_documentation_success",
        operation=result.operation,
        page_id=result.page_id,
        url=result.url,
    )
    
    response = (
        f"✅ Documentação {operation_verb} com sucesso!\n\n"
        f"**Título:** {result.title}\n"
        f"**Espaço:** {result.space_key}\n"
        f"**Versão:** {result.version}\n"
        f"**URL:** {result.url}"
    )
    
    if parent_id:
        response += f"\n**Página Pai:** {parent_id}"
    
    return response


@mcp.tool()
@safe_execution
def list_pages_in_space(
    space_key: Annotated[str, "Chave do espaço Confluence (ex: 'TCD', 'DEV')."],
    limit: Annotated[int, "Número máximo de páginas a retornar."] = 50,
) -> str:
    """
    Lista as páginas existentes em um espaço do Confluence.
    
    Use esta ferramenta para:
    - Mostrar ao usuário as páginas disponíveis em um espaço
    - Permitir que o usuário escolha uma página pai para hierarquia
    - Verificar se uma página já existe antes de criar
    
    Args:
        space_key: Chave do espaço (ex: "TCD", "DEV")
        limit: Máximo de páginas a retornar (padrão: 50)
        
    Returns:
        Lista formatada de páginas com ID e título.
    """
    logger.info("list_pages_in_space_called", space_key=space_key, limit=limit)
    
    service = get_page_service()
    pages = service.get_pages_in_space(space_key, limit=limit)
    
    if not pages:
        return f"📄 Nenhuma página encontrada no espaço '{space_key}'."
    
    lines = [f"📄 **Páginas no espaço {space_key}:**\n"]
    for page in pages:
        lines.append(f"- **{page.title}** (ID: `{page.id}`)")
    
    logger.info("list_pages_in_space_success", space_key=space_key, count=len(pages))
    return "\n".join(lines)


@mcp.tool()
@safe_execution
def list_spaces() -> str:
    """
    List all available Confluence spaces.
    
    Use this tool when the user needs to:
    - Find the correct space key for documentation
    - See what spaces are available in Confluence
    - Verify a space exists before publishing
    
    Returns:
        A formatted list of available spaces with their keys and names.
    """
    logger.info("list_spaces_called")
    
    service = get_page_service()
    spaces = service.get_spaces()
    
    if not spaces:
        return "📚 Nenhum espaço encontrado no Confluence."
    
    lines = ["📚 **Espaços Disponíveis no Confluence:**\n"]
    for space in spaces:
        lines.append(f"- **{space.key}**: {space.name} ({space.type})")
    
    logger.info("list_spaces_success", count=len(spaces))
    return "\n".join(lines)


@mcp.tool()
@safe_execution
def get_page(
    page_id: Annotated[str, "The Confluence page ID to retrieve."],
) -> str:
    """
    Retrieve the content of a Confluence page by its ID.
    
    Use this tool when the user needs to:
    - Read existing documentation from Confluence
    - Check the current content of a page before updating
    - Verify what's already documented
    
    Returns:
        The page title and content, or an error message.
    """
    logger.info("get_page_called", page_id=page_id)
    
    service = get_page_service()
    page = service.get_page_content(page_id)
    
    logger.info("get_page_success", page_id=page_id, title=page.title)
    
    return (
        f"📄 **{page.title}** (v{page.version})\n\n"
        f"---\n\n"
        f"{page.content}"
    )


@mcp.tool()
@safe_execution
def delete_documentation(
    page_id: Annotated[str, "The Confluence page ID to delete."],
) -> str:
    """
    Delete a documentation page from Confluence.
    
    Use this tool when the user explicitly asks to:
    - Remove a documentation page
    - Delete outdated or incorrect documentation
    
    WARNING: This action is irreversible. The page will be permanently deleted.
    
    Returns:
        A success message or an error message if deletion fails.
    """
    logger.info("delete_documentation_called", page_id=page_id)
    
    service = get_page_service()
    service.delete_page(page_id)
    
    logger.info("delete_documentation_success", page_id=page_id)
    
    return f"✅ Página `{page_id}` foi excluída com sucesso."


def main() -> None:
    """Run the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
