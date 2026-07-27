# 🚀 Gerador de Posts Redes Sociais 4:5 (Vetor SVG & PNG)

> 🤖 **Nota de Desenvolvimento:** Este projeto foi totalmente planejado, desenvolvido e aprimorado com **Inteligência Artificial (IA)** através do assistente agentórico **Google DeepMind Antigravity**.

Sistema completo para criação automática de posts profissionais para redes sociais no formato **4:5 (1080x1350px)**. Possui uma interface web moderna para seleção de imagens de fundo, diagramação automática por Visão Computacional, posicionamento interativo via **Grid Reference (Clique Direto na Foto)**, e exportação em SVG vetorial instantâneo ou PNG sob demanda.

---

## ✨ Funcionalidades Principais

- 🎯 **Posicionamento Direto na Foto (Grid Reference)**: Clique em 2 pontos da foto com suporte a réguas externas (Colunas A-J / Linhas 1-13) para posicionar a área do texto de forma precisa.
- 📐 **Diagramação Inteligente**: Análise de imagem para posicionamento de elementos sem cobrir o assunto principal.
- ⚡ **Geração Instantânea em SVG**: O post vetorial é gerado em menos de 200ms diretamente no navegador.
- 📱 **Suporte Nativo a Imagens HEIC (Apple/iPhone)**: Conversão automática e transparente de imagens `.heic` para visualização na web.
- 🎨 **Estilos Visuais Customizáveis**: Glassmorphism, Faixa Esquerda, Bloco Badge, Pílula Arredondada, Canto Cortado e padrões geométricos (Tech-Hex, Precision, Molduras).
- ✏️ **Editor Live Pós-Geração**: Ajuste títulos, textos de apoio e posições em tempo real com preview ao vivo.
- 📥 **Exportação PNG Sob Demanda**: Renderização em altíssima definição (1080x1350) utilizando Playwright headless.

---

## 🛠️ Pré-requisitos

- **Python 3.9** ou superior
- **Git** instalado no computador

---

## 🚀 Como Rodar o Projeto Localmente

### 1. Clonar o repositório
```bash
git clone https://github.com/SEU-USUARIO/NOME-DO-REPOSITORIO.git
cd NOME-DO-REPOSITORIO
```

### 2. Criar e ativar um ambiente virtual (Recomendado)
```bash
# Windows (PowerShell)
python -m venv .venv
.venv\Scripts\Activate.ps1

# Linux/macOS
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar as dependências do Python
```bash
pip install -r requirements.txt
```

### 4. Instalar o navegador do Playwright (Para exportação em PNG)
```bash
playwright install chromium
```

### 5. Adicionar Imagens de Fundo
Como o repositório foi configurado sem imagens pesadas por padrão:
1. Crie uma ou mais pastas na raiz do projeto (ex: `fotos_produtos/`, `equipe/`, `banners/`).
2. Adicione suas imagens nos formatos `.jpg`, `.jpeg`, `.png`, `.webp` ou `.heic`.

---

## 🖥️ Iniciando a Aplicação Web

Execute o servidor local com o comando abaixo:

```bash
python scripts/web_server.py
```

O sistema abrirá automaticamente o navegador no endereço:
👉 **`http://localhost:8000`**

---

## 📁 Estrutura do Repositório

```
.
├── scripts/
│   ├── web_server.py          # Servidor HTTP local com hot-reload e conversão HEIC
│   ├── post_generator.py      # Motor de diagramação e geração SVG/PNG
│   └── web/
│       └── index.html         # Interface Web (Vanilla HTML/CSS/JS com Glassmorphism)
├── requirements.txt           # Dependências do projeto
├── README.md                  # Documentação do projeto
└── .gitignore                 # Exclusão de arquivos de imagem e gerados no Git
```

---

## 📄 Licença

Este projeto é de uso livre sob a licença MIT. Sinta-se à vontade para modificar e utilizar!
