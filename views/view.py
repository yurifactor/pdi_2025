# views/view.py
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import cv2
import numpy as np

from .menu_bar import MenuBar


class ControlPanel(ttk.Frame):
    """Painel lateral com histórico de ações."""
    def __init__(self, master):
        super().__init__(master, padding=(8, 8, 8, 8))
        self.columnconfigure(0, weight=1)

        ttk.Label(self, text="Histórico de Ações", font=("Segoe UI", 10, "bold")).grid(row=0, column=0, sticky="w", pady=(0, 6))

        self.text = tk.Text(self, width=36, height=28, bg="#111111", fg="#FFFFFF",
                            insertbackground="#FFFFFF", relief="flat", wrap="word")
        self.text.grid(row=1, column=0, sticky="nsew")

        scroll = ttk.Scrollbar(self, command=self.text.yview)
        scroll.grid(row=1, column=1, sticky="ns")
        self.text.configure(yscrollcommand=scroll.set)
        self.text.configure(state="disabled")

    def add(self, msg: str):
        self.text.configure(state="normal")
        self.text.insert("end", f"> {msg}\n")
        self.text.see("end")
        self.text.configure(state="disabled")


class ImagePane(ttk.Frame):
    """Um painel com título e Label para exibir imagem."""
    def __init__(self, master, title="Imagem"):
        super().__init__(master, padding=(8, 8, 8, 8))
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        ttk.Label(self, text=title, font=("Segoe UI", 10, "bold")).grid(row=0, column=0, sticky="w", pady=(0, 6))

        self.canvas = tk.Canvas(self, bg="#000000", highlightthickness=0)
        self.canvas.grid(row=1, column=0, sticky="nsew")
        self._img_ref = None

    def _cv_to_tk(self, bgr, max_w, max_h):
        if bgr is None:
            return None
        h, w = bgr.shape[:2]
        scale = min(max_w / w, max_h / h, 1.0)
        new_w, new_h = int(w * scale), int(h * scale)
        resized = cv2.resize(bgr, (new_w, new_h), interpolation=cv2.INTER_AREA)
        rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        im = Image.fromarray(rgb)
        return ImageTk.PhotoImage(im)

    def show(self, bgr):
        self.canvas.delete("all")
        if bgr is None:
            self.canvas.create_text(150, 150, text="(sem imagem)", fill="white")
            self._img_ref = None
            return
        max_w = max(self.canvas.winfo_width(), 1)
        max_h = max(self.canvas.winfo_height(), 1)
        img_tk = self._cv_to_tk(bgr, max_w, max_h)
        self._img_ref = img_tk
        self.canvas.create_image(max_w / 2, max_h / 2, image=img_tk, anchor="center")

        # redimensionamento dinâmico
        self.canvas.bind("<Configure>", lambda e: self.show(bgr))


class MainView:
    """Janela principal do PDI Studio."""
    def __init__(self, root: tk.Tk, controller):
        self.root = root
        self.controller = controller

        # menu superior
        self.menu = MenuBar(root, controller)

        # layout principal
        self.root.rowconfigure(0, weight=1)
        self.root.columnconfigure(0, weight=1)

        container = ttk.Frame(root)
        container.grid(row=0, column=0, sticky="nsew")

        container.rowconfigure(0, weight=1)
        container.columnconfigure(0, weight=1)
        container.columnconfigure(1, weight=0)

        # área das imagens
        imgs = ttk.Frame(container)
        imgs.grid(row=0, column=0, sticky="nsew")
        imgs.rowconfigure(0, weight=1)
        imgs.columnconfigure(0, weight=1)
        imgs.columnconfigure(1, weight=1)

        self.left = ImagePane(imgs, "Original")
        self.left.grid(row=0, column=0, sticky="nsew")

        self.right = ImagePane(imgs, "Processada")
        self.right.grid(row=0, column=1, sticky="nsew")

        # painel lateral
        self.side = ControlPanel(container)
        self.side.grid(row=0, column=1, sticky="ns", padx=(6, 6))

        # barra inferior
        self.status = ttk.Label(root, text="Pronto", anchor="w")
        self.status.grid(row=1, column=0, sticky="ew", padx=6, pady=(0, 4))

    # API usada pelo controller
    def show_images_cv(self, original_bgr, processed_bgr):
        self.left.show(original_bgr)
        self.right.show(processed_bgr)

    def add_history(self, text: str):
        self.side.add(text)

    def set_status(self, text: str):
        self.status.configure(text=text)
