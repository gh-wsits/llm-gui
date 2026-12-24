<p align="center">
  <img src="docs/logo.svg?v=2" alt="LLM Control Center Logo" width="88">
</p>

<h1 align="center">LLM Control Center (<code>llm-cc</code>)</h1>

<p align="center">
  A native, lightweight <strong>GTK3 Control Center</strong> for running local <code>llama.cpp</code> models and optional companion AI services on Linux.<br/>
  <em>Built in collaborative pair-programming with Gemini as AI co-developer and sparring partner.</em>
</p>

![LLM Control Center Main Window](docs/screenshot.png)

## Why LLM Control Center?

Running local LLMs with `llama.cpp` gives you full privacy, zero subscription costs, and complete control over quantization and context sizes—but managing CLI flags, switching between models, tracking unified memory/VRAM limits, and starting companion services (WebUI, speech-to-text, text-to-speech, private web search) quickly becomes tedious in multiple terminal windows.

**LLM Control Center (`llm-cc`)** brings everything into one clean, responsive desktop interface without heavy Electron overhead.

---

## Quick Start

1. **Install `llama.cpp`:** Make sure `llama-server` is installed and available in your `PATH` (or set its full path in `config.toml`).
2. **Clone & install `llm-cc`:**
   ```bash
   git clone https://github.com/gh-wsits/llm-cc.git
   cd llm-cc
   ./install.sh
   ```
   *(Developers: use `./install.sh --dev` to symlink files instead of copying them.)*
3. **Launch the app:** Ensure `~/.local/bin` is in your `PATH`, then open **LLM Control Center** from your application menu or run:
   ```bash
   llm-gui
   ```
4. **Download & start your first model:**
   * Click **Download Model**, enter a Hugging Face repository ID (e.g. `bartowski/Qwen2.5-Coder-32B-Instruct-GGUF`), click **Fetch Files**, select a `.gguf` file, and click **Download & Create Config**.
   * Select the new model in the list and click **Start Model**. Your OpenAI-compatible API is now live at `http://localhost:8080`.

---

## User Guide

### 1. Models & Built-in Hugging Face Downloader

* **Model Table:** Displays all model folders found in `models_dir` (default: `~/ai/models`), including their custom description, total file size on disk, configured context length, Vision support (`Yes` if an `*mmproj*.gguf` projector is present), and active runtime status.
* **Download Model:** Opens the integrated Hugging Face GGUF browser.
  * Sort files by **Select**, **GGUF File**, or numeric **Size** by clicking the column headers.
  * Selecting a split GGUF (e.g. `...-00001-of-00003.gguf`) automatically selects all matching parts; you can also add an `mmproj` Vision projector or uncheck individual parts to resume/reload specific files.
  * Automatically suggests a clean folder name and description and creates a ready-to-use `model.conf` once the download finishes.
* **Delete Model:** Safely removes the selected model folder after a confirmation prompt showing the exact path and freed disk space (blocked while that model is actively running).

<p align="center">
  <img src="docs/Download_Model.png" alt="Hugging Face GGUF Model Downloader" width="680">
</p>

### 2. Per-Model Configuration (`model.conf`)

Each model folder stores its own shell-compatible `model.conf` file. Selecting any model loads its parameters into the form; clicking **Save Config** writes them back immediately:

| Field | `model.conf` Key | Description |
| :--- | :--- | :--- |
| **Description** | `DESCRIPTION` | Friendly label shown in the model table (e.g. `32B Dense + Vision`). |
| **Context** | `CTX_SIZE` | Context window size in tokens (`-c`). Larger values increase KV-cache memory usage. |
| **Cache Reuse** | `CACHE_REUSE` | Minimum chunk size for prompt cache reuse (`--cache-reuse`, `0` disables). |
| **Temp** | `TEMP` | Sampling temperature (`--temp`). Lower (`0.1–0.3`) is more deterministic; higher (`0.7–1.0`) is more creative. |
| **Top-P / Top-K / Min-P** | `TOP_P`, `TOP_K`, `MIN_P` | Token sampling thresholds passed directly to `llama-server`. |
| **Extra Args** | `EXTRA_ARGS` | Additional model-specific `llama-server` flags (e.g. `--reasoning-budget 0` or `--image-max-tokens 2048`). |

### 3. Server Control & Segmented Memory Bar

* **Start Model (Single-Model Mode):** Launches `llama-server` (`llm-run`) with the exact parameters of the selected model and its Vision projector (if present).
* **Start Router (Multi-Model Router Mode):** Launches `llama-server --models-preset` (`llm-router`), dynamically generating a preset file for all models in `models_dir` so clients like Open WebUI can switch models on the fly.
* **Stop `<Model>` / Stop Router:** Cleanly terminates the running `llama-server` process group.
* **Segmented Memory & Swap Bar:**
  * **RAM (Blue):** Active operating system & application memory.
  * **VRAM/GTT (Purple):** GPU memory usage. On AMD Unified Memory (UMA / Strix Halo) systems, dynamic GTT allocations are separated from System RAM so memory is never counted twice.
  * **Free (Light Grey):** Remaining fast physical memory available before the kernel starts swapping.
  * **Reserve (Dark Grey):** Hardware/OS-reserved RAM (`MemTotal - GTT limit`) kept aside so your desktop stays responsive.
  * **Swap (Orange/Red):** Appears dynamically in the bar as soon as active swap is used—serving as an early visual warning before an Out-Of-Memory (OOM) kill occurs.

