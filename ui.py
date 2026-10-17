from pathlib import Path
from queue import Queue, Empty
from threading import Thread, Event
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import webbrowser
import os
from tkinter import font as tkfont
from ttkbootstrap.widgets.tooltip import ToolTip

import ttkbootstrap
from PIL import Image, ImageTk, ImageOps

from converter import find_heic_files, convert_batch
from styles import configure_styles, COLOR_PAPER, COLOR_CHARCOAL, COLOR_GRAY, COLOR_ORANGE, COLOR_CTA_FILL, COLOR_YELLOW, COLOR_ERROR, COLOR_WARNING
from about import show_license_info

APP_NAME = "HEICAPNG"
APP_VERSION = "1.0.1"
KOFI_URL = "https://ko-fi.com/i/IA5P226SC1W"
BASE_DIR = Path(__file__).resolve().parent


ASSETS_DIR = BASE_DIR / "Assets"


def action_icon(filename, disabled=False, size=(112, 112)):
    """Fit the supplied artwork inside a common button image area."""
    with Image.open(ASSETS_DIR / filename) as source:
        artwork = source.convert("RGBA")
    artwork = artwork.crop(artwork.getbbox())
    artwork.thumbnail(size, Image.Resampling.LANCZOS)
    if filename in ("folder_icon.png", "play_icon.png"):
        # Render existing action artwork in brand neutrals; keep source PNGs intact.
        alpha = artwork.getchannel("A")
        artwork = ImageOps.colorize(ImageOps.grayscale(artwork), COLOR_CHARCOAL, COLOR_PAPER).convert("RGBA")
        artwork.putalpha(alpha)
    if disabled:
        alpha = artwork.getchannel("A")
        artwork = ImageOps.grayscale(artwork).convert("RGBA")
        artwork.putalpha(alpha.point(lambda value: int(value * 0.45)))
    return ImageTk.PhotoImage(artwork)


