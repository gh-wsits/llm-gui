# llm-gui

A lightweight, native **GTK3 Control Center** for managing local `llama.cpp` models and optional companion AI services on Linux.

Built with strict separation between declarative UI (`ui/llm-gui.ui`) and Python controller logic (`bin/llm-gui`), requiring **zero external Python packages** beyond standard `PyGObject` (`python-gobject` + `gtk3`).

![LLM Control Center Screenshot](docs/screenshot.png)

## Features

* **Single-Model & Multi-Model Router Modes:** Launch `llama-server` with a single model (`llm-run`) or dynamically switch between all models via `--models-preset` (`llm-router`), including automatic `*mmproj*.gguf` Vision projector detection.
* **Per-Model Configuration (`model.conf`):** Edit and save `CTX_SIZE`, `TEMP`, `TOP_P`, `TOP_K`, `MIN_P`, `CACHE_REUSE`, descriptions, and custom `EXTRA_ARGS` directly in the UI.
* **Companion Service Toggles:** Start/stop **Open WebUI**, **whisper.cpp** (`whisper-server`), **Piper TTS** (with automatic sentence-level language switching via `lingua`), and **SearXNG**. Unused services can be hidden in `config.toml`.
* **Incremental Live Logs:** Dedicated log tabs per service with incremental byte-offset reading, smart auto-follow (pauses automatically when scrolling up), and word wrapping.
* **Unified Memory & Swap Bar:** GParted-style segmented memory bar tracking System RAM, GPU VRAM/GTT (with AMD UMA/Strix Halo support), OS reserve, and active Swap usage.
* **System Tray Applet (`llm-tray`):** Toggle directly from the UI (`Tray Icon`), quick-switch services from your tray, and get a safety prompt before closing the last active monitor while models or services are still running.
* **Centralized Configuration:** All paths, ports, defaults, and service commands live in `~/.config/llm-gui/config.toml` (auto-created on first launch).

## Requirements

* **Linux** with **Python 3.11+** and **GTK 3** (`python-gobject`, `gtk3`)
* [`llama.cpp`](https://github.com/ggml-org/llama.cpp) (`llama-server` in your `PATH` or configured in `config.toml`)
* *Optional companion services:*
  * [Open WebUI](https://github.com/open-webui/open-webui)
  * [`whisper.cpp`](https://github.com/ggml-org/whisper.cpp) (`whisper-server`)
  * [Piper TTS](https://github.com/OHF-Voice/piper1-gpl) + `fastapi`, `uvicorn`, `lingua-language-detector`
  * [SearXNG](https://github.com/searxng/searxng)


## Installation

```bash
git clone https://github.com/gh-wsits/llm-gui.git
cd llm-gui
./install.sh
```

For active development, use `./install.sh --dev` to create symlinks instead of copying files.

Ensure `~/.local/bin` is in your `PATH`, then launch via your application menu (**LLM Control Center**) or terminal:

```bash
llm-gui
```

## Model Directory Layout

Place each GGUF model in its own subdirectory under `models_dir` (default: `~/ai/models`):

```text
~/ai/models/
├── qwen3-coder-30b/
│   ├── Qwen3-Coder-30B-A3B-Instruct-Q4_K_M.gguf
│   └── model.conf
└── gemma-3-27b-vision/
    ├── gemma-3-27b-it-Q4_K_M.gguf
    ├── mmproj-gemma-3-27b-it-f16.gguf
    └── model.conf
```

### Example `model.conf`

`model.conf` files are standard shell-compatible `KEY=VALUE` files created automatically when saving in the UI:

```bash
DESCRIPTION='27B General Knowledge & Vision'
CTX_SIZE=32768
TEMP=0.7
TOP_P=0.9
TOP_K=40
MIN_P=0.05
CACHE_REUSE=256
EXTRA_ARGS='--reasoning-budget 0'
```

## Configuration (`~/.config/llm-gui/config.toml`)

On first run, `config/config.example.toml` is copied to `~/.config/llm-gui/config.toml`. Set `enabled = false` under `[services.<name>]` to hide any companion service you do not use.

## License

[MIT](LICENSE)