### 4. Companion Services & Live Logs

On the right side of the window, you can start or stop four optional local AI services independently. Hovering over any service label reveals its configured TCP port:

* **Piper Text-to-Speech (`tts-run`, default port `8082`):** Local FastAPI OpenAI-compatible `/v1/audio/speech` server powered by Piper ONNX voices. Uses `lingua-language-detector` to automatically switch voices sentence-by-sentence when responses mix languages (e.g. English and German).
* **Whisper Speech-to-Text (`whisper-run`, default port `8081`):** Wraps `whisper.cpp` (`whisper-server`) for fast local voice transcription.
* **Open WebUI (default port `3000`):** Web-based chat interface. Clicking the **Open WebUI** label opens `http://localhost:3000` in your default browser.
* **SearXNG Search (`websearch-run`, default port `8888`):** Self-hosted meta-search engine for privacy-preserving web search / RAG in Open WebUI.
* **Configure & Reload:**
  * **Configure** opens `~/.config/llm-gui/config.toml` in your default text editor.
  * **Reload** re-reads `config.toml` and refreshes the model list without restarting the application.
* **Live Logs:** Each component writes to its own tab (`llama-server`, `Open WebUI`, `Whisper Speech-to-Text`, `Piper Text-to-Speech`, `SearXNG Search`). Logs are read incrementally by byte offset and follow new output automatically—scrolling up pauses auto-follow until you scroll back down or click **Jump to Bottom**.

### 5. System Tray Applet (`llm-tray`) & Quit Safeguards

* Enable **Tray Icon** above the log tabs to launch `llm-tray` in your desktop panel.
* Left-clicking the tray icon focuses the existing **LLM Control Center** window (single-instance); right-clicking lets you toggle Router Mode or individual companion services without opening the main window.
* **Quit Protection:** Closing the last active monitor (either the main window when the tray is off, or quitting the tray when the window is closed) while `llama-server` or companion services are still running prompts you to **Stop All & Quit**, **Keep Running & Quit**, or **Cancel**.

---

## Configuration (`~/.config/llm-gui/config.toml`)

On first launch, `config/config.example.toml` is copied to `~/.config/llm-gui/config.toml`. You can customize paths, ports, default sampling values, and global `llama-server` flags (such as `-fa on -ngl 99`).

If you do not use one of the companion services, simply set `enabled = false` in its section—its switch and log tab will remain visible in a disabled state without cluttering your workflow:

```toml
[services.searxng]
enabled = false
```

---

## Command-Line Tools Overview

All components are modular and can also be invoked directly from the terminal or scripts:

| Command | Purpose |
| :--- | :--- |
| `llm-gui` | Launches the main GTK3 Control Center window (single-instance). |
| `llm-tray` | Launches the system tray applet synchronized via `~/.local/state/llm-ui`. |
| `llm-run <model-name>` | Starts `llama-server` for a single model directory using its `model.conf`. |
| `llm-router` | Generates a `--models-preset` INI file for all models and starts `llama-server` in router mode. |
| `tts-run` | Starts the multi-language Piper TTS FastAPI server. |
| `whisper-run` | Starts `whisper-server` with your configured Whisper GGML model. |
| `websearch-run` | Starts the local SearXNG instance (auto-provisioning `settings.yml` if needed). |

---

## Troubleshooting & FAQ

* **Why is VRAM usage higher than the `.gguf` file size on disk?**
  The `.gguf` file size only reflects the compressed model weights. At runtime, `llama-server` also allocates the **KV cache** for your configured `CTX_SIZE`, compute scratch buffers, and (for Vision models) the `mmproj` image encoder. Tip: adding `-ctk q8_0 -ctv q8_0` to `EXTRA_ARGS` (or `global_extra_args`) cuts KV-cache memory roughly in half with minimal quality impact.
* **What happens if I load a model that exceeds my free physical RAM/VRAM?**
  On Linux systems with Unified Memory (such as AMD Strix Halo), the kernel will start paging memory into **Swap** (indicated in orange/red on the memory bar), which slows token generation dramatically. If both physical RAM and Swap are exhausted, the Linux OOM killer will terminate `llama-server` (`Killed` in the log tab). Keep an eye on the **Free** segment before launching large models or high context sizes.
* **Dependencies for Companion Services:**
  * [`llama.cpp`](https://github.com/ggml-org/llama.cpp) (`llama-server`)
  * [Open WebUI](https://github.com/open-webui/open-webui)
  * [`whisper.cpp`](https://github.com/ggml-org/whisper.cpp) (`whisper-server`)
  * [Piper TTS](https://github.com/OHF-Voice/piper1-gpl) (`piper-tts`, `fastapi`, `uvicorn`, `lingua-language-detector`)
  * [SearXNG](https://github.com/searxng/searxng)

---

## License

[MIT](LICENSE)
