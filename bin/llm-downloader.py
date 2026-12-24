"""Hugging Face GGUF model downloader dialog for llm-gui."""

import json
from pathlib import Path
import re
import shlex
import threading
import time
import urllib.parse
import urllib.request

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import GLib, GObject, Gtk

def _fmt_bytes(n: int) -> str:
    for u in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024.0:
            return f"{n:.1f} {u}"
        n /= 1024.0
    return f"{n:.1f} PB"

class ModelDownloadDialog(Gtk.Dialog):
    def __init__(self, parent_win: Gtk.Window, models_dir: Path, llama_cfg: dict, on_complete):
        super().__init__(title="Download Model from Hugging Face", transient_for=parent_win, flags=0)
        self.set_default_size(720, 480)
        self.models_dir = models_dir
        self.llama_cfg = llama_cfg
        self.on_complete = on_complete
        self._cancel_flag = False
        self._downloading = False
        self._repo_id = ""

        box = self.get_content_area()
        box.set_spacing(10)
        box.set_margin_start(14); box.set_margin_end(14)
        box.set_margin_top(12); box.set_margin_bottom(10)

        row_repo = Gtk.Box(spacing=8)
        row_repo.pack_start(Gtk.Label(label="HF Repo ID:"), False, False, 0)
        self.ent_repo = Gtk.Entry()
        self.ent_repo.set_placeholder_text("e.g. bartowski/Qwen2.5-Coder-32B-Instruct-GGUF")
        self.ent_repo.connect("activate", lambda *_: self._fetch_files())
        row_repo.pack_start(self.ent_repo, True, True, 0)
        self.btn_fetch = Gtk.Button(label="Fetch Files")
        self.btn_fetch.get_style_context().add_class("suggested-action")
        self.btn_fetch.connect("clicked", lambda *_: self._fetch_files())
        row_repo.pack_start(self.btn_fetch, False, False, 0)
        box.pack_start(row_repo, False, False, 0)

        self.files_store = Gtk.ListStore(bool, str, str, GObject.TYPE_INT64)
        self.files_tree = Gtk.TreeView(model=self.files_store)
        r_chk = Gtk.CellRendererToggle()
        r_chk.connect("toggled", self._on_file_toggled)
        c_sel = Gtk.TreeViewColumn("Select", r_chk, active=0)
        c_sel.set_sort_column_id(0)
        self.files_tree.append_column(c_sel)
        c_name = Gtk.TreeViewColumn("GGUF File", Gtk.CellRendererText(), text=1)
        c_name.set_expand(True)
        c_name.set_sort_column_id(1)
        self.files_tree.append_column(c_name)
        r_sz = Gtk.CellRendererText(); r_sz.set_property("xalign", 1.0)
        c_sz = Gtk.TreeViewColumn("Size", r_sz, text=2)
        c_sz.set_sort_column_id(3)
        self.files_tree.append_column(c_sz)

        sw = Gtk.ScrolledWindow(shadow_type=Gtk.ShadowType.IN)
        sw.add(self.files_tree)
        box.pack_start(sw, True, True, 0)

        grid = Gtk.Grid(row_spacing=6, column_spacing=10)
        grid.attach(Gtk.Label(label="Folder Name:", xalign=0), 0, 0, 1, 1)
        self.ent_folder = Gtk.Entry(hexpand=True)
        grid.attach(self.ent_folder, 1, 0, 1, 1)
        grid.attach(Gtk.Label(label="Description:", xalign=0), 0, 1, 1, 1)
        self.ent_desc = Gtk.Entry(hexpand=True)
        grid.attach(self.ent_desc, 1, 1, 1, 1)
        box.pack_start(grid, False, False, 0)

        self.pb_dl = Gtk.ProgressBar(show_text=True, text="Enter a Hugging Face repository ID and click Fetch Files.")
        box.pack_start(self.pb_dl, False, False, 0)

        self.btn_cancel = self.add_button("Close", Gtk.ResponseType.CANCEL)
        self.btn_start_dl = self.add_button("Download & Create Config", Gtk.ResponseType.OK)
        self.btn_start_dl.get_style_context().add_class("suggested-action")
        self.btn_start_dl.set_sensitive(False)
        self.btn_cancel.connect("clicked", self._on_cancel_clicked)
        self.btn_start_dl.connect("clicked", self._on_start_download)
        self.connect("delete-event", lambda *_: self._downloading)
        self.show_all()

    def _on_cancel_clicked(self, *_):
        if self._downloading:
            self._cancel_flag = True
            self.pb_dl.set_text("Cancelling download...")
        else:
            self.destroy()

    def _fetch_files(self):
        raw = re.sub(r"^https?://huggingface[.]co/", "", self.ent_repo.get_text().strip()).strip("/")
        if "/" not in raw:
            self.pb_dl.set_text("Please enter a valid repo ID in the format 'owner/repo-name'.")
            return
        self._repo_id = raw
        self.btn_fetch.set_sensitive(False)
        self.files_store.clear()
        self.pb_dl.set_text(f"Fetching file list from {raw}...")

        def worker():
            api_url = "https://huggingface" + f".co/api/models/{urllib.parse.quote(raw, safe='/')}?blobs=true"
            try:
                req = urllib.request.Request(api_url, headers={"User-Agent": "llm-cc/1.2"})
                with urllib.request.urlopen(req, timeout=15) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                ggufs = []
                for s in data.get("siblings", []):
                    fn = s.get("rfilename", "")
                    if fn.lower().endswith(".gguf"):
                        sz = s.get("size") or (s.get("lfs") or {}).get("size") or 0
                        ggufs.append((fn, int(sz)))
                ggufs.sort(key=lambda x: x[0].lower())
                GLib.idle_add(self._populate_files, ggufs)
            except Exception as exc:
                GLib.idle_add(self._fetch_failed, str(exc))

        threading.Thread(target=worker, daemon=True).start()

    def _fetch_failed(self, err: str):
        self.btn_fetch.set_sensitive(True)
        self.pb_dl.set_text(f"Error fetching repository: {err}")

    def _populate_files(self, ggufs: list[tuple[str, int]]):
        self.btn_fetch.set_sensitive(True)
        if not ggufs:
            self.pb_dl.set_text("No .gguf files found in this repository.")
            return
        for fn, sz in ggufs:
            self.files_store.append([False, fn, _fmt_bytes(sz) if sz > 0 else "Unknown", sz])
        self.pb_dl.set_text(f"Found {len(ggufs)} GGUF file(s). Select file(s) to download.")

    def _on_file_toggled(self, _renderer, path):
        clicked_fn = self.files_store[path][1]
        new_state = not self.files_store[path][0]
        is_mmproj = "mmproj" in clicked_fn.lower()

        if is_mmproj:
            for row in self.files_store:
                if "mmproj" in row[1].lower():
                    row[0] = False
            self.files_store[path][0] = new_state
        else:
            # Check if clicked file belongs to the currently selected primary model group
            split_m = re.match(r"^(.+)-[0-9]{5}-of-[0-9]{5}[.]gguf$", clicked_fn, flags=re.I)
            if not new_state and split_m:
                # Allow unchecking an individual split part if reloading a single missing file
                self.files_store[path][0] = False
            else:
                # Select this primary model (and its exact split parts) while clearing other primary models
                for row in self.files_store:
                    if "mmproj" not in row[1].lower():
                        row[0] = False
                if new_state:
                    if split_m:
                        exact_pat = re.compile(
                            r"^" + re.escape(split_m.group(1)) + r"-[0-9]{5}-of-[0-9]{5}[.]gguf$",
                            flags=re.I,
                        )
                        for row in self.files_store:
                            if exact_pat.match(row[1]):
                                row[0] = True
                    else:
                        self.files_store[path][0] = True

        selected = [row[1] for row in self.files_store if row[0]]
        self.btn_start_dl.set_sensitive(len(selected) > 0)

        if not selected:
            self.ent_folder.set_text("")
            self.ent_desc.set_text("")
            return

        ref = next((f for f in selected if "mmproj" not in f.lower()), selected[0])
        p_obj = Path(ref)
        base = re.sub(r"-[0-9]{5}-of-[0-9]{5}[.]gguf$|[.]gguf$", "", p_obj.name, flags=re.I)
        parts = [pt for pt in p_obj.parent.parts if pt not in (".", "")]
        prefix = parts[0] if parts else ""
        folder = f"{prefix}-{base}" if prefix and prefix.lower() not in base.lower() else base
        self.ent_folder.set_text(folder.lower())

        has_vis = any("mmproj" in f.lower() for f in selected)
        desc = f"{prefix}: {base}" if prefix else base
        self.ent_desc.set_text(f"{desc} (Vision)" if has_vis else desc)

    def _on_start_download(self, *_):
        selected = [(row[1], row[3]) for row in self.files_store if row[0]]
        folder_name = self.ent_folder.get_text().strip()
        if not selected or not folder_name:
            return
        target_dir = self.models_dir / folder_name
        target_dir.mkdir(parents=True, exist_ok=True)
        self._downloading = True; self._cancel_flag = False
        self.btn_start_dl.set_sensitive(False); self.btn_fetch.set_sensitive(False)
        self.btn_cancel.set_label("Cancel")

        def dl_worker():
            total_bytes = sum(sz for _, sz in selected if sz > 0)
            downloaded_all = 0; t0 = time.monotonic()
            try:
                for idx, (rfilename, expected_sz) in enumerate(selected, 1):
                    if self._cancel_flag:
                        raise RuntimeError("Download cancelled by user.")
                    url = "https://huggingface" + f".co/{self._repo_id}/resolve/main/{urllib.parse.quote(rfilename, safe='/')}"
                    dest = target_dir / Path(rfilename).name
                    req = urllib.request.Request(url, headers={"User-Agent": "llm-cc/1.2"})
                    with urllib.request.urlopen(req, timeout=30) as resp, open(dest, "wb") as out:
                        file_total = int(resp.headers.get("Content-Length") or expected_sz or 0)
                        while True:
                            if self._cancel_flag:
                                raise RuntimeError("Download cancelled by user.")
                            chunk = resp.read(1024 * 512)
                            if not chunk:
                                break
                            out.write(chunk)
                            downloaded_all += len(chunk)
                            speed = downloaded_all / max(0.1, time.monotonic() - t0)
                            denom = total_bytes if total_bytes > 0 else file_total
                            frac = min(1.0, downloaded_all / denom) if denom > 0 else 0.0
                            status = f"[{idx}/{len(selected)}] {Path(rfilename).name}: {_fmt_bytes(downloaded_all)}"
                            if denom > 0:
                                status += f" / {_fmt_bytes(denom)} ({frac*100:.1f}%)"
                            status += f" • {_fmt_bytes(int(speed))}/s"
                            GLib.idle_add(self._update_dl_progress, frac, status)

                conf_path = target_dir / "model.conf"
                if not conf_path.exists():
                    fields = {
                        "DESCRIPTION": self.ent_desc.get_text().strip() or folder_name,
                        "CTX_SIZE": str(self.llama_cfg.get("default_ctx_size", 32768)),
                        "TEMP": str(self.llama_cfg.get("default_temp", 0.7)),
                        "TOP_P": str(self.llama_cfg.get("default_top_p", 0.9)),
                        "TOP_K": str(self.llama_cfg.get("default_top_k", 40)),
                        "MIN_P": str(self.llama_cfg.get("default_min_p", 0.05)),
                        "CACHE_REUSE": str(self.llama_cfg.get("default_cache_reuse", 256)),
                        "EXTRA_ARGS": "",
                    }
                    conf_path.write_text("\n".join(f"{k}={shlex.quote(v)}" for k, v in fields.items()) + "\n", encoding="utf-8")
                GLib.idle_add(self._finish_download, folder_name, None)
            except Exception as exc:
                GLib.idle_add(self._finish_download, folder_name, str(exc))

        threading.Thread(target=dl_worker, daemon=True).start()

    def _update_dl_progress(self, frac: float, text: str):
        self.pb_dl.set_fraction(frac)
        self.pb_dl.set_text(text)

    def _finish_download(self, folder_name: str, err: str | None):
        self._downloading = False
        if err:
            self.pb_dl.set_text(f"Stopped: {err}")
            self.btn_start_dl.set_sensitive(True); self.btn_fetch.set_sensitive(True)
            self.btn_cancel.set_label("Close")
        else:
            self.on_complete(folder_name)
            self.destroy()
