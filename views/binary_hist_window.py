# views/binary_hist_window.py
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import cv2


class BinaryHistWindow(tk.Toplevel):
    """
    Janela que exibe a imagem atual (miniatura) e o histograma correspondente.
    Chame update(image_bgr, hist, is_binary) para atualizar.
    """
    def __init__(self, master, title="Imagem atual + Histograma"):
        super().__init__(master)
        self.title(title)
        self.configure(bg="#222")
        self.minsize(640, 360)

        main = ttk.Frame(self, padding=12)
        main.pack(fill="both", expand=True)

        # Pré-visualização da imagem
        self.preview_label = ttk.Label(main)
        self.preview_label.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        # Gráfico (matplotlib)
        self.fig = Figure(figsize=(5, 3), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.ax.set_title("Histograma (0..255)")
        self.ax.set_xlabel("Níveis de cinza")
        self.ax.set_ylabel("Contagem")
        self.canvas = FigureCanvasTkAgg(self.fig, master=main)
        self.canvas.get_tk_widget().grid(row=0, column=1, sticky="nsew")

        # layout responsivo
        main.columnconfigure(0, weight=1)
        main.columnconfigure(1, weight=2)
        main.rowconfigure(0, weight=1)

        self._tk_img = None  # manter referência

    def _to_tk(self, bgr, max_side=360):
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        h, w = rgb.shape[:2]
        scale = min(max_side / max(h, w), 1.0)
        if scale < 1.0:
            rgb = cv2.resize(rgb, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
        im = Image.fromarray(rgb)
        return ImageTk.PhotoImage(im)

    def update(self, image_bgr, hist, is_binary=False):
        # imagem
        self._tk_img = self._to_tk(image_bgr)
        self.preview_label.configure(image=self._tk_img)

        # histograma
        self.ax.clear()
        self.ax.set_title("Histograma (binária)" if is_binary else "Histograma (imagem atual)")
        self.ax.set_xlabel("Níveis de cinza")
        self.ax.set_ylabel("Contagem")
        self.ax.bar(np.arange(256), hist, width=1.0)
        self.ax.set_xlim(0, 255)
        self.fig.tight_layout()
        self.canvas.draw_idle()
