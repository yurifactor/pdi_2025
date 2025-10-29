# views/histogram_window.py
import tkinter as tk
from tkinter import ttk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class HistogramWindow(tk.Toplevel):
    """
    Janelinha com dois gráficos: Histograma Original (cinza) e Equalizado (cinza).
    Use update_histograms(hist_gray, hist_eq) para desenhar.
    """
    def __init__(self, master, title="Histograma (Original × Equalizado)"):
        super().__init__(master)
        self.title(title)
        self.configure(bg="#222")
        self.minsize(640, 360)

        # Figure do matplotlib
        self.fig = Figure(figsize=(7.5, 3.5), dpi=100)
        self.ax1 = self.fig.add_subplot(1, 2, 1)
        self.ax2 = self.fig.add_subplot(1, 2, 2)

        # Canvas do matplotlib dentro do Tkinter
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        widget = self.canvas.get_tk_widget()
        widget.pack(fill="both", expand=True, padx=8, pady=8)

        # Estética básica
        self._style_axes(self.ax1, "Original (Gray)")
        self._style_axes(self.ax2, "Equalizado (Gray)")

        # Botão fechar
        btns = ttk.Frame(self)
        btns.pack(fill="x", padx=8, pady=(0, 8))
        ttk.Button(btns, text="Fechar", command=self.destroy).pack(side="right")

    def _style_axes(self, ax, title):
        ax.set_facecolor("#181818")
        ax.set_title(title, color="#ddd")
        ax.tick_params(colors="#bbb")
        for spine in ax.spines.values():
            spine.set_color("#777")
        ax.set_xlim(0, 255)
        ax.set_xlabel("Nível (0–255)", color="#bbb")
        ax.set_ylabel("Frequência", color="#bbb")

    def update_histograms(self, hist_gray, hist_eq):
        # limpa e redesenha
        for ax in (self.ax1, self.ax2):
            ax.cla()

        self._style_axes(self.ax1, "Original (Gray)")
        self._style_axes(self.ax2, "Equalizado (Gray)")

        xs = list(range(256))
        self.ax1.plot(xs, hist_gray, linewidth=1.0)
        self.ax2.plot(xs, hist_eq, linewidth=1.0)

        self.fig.tight_layout()
        self.canvas.draw_idle()
