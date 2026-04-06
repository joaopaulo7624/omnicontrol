# OmniControl AI v2.0 🚀

**Automação de Desktop com IA - Stack Moderna e Segura**

![Version](https://img.shields.io/badge/version-2.0.0-blue)
![Rust](https://img.shields.io/badge/Rust-1.75+-orange)
![Tauri](https://img.shields.io/badge/Tauri-v2.0-green)
![Svelte](https://img.shields.io/badge/SvelteKit-latest-orange)

## ✨ Recursos

### 🔒 Segurança Avançada
- **40+ comandos perigosos bloqueados** em 6 categorias
- **12 padrões regex** para detecção de operações destrutivas
- **5 padrões de prompt injection** para proteção contra ataques
- Análise em tempo real com classificação (Seguro/Cuidado/Perigoso/Bloqueado)
- Confirmação obrigatória para ações críticas

### 🤙 Interface Moderna
- Aplicativo desktop nativo com **Tauri v2**
- Frontend reativo com **SvelteKit + TypeScript**
- Estilização com **TailwindCSS**
- Modo escuro automático
- Design responsivo e acessível

### ⚡ Performance
- Core em **Rust** para máxima performance
- Captura de tela otimizada
- Simulação de input nativa
- Cache inteligente de visão computacional

### 🧠 IA Poderosa
- Suporte a múltiplos providers: OpenAI, Anthropic, Google
- Visão computacional para análise de tela
- Planejamento de ações em linguagem natural
- Execução passo-a-passo com confirmação

## 🛠️ Stack Tecnológica

| Componente | Tecnologia |
|------------|-----------|
| Backend | Rust + Tokio |
| Frontend | SvelteKit + TypeScript |
| UI | TailwindCSS |
| Desktop | Tauri v2 |
| IA | OpenAI/Anthropic/Google |
| Input | Enigo |
| Screen Capture | xcap/screenshot |

## 📦 Instalação

### Pré-requisitos

```bash
# Rust (1.75+)
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh

# Node.js (18+)
# https://nodejs.org

# Dependências do sistema (Linux)
sudo apt-get update
sudo apt-get install -y \
    libwebkit2gtk-4.1-dev \
    build-essential \
    curl \
    wget \
    file \
    libxdo-dev \
    libssl-dev \
    libayatana-appindicator3-dev \
    librsvg2-dev
```

### Setup do Projeto

```bash
# 1. Clone o repositório
cd /workspace

# 2. Instale dependências Node
npm install

# 3. Compile o backend Rust
cd src-tauri
cargo build

# 4. Configure sua API Key
export OPENAI_API_KEY="sk-..."
# ou edite .env.local
```

## 🚀 Executando

### Modo Desenvolvimento

```bash
# Terminal 1: Frontend dev server
npm run dev

# Terminal 2: Tauri app
npm run tauri dev
```

### Build de Produção

```bash
npm run tauri build
```

Os binários serão gerados em:
- Linux: `src-tauri/target/release/bundle/deb/` ou `appimage/`
- Windows: `src-tauri/target/release/bundle/msi/` ou `nsis/`
- macOS: `src-tauri/target/release/bundle/dmg/` ou `app/`

## 📖 Uso

1. **Abra o aplicativo**
2. **Descreva o que quer fazer**: 
   - "Abra o Chrome e acesse gmail.com"
   - "Crie um arquivo chamado teste.txt na área de trabalho"
   - "Pesquise por 'receita de bolo' no Google"
3. **Revise as ações** propostas
4. **Confirme** para executar

## 🔐 Segurança

O sistema analisa cada comando em busca de:

### Comandos Bloqueados
```
rm -rf, format C:, fdisk, mkfs, dd, shred
shutdown, reboot, kill -9, pkill
sudo, su, chmod 777, chown
iptables, netsh, firewall-cmd
apt-get, pip install, npm install
```

### Padrões Detectados
- Destruição de arquivos
- Operações de disco
- Finalização de processos
- Controle do sistema
- Escalada de privilégio
- Configuração de rede
- Instalação de pacotes

## 📁 Estrutura do Projeto

```
/workspace
├── src-tauri/              # Backend Rust
│   ├── src/
│   │   ├── main.rs         # Entry point + Tauri commands
│   │   ├── core.rs         # Types e structs principais
│   │   ├── security.rs     # Security guard e análises
│   │   └── executor.rs     # Execução de inputs
│   ├── Cargo.toml
│   └── tauri.conf.json
├── src/                    # Frontend SvelteKit
│   ├── routes/
│   │   ├── +layout.svelte
│   │   └── +page.svelte
│   ├── lib/
│   │   ├── components/
│   │   │   ├── CommandInput.svelte
│   │   │   └── SecurityBadge.svelte
│   │   └── stores/
│   │       ├── session.ts
│   │       └── config.ts
│   ├── app.html
│   └── app.css
├── package.json
├── svelte.config.js
├── tailwind.config.js
└── README.md
```

## 🧪 Testes

```bash
# Testes Rust
cd src-tauri
cargo test

# Testes frontend
npm run test
```

## 🤝 Contribuindo

1. Fork o projeto
2. Crie uma branch (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add AmazingFeature'`)
4. Push (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📄 Licença

MIT License - veja [LICENSE](LICENSE) para detalhes.

## 🙏 Agradecimentos

- [Tauri](https://tauri.app/) - Framework desktop
- [Svelte](https://svelte.dev/) - Framework frontend
- [LangGraph](https://langchain-ai.github.io/langgraph/) - Orquestração de agentes
- [Enigo](https://github.com/enigo-rs/enigo) - Simulação de input

---

**Desenvolvido com ❤️ usando Rust + Svelte**
