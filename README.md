# llm-gui

A lightweight, native **GTK3 Control Center** for local `llama.cpp` setups on Linux – including optional service management for **Open WebUI**, **whisper.cpp**, **Piper TTS**, and **SearXNG**.

## Repository Structure

* `ui/llm-gui.ui` – Declarative GTK3 layout (GtkBuilder XML)
* `bin/llm-gui` – Python controller (GTK3 / PyGObject)
* `bin/llm-tray` – System tray applet
* `bin/llm-run` – Single-model wrapper for `llama-server`
* `bin/llm-router` – Multi-model router (`--models-preset`)
* `bin/whisper-run`, `bin/tts-run`, `bin/websearch-run` – Wrappers for optional companion services
* `install.sh` – Installer (`./install.sh` to copy, `./install.sh --dev` to symlink for development)

## Installation (Development via Symlinks)

```bash
./install.sh --dev
```

## Status

Initial baseline import prior to configuration externalization, English localization, and UI refinements.
