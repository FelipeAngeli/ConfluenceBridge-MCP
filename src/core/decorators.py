"""
Decorators para confluence-bridge-mcp.

Contém decorators cross-cutting como @safe_execution para
tratamento seguro de erros nas tools MCP.
"""

from __future__ import annotations

import functools
import structlog
from typing import Callable, TypeVar, ParamSpec

from src.core.exceptions import McpBaseException

logger = structlog.get_logger(__name__)

P = ParamSpec("P")
R = TypeVar("R")


def safe_execution(func: Callable[P, R]) -> Callable[P, str]:
    """
    Decorator para execução segura de tools MCP.
    
    Este decorator envolve funções de ferramentas e captura todas as
    exceções McpBaseException, convertendo-as em mensagens de erro
    formatadas e amigáveis para o LLM. Isso evita que o servidor
    quebre (crash) e permite que o agente entenda o que deu errado.
    
    Usage:
        @mcp.tool()
        @safe_execution
        def my_tool(arg: str) -> str:
            # Se lançar McpBaseException, será capturada e formatada
            ...
    
    Args:
        func: Função a ser envolvida.
    
    Returns:
        Função envolvida que retorna mensagens de erro em vez de lançar exceções.
    """
    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> str:
        try:
            result = func(*args, **kwargs)
            return str(result) if result is not None else ""
            
        except McpBaseException as e:
            logger.error(
                "mcp_exception_handled",
                exception_type=type(e).__name__,
                message=e.message,
                details=e.details,
                function=func.__name__,
            )
            return e.format_user_message()
            
        except Exception as e:
            logger.exception(
                "unexpected_exception_in_tool",
                exception_type=type(e).__name__,
                error=str(e),
                function=func.__name__,
            )
            return (
                "❌ **Erro Inesperado**\n\n"
                f"Ocorreu um erro inesperado ao executar a operação.\n\n"
                f"Tipo: `{type(e).__name__}`\n"
                f"Detalhes: {str(e)}"
            )
    
    return wrapper


def format_exception_for_user(exception: Exception) -> str:
    """
    Formata qualquer exceção em mensagem amigável para o usuário.
    
    Função utilitária para casos onde o decorator não pode ser usado.
    
    Args:
        exception: Exceção a ser formatada.
    
    Returns:
        String com mensagem de erro formatada.
    """
    if isinstance(exception, McpBaseException):
        return exception.format_user_message()
    
    return (
        "❌ **Erro Inesperado**\n\n"
        f"Tipo: `{type(exception).__name__}`\n"
        f"Detalhes: {str(exception)}"
    )
