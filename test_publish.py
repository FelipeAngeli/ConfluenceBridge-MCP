"""
Interactive script to publish documentation to Confluence.
Allows user to select space and parent page before publishing.

Usage:
    # Interactive mode (manual content input):
    python test_publish.py
    
    # With pre-generated content (for AI integration):
    python test_publish.py --title "My Doc" --content "# Hello World"
    
    # From file:
    python test_publish.py --title "My Doc" --file docs/readme.md
"""
import argparse
import sys
from src.infrastructure.config import get_settings
from src.infrastructure.confluence.repository import ConfluenceRepository
from src.infrastructure.markdown_converter import MarkdownConverter
from src.domain.services.page_service import PageService


def select_from_list(items: list, prompt: str, display_func) -> int:
    """Display a numbered list and get user selection."""
    print(f"\n{prompt}")
    print("-" * 50)
    
    for i, item in enumerate(items, 1):
        print(f"  {i}. {display_func(item)}")
    
    print(f"  0. Cancelar")
    print("-" * 50)
    
    while True:
        try:
            choice = int(input("\n👉 Digite o número da sua escolha: "))
            if choice == 0:
                return -1
            if 1 <= choice <= len(items):
                return choice - 1
            print("❌ Opção inválida. Tente novamente.")
        except ValueError:
            print("❌ Digite um número válido.")


