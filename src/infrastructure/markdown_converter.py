"""
Markdown to Confluence Storage Format converter.

Converts standard Markdown to XHTML compatible with Confluence Cloud.
"""

from __future__ import annotations

import re

import markdown
import structlog

from src.core.exceptions import ContentConversionException
from src.domain.interfaces import IMarkdownConverter

logger = structlog.get_logger(__name__)


class MarkdownConverter(IMarkdownConverter):
    """
    Converts Markdown text to Confluence Storage Format (XHTML).
    
    Confluence uses a specific XHTML-based storage format. This class
    converts standard Markdown to HTML compatible with Confluence,
    including special handling for code blocks.
    """
    
    def __init__(self) -> None:
        """Initialize the Markdown converter with extensions."""
        self._md = markdown.Markdown(
            extensions=[
                "tables",
                "fenced_code",
                "toc",
                "sane_lists",
            ],
        )
    
    def convert(self, markdown_text: str) -> str:
        """
        Convert Markdown text to Confluence Storage Format.
        
        Args:
            markdown_text: Raw Markdown content.
        
        Returns:
            HTML string compatible with Confluence Storage Format.
        
        Raises:
            ContentConversionException: If conversion fails.
        """
        try:
            self._md.reset()
            html_content = self._md.convert(markdown_text)
            html_content = self._convert_code_blocks_to_confluence(html_content)
            
            logger.debug(
                "markdown_converted",
                input_length=len(markdown_text),
                output_length=len(html_content),
            )
            
            return html_content
            
        except Exception as e:
            logger.error("markdown_conversion_failed", error=str(e))
            raise ContentConversionException(details=str(e)) from e
    
    def _convert_code_blocks_to_confluence(self, html_content: str) -> str:
        """
        Convert HTML code blocks to Confluence code macro format.
        
        Args:
            html_content: HTML with <pre><code> blocks.
            
        Returns:
            HTML with Confluence code macros.
        """
        pattern = r'<pre><code class="language-(\w+)">(.*?)</code></pre>'
        
        def replace_code_block(match):
            language = match.group(1)
            code = match.group(2)
            code = code.replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&')
            return f'''<ac:structured-macro ac:name="code">
<ac:parameter ac:name="language">{language}</ac:parameter>
<ac:plain-text-body><![CDATA[{code}]]></ac:plain-text-body>
</ac:structured-macro>'''
        
        html_content = re.sub(pattern, replace_code_block, html_content, flags=re.DOTALL)
        
        pattern_no_lang = r'<pre><code>(.*?)</code></pre>'
        
        def replace_code_block_no_lang(match):
            code = match.group(1)
            code = code.replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&')
            return f'''<ac:structured-macro ac:name="code">
<ac:plain-text-body><![CDATA[{code}]]></ac:plain-text-body>
</ac:structured-macro>'''
        
        html_content = re.sub(pattern_no_lang, replace_code_block_no_lang, html_content, flags=re.DOTALL)
        
        return html_content
