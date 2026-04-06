# 🚀 Quick Start Guide

## First Time Setup (5 minutes)

### 1. Install System Dependencies

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install -y \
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

**Fedora:**
```bash
sudo dnf install -y \
  webkit2gtk3-devel.x86_64 \
  openssl-devel \
  libappindicator-gtk3-devel \
  librsvg2-devel
```

**Arch Linux:**
```bash
sudo pacman -S --noconfirm \
  webkit2gtk \
  base-devel \
  curl \
  wget \
  openssl \
  appmenu-gtk-module \
  librsvg
```

### 2. Install Rust (if not installed)
```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
source $HOME/.cargo/env
```

### 3. Install Node.js (if not installed)
```bash
# Using nvm (recommended)
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash
nvm install 20
```

### 4. Setup Project
```bash
# Install all dependencies (frontend + Python)
npm run setup

# Or manually:
npm install
cd python_bridge
pip install -r requirements.txt
cd ..
```

### 5. Run Development Server
```bash
npm run tauri:dev
```

The app will open automatically with:
- Hot reload for frontend changes
- Rust backend running natively
- Python bridge ready for AI processing

## Optional: Install Ollama for Local AI

For **fully offline** AI processing:

```bash
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Pull a vision model
ollama pull llava
ollama pull florence2

# Start Ollama
ollama serve
```

Then set in `.env`:
```env
OMNI_VISION_PROVIDER=ollama
OMNI_VISION_MODEL=llava:latest
```

## Build Production Binary

```bash
npm run tauri:build
```

Find your installer in:
- **Windows**: `src-tauri/target/release/bundle/msi/`
- **Linux**: `src-tauri/target/release/bundle/deb/`
- **macOS**: `src-tauri/target/release/bundle/dmg/`

## Troubleshooting

### Tauri dependencies missing (Linux)
```bash
# Ubuntu/Debian
sudo apt install libwebkit2gtk-4.1-dev build-essential

# Check installation
tauri --version
```

### Python packages not found
```bash
cd python_bridge
pip install -r requirements.txt
python agent_bridge.py  # Test bridge
```

### Rust compilation errors
```bash
rustup update
cargo clean
npm run tauri:dev
```

### Port 1420 already in use
Edit `vite.config.ts` and change the port:
```typescript
server: {
  port: 1421,  // Change to available port
  strictPort: true,
}
```

## Next Steps

1. ✅ Test the UI with placeholder data
2. 🔧 Configure your AI provider in `.env`
3. 🤖 Connect the real agent pipeline
4. 🎯 Start controlling your desktop!

Need help? Open an issue on GitHub 🐛