class HEICAPNGApp(ttkbootstrap.Window):
    def __init__(self):
        super().__init__(title=APP_NAME, themename="litera", size=(700, 590),
                         iconphoto=str(ASSETS_DIR / "binniguia.ico"))
        self.configure(background=COLOR_PAPER)
        self.minsize(700, 590)
        configure_styles()
        self.selected_folder = None
        self.heic_files = []
        self.events = Queue()
        self.running = False
        self.result = None
        self.state_name = "initial"
        self.icons = {
            "folder": action_icon("folder_icon.png"),
            "play": action_icon("play_icon.png", size=(48, 48)),
            "small_folder": action_icon("folder_icon.png", size=(36, 36)),
            "footer": action_icon("support_me_on_kofi_dark.png", size=(175, 34)),
            "badge": action_icon("support_me_on_kofi_badge_dark.png", size=(220, 80)),
            "taco": action_icon("taco.png", size=(110, 110)),
        }
        self.disabled_play = action_icon("play_icon.png", disabled=True, size=(48, 48))
        self.create_layout()
        self.protocol("WM_DELETE_WINDOW", self.close_window)
        self.after(75, self.poll_events)

    def create_layout(self):
        content = ttk.Frame(self, style="Paper.TFrame", padding=(24, 16))
        content.pack(fill="both", expand=True)
        ttk.Label(content, text=APP_NAME, style="Title.TLabel").pack(pady=(0, 12))
        self.action_area = ttk.Frame(content, style="Paper.TFrame")
        self.action_area.pack(fill="both", expand=True)
        ttk.Separator(self).pack(fill="x")
        footer = ttk.Frame(self, style="Paper.TFrame", padding=(18, 10))
        footer.pack(fill="x")
        for text, clickable in (("BinniGuia   |   ", False), ("Licencia y créditos", True), (f"   |   v{APP_VERSION}", False)):
            label = ttk.Label(footer, text=text, style="Footer.TLabel", cursor="hand2" if clickable else "")
            label.pack(side="left")
            if clickable:
                self.bind_link(label, lambda: show_license_info(self))
        self.kofi_button = self.kofi_link(footer, "footer")
        self.kofi_button.pack(side="right")
        self.render_state("initial")

    def bind_link(self, widget, command):
        widget.configure(cursor="hand2", takefocus=True)
        widget.bind("<Button-1>", lambda event: command())
        widget.bind("<Return>", lambda event: command())
        widget.bind("<space>", lambda event: command())

    def kofi_link(self, parent, image, style="Paper.TLabel"):
        label = ttk.Label(parent, image=self.icons[image], style=style)
        self.bind_link(label, lambda: webbrowser.open(KOFI_URL))
        return label

    def labeled_action(self, parent, title, subtitle, image, command, vertical=False, disabled=False):
        # Separate labels allow two font weights while retaining a real ttk button.
        button = ttk.Button(parent, style="Action.TButton", command=command)
        background = "#DEDAD4" if disabled else COLOR_YELLOW
        foreground = COLOR_GRAY if disabled else COLOR_CHARCOAL
        content = tk.Frame(button, background=background)
        content.pack(padx=28, pady=18)
        icon = tk.Label(content, image=image, background=background)
        icon.pack(side="top" if vertical else "left", padx=0 if vertical else (0, 8))
        words = tk.Frame(content, background=background)
        words.pack(side="top" if vertical else "left")
        tk.Label(words, text=title, font=("Segoe UI", 11, "bold"),
                 background=background, foreground=foreground).pack()
        tk.Label(words, text=subtitle, font=("Segoe UI", 10),
                 background=background, foreground=foreground).pack()
        def bind_children(widget):
            for child in widget.winfo_children():
                child.configure(takefocus=False, cursor="" if disabled else "hand2")
                child.bind("<Button-1>", lambda event: button.invoke())
                bind_children(child)
        bind_children(button)
        if disabled:
            button.state(["disabled"])
        return button

    def render_state(self, state):
        self.state_name = state
        for child in self.action_area.winfo_children():
            child.destroy()
        area = self.action_area
        if state == "initial":
            self.select_button = self.labeled_action(area, "Seleccionar carpeta", "Busca tus archivos .HEIC",
                self.icons["folder"], self.select_folder, vertical=True)
            self.select_button.pack(expand=True)
        elif state in ("selected", "running"):
            self.create_folder_row(area)
            if state == "selected":
                ttk.Label(area, text=f"{len(self.heic_files)} archivos HEIC encontrados", style="Heading.TLabel").pack(pady=(30, 20))
                self.convert_button = self.labeled_action(area, "Iniciar conversión", "Convierte a .PNG",
                    self.icons["play"] if self.heic_files else self.disabled_play,
                    self.start_conversion, disabled=not self.heic_files)
                self.convert_button.pack()
            else:
                ttk.Label(area, text="Convirtiendo...", style="Heading.TLabel").pack(pady=(28, 12))
                self.progress_bar = ttk.Progressbar(area, maximum=len(self.heic_files), style="Fire.Horizontal.TProgressbar")
                self.progress_bar.pack(fill="x", padx=24)
                self.numeric_progress = ttk.Label(area, text=f"0 / {len(self.heic_files)}", style="Heading.TLabel")
                self.numeric_progress.pack(pady=10)
                self.progress_label = ttk.Label(area, text=f"Procesados: 0 de {len(self.heic_files)}", style="Secondary.TLabel")
                self.progress_label.pack(pady=(16, 0))
        else:
            self.create_result(area)

    def create_folder_row(self, area):
        row = ttk.Frame(area, style="Folder.TFrame", padding=12)
        row.pack(fill="x", pady=(4, 0))
        ttk.Label(row, image=self.icons["small_folder"], style="Folder.TLabel").pack(side="left", padx=(0, 12))
        self.change_button = ttk.Button(row, text="...", width=3, command=self.select_folder)
        self.change_button.pack(side="right", padx=(12, 0))
        ToolTip(self.change_button, text="Cambiar carpeta")
        if self.running:
            self.change_button.state(["disabled"])
        text_area = ttk.Frame(row, style="Folder.TFrame")
        text_area.pack(side="left", fill="x", expand=True)
        ttk.Label(text_area, text="Carpeta seleccionada", style="FolderHeading.TLabel").pack(anchor="w")
        path_label = ttk.Label(text_area, style="Folder.TLabel")
        path_label.pack(fill="x")
        full_path = str(self.selected_folder)
        ToolTip(path_label, text=full_path, wraplength=650)
        def fit_path(event):
            font = tkfont.Font(font=path_label.cget("font") or "TkDefaultFont")
            text = full_path
            count = len(text)
            while count > 4 and font.measure(text) > event.width:
                count -= 1
                left = count // 3
                text = full_path[:left] + "…" + full_path[-(count-left):]
            path_label.configure(text=text)
        path_label.bind("<Configure>", fit_path)

    def create_result(self, area):
        result = self.result
        warning = bool(result.failed or result.skipped) or result.converted == 0
        all_failed = bool(result.failed) and result.converted == 0 and not result.skipped
        prefix = "Error" if all_failed else "Warning" if warning else "Success"
        row = ttk.Frame(area, style=f"{prefix}.TFrame", padding=12)
        row.pack(fill="x")
        ttk.Label(row, text="✕" if all_failed else "⚠" if warning else "✓", style=f"{prefix}Icon.TLabel").pack(side="left", padx=(0, 10))
        body = ttk.Frame(row, style=f"{prefix}.TFrame")
        body.pack(side="left", fill="x", expand=True)
        ttk.Label(body, text="Conversión terminada", style=f"{prefix}Heading.TLabel").pack(anchor="w")
        self.summary_text = f"{result.converted} archivos convertidos · {len(result.failed)} errores · {len(result.skipped)} omitidos"
        ttk.Label(body, text=self.summary_text, style=f"{prefix}.TLabel", wraplength=360).pack(anchor="w")
        if result.failed or result.skipped:
            link = ttk.Label(body, text="Ver detalles", style=f"{prefix}Link.TLabel")
            link.pack(anchor="w", pady=(3, 0))
            self.bind_link(link, lambda: self.show_summary(result, self.summary_text))
        self.explorer_button = ttk.Button(row, text="📂 Ver en el explorador", command=self.open_results)
        self.explorer_button.pack(side="right", padx=(8, 0))
        if not (self.selected_folder / "PNG").is_dir():
            self.explorer_button.state(["disabled"])
        cta_surface = tk.Canvas(area, background=COLOR_PAPER, highlightthickness=0)
        cta_surface.pack(fill="x", pady=12)
        card = ttk.Frame(cta_surface, style="CTA.TFrame")
        card_window = cta_surface.create_window(14, 12, window=card, anchor="nw")
        def layout_cta(event):
            width = event.width
            height = card.winfo_reqheight() + 24
            cta_surface.configure(height=height)
            cta_surface.itemconfigure(card_window, width=max(1, width-28))
            cta_surface.delete("border")
            x, y, right, bottom, radius = 2, 2, width-2, height-2, 16
            cta_surface.create_polygon(
                x+radius, y, right-radius, y, right, y, right, y+radius,
                right, bottom-radius, right, bottom, right-radius, bottom,
                x+radius, bottom, x, bottom, x, bottom-radius, x, y+radius, x, y,
                smooth=True, splinesteps=24, fill=COLOR_CTA_FILL,
                outline=COLOR_ORANGE, width=2, tags="border")
            cta_surface.tag_lower("border")
        cta_surface.bind("<Configure>", layout_cta)
        ttk.Label(card, text="¿Te sirvió HEICAPNG?", style="CTAHeading.TLabel").pack(pady=(0, 4))
        artwork = ttk.Frame(card, style="CTA.TFrame")
        artwork.pack()
        ttk.Label(artwork, image=self.icons["taco"], style="CTA.TLabel").pack(side="left", padx=(0, 10))
        ttk.Label(artwork, image=self.icons["badge"], style="CTA.TLabel").pack(side="left")
        ttk.Label(card, text="Invítame un taco", style="CTA.TLabel").pack(pady=(4, 0))
        self.bind_surface(cta_surface, lambda: webbrowser.open(KOFI_URL))
        restart = tk.Frame(area, background=COLOR_YELLOW, padx=28, pady=10,
                           highlightthickness=1, highlightbackground=COLOR_YELLOW, highlightcolor=COLOR_CHARCOAL)
        restart.pack()
        tk.Label(restart, text="↻ Nueva conversión", font=("Segoe UI", 11, "bold"),
                 background=COLOR_YELLOW, foreground=COLOR_CHARCOAL).pack()
        tk.Label(restart, text="Seleccionar otra carpeta", font=("Segoe UI", 11),
                 background=COLOR_YELLOW, foreground=COLOR_CHARCOAL).pack()
        self.bind_surface(restart, self.reset_workflow)

    def bind_surface(self, surface, command):
        """One keyboard stop; every child and empty part shares the action."""
        self.bind_link(surface, command)
        def bind_children(parent):
            for child in parent.winfo_children():
                child.configure(cursor="hand2", takefocus=False)
                child.bind("<Button-1>", lambda event: command())
                bind_children(child)
        bind_children(surface)

    def reset_workflow(self):
        self.selected_folder = None
        self.heic_files = []
        self.result = None
        self.render_state("initial")

    def open_results(self):
        try:
            os.startfile(self.selected_folder / "PNG")
        except OSError as error:
            messagebox.showerror("No se pudo abrir la carpeta", str(error), parent=self)

    def select_folder(self):
        folder = filedialog.askdirectory(parent=self)
        if not folder:
            return
        self.selected_folder = Path(folder)
        try:
            self.heic_files = find_heic_files(self.selected_folder)
        except OSError as error:
            self.heic_files = []
            messagebox.showerror("No se pudo leer la carpeta", str(error), parent=self)
        self.render_state("selected")

    def start_conversion(self):
        if self.running or not self.heic_files:
            return
        self.running = True
        self.render_state("running")
        Thread(target=self.run_conversion, args=(tuple(self.heic_files), self.selected_folder), daemon=True).start()

    def run_conversion(self, files, folder):
        try:
            result = convert_batch(files, folder, self.request_conflict,
                lambda done, total: self.events.put(("progress", (done, total))))
            self.events.put(("finished", result))
        except Exception as error:
            self.events.put(("fatal", str(error)))

    def request_conflict(self, source, destination):
        ready = Event()
        response = []
        self.events.put(("conflict", (source, destination, ready, response)))
        ready.wait()
        return response[0]

    def poll_events(self):
        try:
            while True:
                kind, data = self.events.get_nowait()
                if kind == "progress":
                    done, total = data
                    self.progress_bar.configure(value=done)
                    self.numeric_progress.configure(text=f"{done} / {total}")
                    self.progress_label.configure(text=f"Procesados: {done} de {total}")
                elif kind == "conflict":
                    self.show_conflict(*data)
                elif kind == "finished":
                    self.running = False
                    self.result = data
                    self.render_state("finished")
                elif kind == "fatal":
                    self.running = False
                    self.render_state("selected")
                    messagebox.showerror("Error de conversión", data, parent=self)
        except Empty:
            pass
        self.after(75, self.poll_events)

    def show_conflict(self, source, destination, ready, response):
        dialog = ttkbootstrap.Toplevel(self)
        dialog.title("El PNG ya existe")
        dialog.transient(self)
        dialog.resizable(False, False)
        frame = ttk.Frame(dialog, padding=24, style="Paper.TFrame")
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Ya existe un archivo en el destino", style="ConflictTitle.TLabel").pack(anchor="w")
        paths = ttk.Frame(frame, style="Paper.TFrame")
        paths.pack(fill="x", pady=18)
        for index, (label, path) in enumerate((("Origen:", source), ("Destino:", destination))):
            ttk.Label(paths, text=label, style="ConflictBold.TLabel").grid(row=index, column=0, sticky="nw", padx=(0, 4), pady=7)
            ttk.Label(paths, text=str(path), wraplength=490, style="Conflict.TLabel").grid(row=index, column=1, sticky="w", pady=7)
        remember = tk.BooleanVar(value=False)
        ttk.Checkbutton(frame, text="Aplicar a todos los conflictos de esta conversión", variable=remember,
                        style="Conflict.TCheckbutton").pack(pady=(0, 18))
        buttons = ttk.Frame(frame, style="Paper.TFrame")
        buttons.pack()
        def choose(action, apply=None):
            response.append((action, remember.get() if apply is None else apply))
            dialog.destroy()
            ready.set()
        for title, action in (("Sobrescribir", "overwrite"), ("Crear nombre único", "unique"), ("Saltar archivo", "skip")):
            ttk.Button(buttons, text=title, style="Conflict.TButton", command=lambda value=action: choose(value)).pack(side="left", padx=4)
        dialog.protocol("WM_DELETE_WINDOW", lambda: choose("skip", False))
        dialog.grab_set()
        dialog.focus_set()

    def show_summary(self, result, summary):
        dialog = ttkbootstrap.Toplevel(self)
        dialog.title("Resumen de conversión")
        dialog.transient(self)
        frame = ttk.Frame(dialog, padding=24, style="Paper.TFrame")
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Conversión terminada", style="DialogTitle.TLabel").pack(anchor="w")
        ttk.Label(frame, text=summary, style="Paper.TLabel").pack(pady=16)
        if result.failed or result.skipped:
            detail_frame = ttk.Frame(frame, style="Paper.TFrame")
            detail_frame.pack(fill="both", expand=True)
            details = tk.Text(detail_frame, width=72, height=12, wrap="word", background=COLOR_PAPER, foreground=COLOR_CHARCOAL)
            scrollbar = ttk.Scrollbar(detail_frame, command=details.yview)
            scrollbar.pack(side="right", fill="y")
            details.pack(side="left", fill="both", expand=True)
            details.configure(yscrollcommand=scrollbar.set)
            details.tag_configure("error", foreground=COLOR_ERROR)
            details.tag_configure("omitted", foreground=COLOR_WARNING)
            for name, reason in result.failed:
                details.insert("end", f"FALLÓ: {name}\nMotivo: {reason}\n\n", "error")
            for name in result.skipped:
                details.insert("end", f"OMITIDO: {name}\n\n", "omitted")
            details.configure(state="disabled")
        ttk.Button(frame, text="Cerrar", command=dialog.destroy).pack(pady=(16, 0))
        dialog.grab_set()

    def close_window(self):
        if self.running:
            messagebox.showinfo("Conversión en curso", "Espera a que termine la conversión para cerrar la aplicación.", parent=self)
        else:
            self.destroy()