def main(args=None):
    """
    Main function for interactive Confluence publishing.
    
    Args:
        args: Optional argparse.Namespace with title, content, or file.
              If None, will prompt user for all inputs.
    """
    print("\n" + "=" * 60)
    print("🌉 CONFLUENCE BRIDGE - Publicação Interativa")
    print("=" * 60)
    
    print("\n🔄 Inicializando serviço Confluence...")
    # Setup dependencies
    settings = get_settings()
    repository = ConfluenceRepository(settings=settings)
    converter = MarkdownConverter()
    service = PageService(repository, converter)
    
    # ========== STEP 1: Select Space ==========
    print("\n📚 Carregando espaços disponíveis...")
    all_spaces = service.get_spaces(limit=100)
    
    if not all_spaces:
        print("❌ Nenhum espaço encontrado!")
        return
    
    # Filter to show only global spaces first (team spaces)
    global_spaces = [s for s in all_spaces if s.type == "global"]
    personal_spaces = [s for s in all_spaces if s.type == "personal"]
    
    print("\n📂 Espaços de Time (Global):")
    for s in global_spaces:
        print(f"   • {s.key}: {s.name}")
    
    # Ask user which type of space
    print("\n" + "-" * 50)
    print("Qual tipo de espaço você quer usar?")
    print("  1. Espaços de Time (Global)")
    print("  2. Espaços Pessoais")
    print("  0. Cancelar")
    
    while True:
        try:
            space_type = int(input("\n👉 Escolha (1 ou 2): "))
            if space_type == 0:
                print("\n👋 Operação cancelada.")
                return
            if space_type in [1, 2]:
                break
            print("❌ Opção inválida.")
        except ValueError:
            print("❌ Digite 1 ou 2.")
    
    spaces_to_show = global_spaces if space_type == 1 else personal_spaces
    
    if not spaces_to_show:
        print("❌ Nenhum espaço desse tipo encontrado!")
        return
    
    # Select specific space
    space_idx = select_from_list(
        spaces_to_show,
        "🎯 Selecione o espaço onde deseja publicar:",
        lambda s: f"{s.key} - {s.name}"
    )
    
    if space_idx == -1:
        print("\n👋 Operação cancelada.")
        return
    
    selected_space = spaces_to_show[space_idx]
    print(f"\n✅ Espaço selecionado: {selected_space.key} ({selected_space.name})")
    
    # ========== STEP 2: Select Parent Page (Optional) ==========
    print("\n📄 Carregando páginas do espaço...")
    
    try:
        pages = service.get_pages_in_space(selected_space.key, limit=50)
    except Exception as e:
        print(f"⚠️ Não foi possível carregar páginas: {e}")
        pages = []
    
    parent_id = None
    
    if pages:
        print("\n" + "-" * 50)
        print("Deseja criar a página dentro de outra página existente?")
        print("  1. Sim, escolher página pai")
        print("  2. Não, criar na raiz do espaço")
        print("  0. Cancelar")
        
        while True:
            try:
                parent_choice = int(input("\n👉 Escolha: "))
                if parent_choice == 0:
                    print("\n👋 Operação cancelada.")
                    return
                if parent_choice in [1, 2]:
                    break
                print("❌ Opção inválida.")
            except ValueError:
                print("❌ Digite um número válido.")
        
        if parent_choice == 1:
            page_idx = select_from_list(
                pages,
                "📑 Selecione a página pai:",
                lambda p: f"{p.title} (ID: {p.id})"
            )
            
            if page_idx == -1:
                print("\n👋 Operação cancelada.")
                return
            
            parent_id = pages[page_idx].id
            print(f"\n✅ Página pai selecionada: {pages[page_idx].title}")
    else:
        print("ℹ️ Nenhuma página existente no espaço. A página será criada na raiz.")
    
    # ========== STEP 3: Get Title and Content ==========
    # Check if content was provided via arguments
    if args and args.title:
        title = args.title
        print(f"\n📝 Título (via argumento): {title}")
    else:
        print("\n" + "-" * 50)
        title = input("📝 Digite o título da página: ").strip()
        
        if not title:
            print("❌ Título não pode ser vazio!")
            return
    
    # Check if content was provided via arguments or file
    if args and args.content:
        content = args.content
        print(f"📄 Conteúdo fornecido via argumento ({len(content)} caracteres)")
    elif args and args.file:
        try:
            with open(args.file, "r", encoding="utf-8") as f:
                content = f.read()
            print(f"📄 Conteúdo carregado do arquivo: {args.file} ({len(content)} caracteres)")
        except FileNotFoundError:
            print(f"❌ Arquivo não encontrado: {args.file}")
            return
        except Exception as e:
            print(f"❌ Erro ao ler arquivo: {e}")
            return
    else:
        print("\n📄 Digite o conteúdo em Markdown (termine com uma linha vazia + 'FIM'):")
        print("   (Ou pressione Enter para usar conteúdo de exemplo)")
        
        first_line = input()
        
        if not first_line:
            # Use example content
            content = f"""# {title}

Esta página foi criada via **Confluence Bridge MCP**! 🚀

## Descrição

Adicione aqui a descrição do seu conteúdo.

## Seções

- Item 1
- Item 2
- Item 3

---

*Documentação gerada automaticamente.*
"""
            print("ℹ️ Usando conteúdo de exemplo.")
        else:
            lines = [first_line]
            print("   (Continue digitando. Para finalizar, digite 'FIM' em uma linha separada)")
            while True:
                line = input()
                if line.strip().upper() == "FIM":
                    break
                lines.append(line)
            content = "\n".join(lines)
    
    # ========== STEP 4: Confirm and Publish ==========
    print("\n" + "=" * 60)
    print("📋 RESUMO DA PUBLICAÇÃO")
    print("=" * 60)
    print(f"   Espaço: {selected_space.key} ({selected_space.name})")
    print(f"   Título: {title}")
    if parent_id:
        parent_page = next((p for p in pages if p.id == parent_id), None)
        print(f"   Página Pai: {parent_page.title if parent_page else parent_id}")
    else:
        print(f"   Página Pai: (Raiz do espaço)")
    print(f"   Conteúdo: {len(content)} caracteres")
    print("=" * 60)
    
    # Check if auto-confirm is enabled
    if args and args.yes:
        print("\n🚀 Auto-confirmação ativada (--yes)")
        confirm = "s"
    else:
        confirm = input("\n🚀 Confirma a publicação? (s/n): ").strip().lower()
    
    if confirm != "s":
        print("\n👋 Publicação cancelada.")
        return
    
    # Publish!
    print("\n📤 Publicando no Confluence...")
    
    result = service.create_page(
        space=selected_space.key,
        title=title,
        content=content,
        parent_id=parent_id
    )
    
    print("\n" + "=" * 60)
    print("✅ PÁGINA PUBLICADA COM SUCESSO!")
    print("=" * 60)
    print(f"   ID: {result.page_id}")
    print(f"   Título: {result.title}")
    print(f"   Espaço: {result.space_key}")
    print(f"   URL: {result.url}")
    print("=" * 60)
    print("\n🎉 Pronto! Acesse o link acima para ver sua página.")


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Publicar documentação no Confluence de forma interativa.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos:
  # Modo totalmente interativo:
  python test_publish.py
  
  # Com título e conteúdo pré-definidos (IA gera e passa):
  python test_publish.py --title "API Docs" --content "# API\\n\\nDocumentação..."
  
  # Com conteúdo de um arquivo:
  python test_publish.py --title "README" --file ./README.md
  
  # Pular confirmação (auto-publish):
  python test_publish.py --title "Doc" --content "# Test" --yes
"""
    )
    
    parser.add_argument(
        "--title", "-t",
        type=str,
        help="Título da página (se não fornecido, será solicitado)"
    )
    
    parser.add_argument(
        "--content", "-c",
        type=str,
        help="Conteúdo em Markdown (se não fornecido, será solicitado)"
    )
    
    parser.add_argument(
        "--file", "-f",
        type=str,
        help="Caminho para arquivo Markdown com o conteúdo"
    )
    
    parser.add_argument(
        "--yes", "-y",
        action="store_true",
        help="Pular confirmação e publicar diretamente"
    )
    
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    main(args)
