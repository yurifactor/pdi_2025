# views/adjust_window.py
import tkinter as tk
from tkinter import ttk


class AdjustWindow(tk.Toplevel):
    """
    Janela com sliders de Brilho e Contraste.
    Callbacks:
      - on_change(bright:int, contrast:int) -> pré-visualiza (chamado a cada movimento)
      - on_apply(bright:int, contrast:int)  -> aplica e fecha
      - on_reset()                          -> volta sliders para 0/0 e pré-visualiza
      - on_cancel()                         -> cancela sessão e fecha
    """
    def __init__(self, master, on_change, on_apply, on_reset, on_cancel):
        super().__init__(master)
        self.title("Ajuste de Brilho e Contraste")
        self.configure(bg="#222")
        self.resizable(False, False)

        self.on_change = on_change
        self.on_apply = on_apply
        self.on_reset = on_reset
        self.on_cancel = on_cancel

        frm = ttk.Frame(self, padding=12)
        frm.pack(fill="both", expand=True)

        # Brilho
        ttk.Label(frm, text="Brilho (-100 a 100)").grid(row=0, column=0, sticky="w")
        self.b_var = tk.IntVar(value=0)
        self.s_b = ttk.Scale(frm, from_=-100, to=100, orient="horizontal",
                             command=self._on_slider_b)
        self.s_b.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        self.lbl_b = ttk.Label(frm, text="0")
        self.lbl_b.grid(row=1, column=1, sticky="w", padx=(8, 0))

        # Contraste
        ttk.Label(frm, text="Contraste (-100 a 100)").grid(row=2, column=0, sticky="w")
        self.c_var = tk.IntVar(value=0)
        self.s_c = ttk.Scale(frm, from_=-100, to=100, orient="horizontal",
                             command=self._on_slider_c)
        self.s_c.grid(row=3, column=0, sticky="ew", pady=(0, 8))
        self.lbl_c = ttk.Label(frm, text="0")
        self.lbl_c.grid(row=3, column=1, sticky="w", padx=(8, 0))

        frm.columnconfigure(0, weight=1)

        # Botões
        btns = ttk.Frame(self)
        btns.pack(fill="x", padx=12, pady=(0, 12))
        ttk.Button(btns, text="Restaurar (0/0)", command=self._do_reset).pack(side="left")
        ttk.Button(btns, text="Aplicar", command=self._do_apply).pack(side="right")
        ttk.Button(btns, text="Cancelar", command=self._do_cancel).pack(side="right", padx=(0, 8))

        # fecha com X = cancelar
        self.protocol("WM_DELETE_WINDOW", self._do_cancel)

        # chama uma vez para desenhar estado inicial (0/0)
        self._notify_change()

    def _on_slider_b(self, _evt=None):
        val = int(round(self.s_b.get()))
        self.b_var.set(val)
        self.lbl_b.config(text=str(val))
        self._notify_change()

    def _on_slider_c(self, _evt=None):
        val = int(round(self.s_c.get()))
        self.c_var.set(val)
        self.lbl_c.config(text=str(val))
        self._notify_change()

    def _notify_change(self):
        if callable(self.on_change):
            self.on_change(self.b_var.get(), self.c_var.get())

    def _do_apply(self):
        if callable(self.on_apply):
            self.on_apply(self.b_var.get(), self.c_var.get())
        self.destroy()

    def _do_reset(self):
        self.b_var.set(0)
        self.c_var.set(0)
        self.s_b.set(0)
        self.s_c.set(0)
        self.lbl_b.config(text="0")
        self.lbl_c.config(text="0")
        if callable(self.on_reset):
            self.on_reset()

    def _do_cancel(self):
        if callable(self.on_cancel):
            self.on_cancel()
        self.destroy()
