# 🌉 Confluence Bridge MCP

> **Servidor MCP para publicar documentação técnica diretamente no Confluence Cloud via Windsurf/Cursor**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![MCP](https://img.shields.io/badge/MCP-1.0-green.svg)](https://modelcontextprotocol.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## 📋 Índice

- [Visão Geral](#-visão-geral)
- [Instalação](#-instalação)
- [Configuração](#-configuração)
- [Setup no Windsurf/Cursor](#-setup-no-windsurfcursor)
- [Guia de Uso](#-guia-de-uso)
- [Ferramentas Disponíveis](#-ferramentas-disponíveis)
- [Arquitetura](#-arquitetura)
- [Troubleshooting](#-troubleshooting)

---

## 🎯 Visão Geral

O **Confluence Bridge MCP** é um servidor [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) que permite ao Windsurf/Cursor escrever e atualizar documentações técnicas diretamente no Confluence Cloud.

### Funcionalidades

- ✅ **Publicação Upsert** - Cria ou atualiza páginas automaticamente
- ✅ **Conversão Markdown → Confluence** - Suporta headers, código, tabelas, listas
- ✅ **Hierarquia de Páginas** - Suporte a `parent_id` para organização
- ✅ **Listagem de Espaços** - Descubra espaços disponíveis
- ✅ **Tratamento de Erros** - Mensagens amigáveis para o LLM

---

## 📦 Instalação

### Pré-requisitos

- Python 3.10 ou superior
- Conta Atlassian com acesso ao Confluence Cloud
- Windsurf ou Cursor IDE

### Passos

1. **Clone ou copie o projeto**

```bash
cd "C:\Users\felipe.trebien\Desktop\ConfluenceBridge MCP"
```

2. **Crie um ambiente virtual (recomendado)**

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate
```

3. **Instale as dependências**

```bash
pip install -r requirements.txt
```

4. **Configure as variáveis de ambiente**

```bash
# Copie o arquivo de exemplo
copy .env.example .env

# Edite o arquivo .env com suas credenciais
```

---

## ⚙️ Configuração

### 1. Obter Token da Atlassian

1. Acesse [Atlassian Account Settings](https://id.atlassian.com/manage-profile/security/api-tokens)
2. Clique em **"Create API token"**
3. Dê um nome ao token (ex: `confluence-bridge-mcp`)
4. **Copie o token gerado** (ele só é mostrado uma vez!)

### 2. Configurar o arquivo `.env`

Crie o arquivo `.env` na raiz do projeto com o seguinte conteúdo:

```env
# URL do seu Confluence Cloud
# Formato: https://seu-dominio.atlassian.net
ATLASSIAN_URL=https://sua-empresa.atlassian.net

# Email da sua conta Atlassian
ATLASSIAN_USER_EMAIL=seu-email@empresa.com

# Token de API gerado no passo anterior
ATLASSIAN_API_TOKEN=seu-token-aqui

# Nível de log (opcional)
LOG_LEVEL=INFO
```

### 3. Testar a conexão

```bash
python -m src.server
```

Se a configuração estiver correta, você verá:
```
{"event": "confluence_service_initialized", "url": "https://...", ...}
```

---

## 🚀 Setup no Windsurf/Cursor

### Configuração do MCP Server

Adicione o seguinte bloco ao arquivo de configuração do seu IDE:

**Windsurf:** `~/.windsurf/settings.json` ou via Settings UI  
**Cursor:** `~/.cursor/mcp.json`

```json
{
  "mcpServers": {
    "confluence-bridge": {
      "command": "python",
      "args": ["-m", "src.server"],
      "cwd": "C:\\Users\\felipe.trebien\\Desktop\\ConfluenceBridge MCP",
      "env": {
        "ATLASSIAN_URL": "https://sua-empresa.atlassian.net",
        "ATLASSIAN_USER_EMAIL": "seu-email@empresa.com",
        "ATLASSIAN_API_TOKEN": "seu-token-aqui"
      }
    }
  }
}
```

> ⚠️ **Importante:** Substitua os valores em `env` pelas suas credenciais reais.

### Alternativa: Usar arquivo .env

Se preferir manter as credenciais no arquivo `.env`:

```json
{
  "mcpServers": {
    "confluence-bridge": {
      "command": "python",
      "args": ["-m", "src.server"],
      "cwd": "C:\\Users\\felipe.trebien\\Desktop\\ConfluenceBridge MCP"
    }
  }
}
```

---

## 📖 Guia de Uso

### Exemplos de Prompts

Use linguagem natural para acionar as ferramentas. O Windsurf/Cursor entenderá a intenção e chamará a ferramenta apropriada.

#### 📝 Publicar Documentação

```
Analise este código e publique uma documentação técnica no Confluence, 
espaço 'ENG', com o título 'API de Autenticação'.
```

```
Crie uma página wiki documentando a arquitetura deste módulo.
Publique no espaço DEV do Confluence.
```

```
Documente esta função e envie para o Confluence no espaço DOCS.
```

```
Gere uma documentação README-style para este projeto e publique 
no Confluence, espaço 'TECH', como subpágina de 'Projetos Internos'.
```

#### 📚 Listar Espaços Disponíveis

```
Quais espaços estão disponíveis no Confluence?
```

```
Liste os espaços do Confluence para eu escolher onde publicar.
```

#### 📄 Ler Página Existente

```
Leia a página 123456 do Confluence para eu ver o que já está documentado.
```

```
Mostre o conteúdo atual da documentação antes de atualizar.
```

#### 🗑️ Remover Documentação

```
Delete a página 123456 do Confluence, ela está desatualizada.
```

### Fluxo Típico de Uso

1. **Peça para listar espaços** (se não souber a chave)
   ```
   Quais espaços tenho no Confluence?
   ```

2. **Peça para documentar o código**
   ```
   Documente este serviço de pagamentos e publique no espaço 'FINTECH'.
   ```

3. **O Windsurf irá:**
   - Analisar o código
   - Gerar documentação em Markdown
   - Converter para formato Confluence
   - Criar ou atualizar a página
   - Retornar o link da página

---

## 🛠️ Ferramentas Disponíveis

### `publish_documentation`

Publica ou atualiza documentação no Confluence (lógica Upsert).

| Parâmetro | Tipo | Obrigatório | Descrição |
|-----------|------|-------------|-----------|
| `title` | string | ✅ | Título da página |
| `content_markdown` | string | ✅ | Conteúdo em Markdown |
| `space_key` | string | ✅ | Chave do espaço (ex: 'DEV') |
| `parent_id` | string | ❌ | ID da página pai |

### `create_page`

Cria uma nova página em um espaço específico. Use esta ferramenta para criação explícita sem lógica de atualização automática.

| Parâmetro | Tipo | Obrigatório | Descrição |
|-----------|------|-------------|-----------|
| `space_key` | string | ✅ | Chave do espaço (ex: 'DEV') |
| `title` | string | ✅ | Título da página |
| `content_markdown` | string | ✅ | Conteúdo em Markdown |
| `parent_id` | string | ❌ | ID da página pai |

### `update_page`

Atualiza o conteúdo de uma página existente pelo ID. Incrementa a versão automaticamente.

| Parâmetro | Tipo | Obrigatório | Descrição |
|-----------|------|-------------|-----------|
| `page_id` | string | ✅ | ID da página |
| `title` | string | ✅ | Título da página |
| `content_markdown` | string | ✅ | Conteúdo em Markdown |
| `version_comment` | string | ❌ | Comentário da versão |

### `list_spaces`

Lista todos os espaços disponíveis no Confluence.

### `get_page`

Recupera o conteúdo de uma página pelo ID.

| Parâmetro | Tipo | Obrigatório | Descrição |
|-----------|------|-------------|-----------|
| `page_id` | string | ✅ | ID da página |

### `delete_documentation`

Remove uma página do Confluence.

| Parâmetro | Tipo | Obrigatório | Descrição |
|-----------|------|-------------|-----------|
| `page_id` | string | ✅ | ID da página |

---

## 🏗️ Arquitetura

```
confluence-bridge-mcp/
├── src/
│   ├── __init__.py      # Exports do pacote
│   ├── config.py        # Validação de configuração (pydantic-settings)
│   ├── errors.py        # Hierarquia de exceções + @handle_mcp_errors
│   ├── service.py       # Lógica de negócio (Atlassian API)
│   └── server.py        # Servidor MCP (FastMCP)
├── .env.example         # Template de configuração
├── .gitignore           # Arquivos ignorados
├── mcp-config.json      # Configuração MCP de exemplo
├── requirements.txt     # Dependências Python
└── README.md            # Esta documentação
```

### Fluxo de Dados

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Windsurf   │────▶│  server.py  │────▶│ service.py  │────▶│ Confluence  │
│   (LLM)     │     │  (FastMCP)  │     │  (Upsert)   │     │   Cloud     │
└─────────────┘     └─────────────┘     └─────────────┘     └─────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │  errors.py  │
                    │ (Decorator) │
                    └─────────────┘
```

---

## 🔧 Troubleshooting

### Erro: "Missing required environment variables"

**Causa:** Variáveis de ambiente não configuradas.

**Solução:**
1. Verifique se o arquivo `.env` existe
2. Confirme que todas as variáveis estão preenchidas
3. Reinicie o Windsurf/Cursor

### Erro: "Erro de Autenticação"

**Causa:** Token inválido ou expirado.

**Solução:**
1. Gere um novo token em [Atlassian API Tokens](https://id.atlassian.com/manage-profile/security/api-tokens)
2. Atualize o `.env` ou a configuração do MCP
3. Reinicie o servidor

### Erro: "Espaço Não Encontrado"

**Causa:** Chave do espaço incorreta ou sem permissão.

**Solução:**
1. Use `list_spaces` para ver espaços disponíveis
2. Verifique se você tem acesso ao espaço
3. Confirme a chave exata (case-sensitive)

### Servidor não aparece no Windsurf

**Causa:** Configuração incorreta do MCP.

**Solução:**
1. Verifique o caminho em `cwd`
2. Confirme que Python está no PATH
3. Teste manualmente: `python -m src.server`
4. Reinicie o Windsurf completamente

---

## 📄 Licença

MIT License - Veja [LICENSE](LICENSE) para detalhes.

---

## 🤝 Contribuição

1. Fork o projeto
2. Crie sua feature branch (`git checkout -b feature/nova-feature`)
3. Commit suas mudanças (`git commit -m 'Add nova feature'`)
4. Push para a branch (`git push origin feature/nova-feature`)
5. Abra um Pull Request

---

**Desenvolvido com ❤️ para melhorar a Developer Experience**
