# OmniControl v0.2.0 - AI Agent for Desktop

> Control your computer with natural language commands using AI

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Tauri](https://img.shields.io/badge/Tauri-2.0-blue)](https://tauri.app/)
[![React](https://img.shields.io/badge/React-19-61dafb)](https://react.dev/)
[![Rust](https://img.shields.io/badge/Rust-1.70+-orange)](https://www.rust-lang.org/)

## 🚀 What is OmniControl?

OmniControl is a **modern desktop application** that lets you control your computer using natural language. Give voice or text commands, and the AI agent will:

👁️ **See** your screen  
🧠 **Understand** what's happening  
🎯 **Plan** actions intelligently  
✅ **Execute** them safely with confirmation  
💾 **Learn** from past interactions  

## 🛠️ Tech Stack

### Desktop Framework
- **[Tauri 2.0](https://tauri.app/)** - Ultra-lightweight native desktop apps (3-10MB binaries)
- **[Rust](https://www.rust-lang.org/)** - Backend for system-level operations (mouse, keyboard, screen capture)

### Frontend
- **[React 19](https://react.dev/)** - Modern UI library with hooks
- **[TypeScript](https://www.typescriptlang.org/)** - Full type safety
- **[Tailwind CSS](https://tailwindcss.com/)** - Utility-first styling
- **[shadcn/ui](https://ui.shadcn.com/)** - Beautiful, accessible components
- **[Framer Motion](https://www.framer.com/motion/)** - Smooth animations
- **[Zustand](https://zustand-demo.pmnd.rs/)** - Lightweight state management

### AI & Backend
- **[Python Bridge](https://pyo3.rs/)** - PyO3 FFI for AI processing
- **[LangGraph](https://langchain-ai.github.io/langgraph/)** - Agent state machine
- **[Multiple LLM Providers](#configuration)** - Ollama (local), OpenAI, Anthropic, Google
- **[ChromaDB](https://www.trychroma.com/)** - Vector database for long-term memory
- **[EasyOCR](https://github.com/JaidedAI/EasyOCR)** - Screen text extraction
- **[faster-whisper](https://github.com/SYSTRAN/faster-whisper)** - Speech-to-text

## ✨ Features

### 🎨 Modern UI
- **Dark theme** with glass morphism effects
- **Real-time screen preview** in the app
- **Action log** with status indicators
- **Session info** with success rates
- **Smooth animations** and transitions
- **Responsive layout** (1024px+)

### 🤖 AI Agent
- **Multi-step planning** - Breaks complex tasks into steps
- **Screen understanding** - Sees and analyzes your screen
- **Memory** - Remembers past actions and learns from them
- **Security first** - Confirms dangerous actions before executing
- **Multiple providers** - Use local Ollama or cloud LLMs

### 🖱️ System Control
- **Mouse control** - Click, move, drag, scroll
- **Keyboard input** - Type text, press keys, hotkeys
- **Screen capture** - Fast cross-platform screenshots
- **OCR** - Extract text from screen
- **Voice** - Speech-to-text and text-to-speech

### 🔒 Security
- **Action classification** - Safe, caution, dangerous
- **Confirmation dialogs** - Review before risky actions
- **Supervised mode** - Always ask for confirmation
- **Prompt injection detection** - Protects against malicious inputs
- **Dangerous command blocking** - Prevents harmful operations

## 📦 Installation

### Prerequisites

- **Node.js** 18+ and npm
- **Rust** 1.70+ ([install](https://www.rust-lang.org/tools/install))
- **Python** 3.11+ (for AI agent)
- **Tauri dependencies** (Linux only):
  ```bash
  sudo apt install libwebkit2gtk-4.1-dev \
    build-essential \
    curl \
    wget \
    file \
    libxdo-dev \
    libssl-dev \
    libayatana-appindicator3-dev \
    librsvg2-dev
  ```

### Quick Start

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/omnicontrol.git
   cd omnicontrol
   ```

2. **Install frontend dependencies**
   ```bash
   npm install
   ```

3. **Install Python dependencies**
   ```bash
   cd python_bridge
   pip install -r requirements.txt
   cd ..
   ```

4. **Run in development mode**
   ```bash
   npm run tauri:dev
   ```

   This will:
   - Start the Vite dev server (hot reload)
   - Compile Rust (first time only)
   - Open the OmniControl window

### Build for Production

```bash
npm run tauri:build
```

Binaries will be in `src-tauri/target/release/bundle/`:
- **Windows**: `.msi` and `.exe` installers
- **Linux**: `.deb` and `.AppImage`
- **macOS**: `.app` and `.dmg`

## 🎮 Usage

### Main Interface

The UI is organized into **4 panels**:

1. **Agent Output** (top-left) - Chat-like conversation with the agent
2. **Action Log** (bottom-left) - Executed actions with status
3. **Screen Preview** (top-right) - Real-time screen capture
4. **Session Info** (bottom-right) - Stats and progress

### Sending Commands

1. Type a command in the **input area** at the bottom
2. Press **Enter** or click **Send** (gradient button)
3. The agent will:
   - Analyze your current screen
   - Plan the necessary actions
   - Execute them (with confirmation if needed)
   - Show results in the output panel

### Example Commands

```
"Open Chrome and go to github.com"
"Click on the Settings button"
"Type 'hello world' in the text field"
"Copy the selected text"
"Scroll down to see more content"
"Take a screenshot"
```

### Voice Commands (Coming Soon)

- Click the **microphone** button to start voice input
- Speak your command naturally
- The agent will transcribe and process it

## ⚙️ Configuration

Create a `.env` file in the project root:

```env
# Vision Provider
OMNI_VISION_PROVIDER=ollama
OMNI_VISION_MODEL=llava:latest
OMNI_VISION_API_KEY=  # Optional (for OpenAI/Anthropic)

# OCR
OMNI_OCR_PROVIDER=easyocr
OMNI_OCR_USE_GPU=false

# Voice
OMNI_TTS_PROVIDER=pyttsx3
OMNI_ELEVENLABS_API_KEY=  # Optional

# Agent
OMNI_MAX_STEPS=20
OMNI_TEMPERATURE=0.7
OMNI_REQUIRE_CONFIRMATION=true
```

### Supported Vision Providers

| Provider | Model | Local? | Quality |
|----------|-------|--------|---------|
| **Ollama** | llava, florence-2 | ✅ | Good |
| **OpenAI** | GPT-4o | ❌ | Excellent |
| **Anthropic** | Claude 3.5 Sonnet | ❌ | Excellent |
| **Google** | Gemini 1.5 Pro | ❌ | Very Good |

**Recommendation**: Use **Ollama** for privacy and offline use, or **GPT-4o** for best accuracy.

## 🏗️ Project Structure

```
omnicontrol/
├── src/                      # React frontend
│   ├── components/
│   │   ├── ui/              # shadcn/ui components
│   │   └── panels/          # Main UI panels
│   ├── store/               # Zustand state management
│   ├── types/               # TypeScript types
│   ├── lib/                 # Utilities
│   ├── App.tsx              # Main app component
│   └── main.tsx             # Entry point
│
├── src-tauri/               # Rust backend
│   ├── src/
│   │   ├── main.rs          # Tauri app entry
│   │   └── lib.rs           # Tauri commands
│   ├── Cargo.toml           # Rust dependencies
│   └── tauri.conf.json      # Tauri config
│
├── python_bridge/           # Python AI agent
│   ├── agent_bridge.py      # Main bridge class
│   └── requirements.txt     # Python dependencies
│
├── package.json             # Node.js dependencies
├── vite.config.ts           # Vite configuration
├── tailwind.config.js       # Tailwind configuration
└── tsconfig.json            # TypeScript configuration
```

## 🔧 Development

### Frontend Only (UI Development)

```bash
npm run dev
```

Opens Vite dev server at `http://localhost:1420` with hot reload.

### Rust Backend Only

```bash
cd src-tauri
cargo build
cargo run
```

### Python Bridge Testing

```bash
cd python_bridge
python agent_bridge.py
```

### Code Quality

```bash
# Frontend linting
npm run lint

# Rust linting
cd src-tauri
cargo clippy

# Python linting
cd python_bridge
ruff check .
```

## 📊 Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    User Interface                        │
│  React 19 + TypeScript + Tailwind + shadcn/ui           │
│  ┌──────────────┐  ┌──────────────┐                     │
│  │  Messages    │  │  Action Log  │                     │
│  └──────────────┘  └──────────────┘                     │
│  ┌──────────────┐  ┌──────────────┐                     │
│  │  Screen      │  │  Session     │                     │
│  │  Preview     │  │  Info        │                     │
│  └──────────────┘  └──────────────┘                     │
└──────────────────────┬──────────────────────────────────┘
                       │ Tauri IPC
┌──────────────────────▼──────────────────────────────────┐
│                   Rust Backend                           │
│  ┌─────────┐ ┌──────────┐ ┌──────────┐ ┌───────────┐   │
│  │ Mouse   │ │Keyboard  │ │ Screen   │ │ System    │   │
│  │ Control │ │ Control  │ │ Capture  │ │ Info      │   │
│  └─────────┘ └──────────┘ └──────────┘ └───────────┘   │
└──────────────────────┬──────────────────────────────────┘
                       │ PyO3 FFI
┌──────────────────────▼──────────────────────────────────┐
│                  Python AI Agent                         │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐   │
│  │ Vision   │ │ OCR      │ │ Memory   │ │ Voice    │   │
│  │ Analyzer │ │ Engine   │ │ (Chroma) │ │ STT/TTS  │   │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘   │
│  ┌──────────────────────────────────────────────────┐   │
│  │         LangGraph Agent (State Machine)          │   │
│  │  Receive → Analyze → Plan → Execute → Evaluate   │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

## 🔮 Roadmap

- [x] Modern Tauri + React UI
- [x] Rust system control backend
- [x] Python AI agent bridge
- [x] Screen capture and OCR
- [x] Multi-provider LLM support
- [x] Vector memory with ChromaDB
- [ ] Voice input/output integration
- [ ] Real LangGraph agent pipeline
- [ ] Settings panel
- [ ] Keyboard shortcuts
- [ ] Action history search
- [ ] Multi-monitor support
- [ ] Plugin system
- [ ] Mobile companion app

## 📝 License

MIT License - see [LICENSE](LICENSE) for details.

## 🙏 Acknowledgments

- [Tauri](https://tauri.app/) - Amazing desktop framework
- [LangChain](https://www.langchain.com/) - AI agent framework
- [shadcn/ui](https://ui.shadcn.com/) - Beautiful UI components
- All the open-source libraries that make this possible

---

**Built with ❤️ using Tauri + React + Rust + Python**
