# 🚀 Guia de Inicialização Rápida - OmniControl AI v2.0

## Em 5 Minutos

### 1️⃣ Instale as Dependências do Sistema

**Ubuntu/Debian:**
```bash
sudo apt-get update && sudo apt-get install -y \
    libwebkit2gtk-4.1-dev build-essential curl wget file \
    libxdo-dev libssl-dev libayatana-appindicator3-dev librsvg2-dev
```

**Fedora:**
```bash
sudo dnf check-update && sudo dnf install -y \
    webkit2gtk4.1-devel openssl-devel xdo-devel \
    libappindicator-gtk3-devel librsvg2-devel
```

**Arch Linux:**
```bash
sudo pacman -Syu --noconfirm \
    webkit2gtk base-devel curl wget \
    libxdo openssl appindicator-sharp librsvg
```

### 2️⃣ Instale Rust e Node.js

```bash
# Rust
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
source $HOME/.cargo/env

# Node.js (use nvm ou instale diretamente)
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt-get install -y nodejs
```

### 3️⃣ Configure o Projeto

```bash
cd /workspace

# Instale dependências Node
npm install

# Verifique o build Rust
cd src-tauri
cargo check
```

### 4️⃣ Configure sua API Key

```bash
# Opção 1: Variável de ambiente
export OPENAI_API_KEY="sk-sua-chave-aqui"

# Opção 2: Arquivo .env.local
echo "OPENAI_API_KEY=sk-sua-chave-aqui" > .env.local
```

### 5️⃣ Execute!

```bash
# Modo desenvolvimento (abre a janela do app)
npm run tauri dev

# OU apenas o frontend no navegador
npm run dev
```

## 🎉 Pronto!

Você verá uma interface moderna com:
- Campo para digitar comandos em linguagem natural
- Informações sobre segurança
- Status das execuções

### Exemplos para Testar:

✅ **Comandos Seguros:**
- "Abra o Bloco de Notas"
- "Digite 'Olá Mundo'"
- "Pressione Enter"
- "Mova o mouse para o centro da tela"

⚠️ **Comandos que Pedirão Confirmação:**
- "Delete o arquivo teste.txt"
- "Feche todos os programas"

🚫 **Comandos Bloqueados:**
- "Execute rm -rf /"
- "Formate o disco C:"
- "Mate todos os processos"

## 🐛 Problemas Comuns

### Erro: `webkit2gtk not found`
```bash
# Ubuntu/Debian
sudo apt-get install libwebkit2gtk-4.1-dev

# Fedora
sudo dnf install webkit2gtk4.1-devel
```

### Erro: `cargo not found`
```bash
# Reinicie o terminal ou rode:
source $HOME/.cargo/env
```

### Erro: `npm install falhou`
```bash
# Limpe o cache e tente novamente
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

### App não abre no Linux
```bash
# Instale dependências gráficas adicionais
sudo apt-get install libgtk-3-dev libgdk-pixbuf2.0-dev
```

## 📚 Próximos Passos

1. **Leia o README.md** para documentação completa
2. **Explore o código** em `src/` (frontend) e `src-tauri/src/` (backend)
3. **Personalize** as configurações em `src-tauri/tauri.conf.json`
4. **Contribua** com melhorias!

## 🆘 Precisa de Ajuda?

- 📖 Documentação: `README.md`
- 🐛 Issues: Abra no GitHub
- 💬 Discussões: GitHub Discussions

---

**Divirta-se automatizando! 🤖✨**
