# views/adaptive_window.py
import tkinter as tk
from tkinter import ttk


class AdaptiveWindow(tk.Toplevel):
    """
    Thresholding Adaptativo (Mean/Gaussian) com pré-visualização.
    Controles:
      - Método: Média / Gaussiano
      - Tamanho do bloco (ímpar): 3..99
      - Offset C: -30..30
      - Inverter (checkbox)
      - Aplicar / Restaurar / Cancelar
    Callbacks:
      on_change(method:str, block:int, C:int, invert:bool)
      on_apply(method:str, block:int, C:int, invert:bool)
      on_reset()
      on_cancel()
    """
    def __init__(self, master, on_change, on_apply, on_reset, on_cancel,
                 initial_method="gaussian", initial_block=11, initial_C=2, initial_invert=False):
        super().__init__(master)
        self.title("Limiarização Adaptativa")
        self.configure(bg="#222")
        self.resizable(False, False)

        self.on_change = on_change
        self.on_apply = on_apply
        self.on_reset = on_reset
        self.on_cancel = on_cancel

        frm = ttk.Frame(self, padding=12)
        frm.pack(fill="both", expand=True)

        # Método
        ttk.Label(frm, text="Método:").grid(row=0, column=0, sticky="w")
        self.method_var = tk.StringVar(value=initial_method)
        ttk.Radiobutton(frm, text="Média", value="mean",     variable=self.method_var,
                        command=self._notify).grid(row=1, column=0, sticky="w")
        ttk.Radiobutton(frm, text="Gaussiano", value="gaussian", variable=self.method_var,
                        command=self._notify).grid(row=1, column=1, sticky="w")

        # Bloco
        ttk.Label(frm, text="Tamanho do bloco (ímpar)").grid(row=2, column=0, sticky="w", pady=(8, 0))
        self.block_var = tk.IntVar(value=int(initial_block))
        self.block_scale = ttk.Scale(frm, from_=3, to=99, orient="horizontal", command=self._on_block)
        self.block_scale.set(int(initial_block))
        self.block_scale.grid(row=3, column=0, columnspan=2, sticky="ew")
        self.block_lbl = ttk.Label(frm, text=str(int(initial_block)))
        self.block_lbl.grid(row=3, column=2, sticky="w", padx=(8, 0))

        # C
        ttk.Label(frm, text="Offset C (-30..30)").grid(row=4, column=0, sticky="w", pady=(8, 0))
        self.c_var = tk.IntVar(value=int(initial_C))
        self.c_scale = ttk.Scale(frm, from_=-30, to=30, orient="horizontal", command=self._on_c)
        self.c_scale.set(int(initial_C))
        self.c_scale.grid(row=5, column=0, columnspan=2, sticky="ew")
        self.c_lbl = ttk.Label(frm, text=str(int(initial_C)))
        self.c_lbl.grid(row=5, column=2, sticky="w", padx=(8, 0))

        # Inverter
        self.inv_var = tk.BooleanVar(value=bool(initial_invert))
        ttk.Checkbutton(frm, text="Inverter", variable=self.inv_var, command=self._notify)\
            .grid(row=6, column=0, sticky="w", pady=(8, 0))

        for col in range(2):
            frm.columnconfigure(col, weight=1)

        # Botões
        btns = ttk.Frame(self)
        btns.pack(fill="x", padx=12, pady=(0, 12))
        ttk.Button(btns, text="Restaurar (Gauss/11/C=2)", command=self._do_reset).pack(side="left")
        ttk.Button(btns, text="Aplicar", command=self._do_apply).pack(side="right")
        ttk.Button(btns, text="Cancelar", command=self._do_cancel).pack(side="right", padx=(0, 8))

        self.protocol("WM_DELETE_WINDOW", self._do_cancel)

        # Mostra prévia inicial
        self._notify()

    def _odd(self, v):  # força ímpar
        v = int(round(v))
        return v if v % 2 == 1 else v + 1

    def _on_block(self, _e=None):
        v = self._odd(self.block_scale.get())
        self.block_var.set(v)
        self.block_lbl.config(text=str(v))
        self._notify()

    def _on_c(self, _e=None):
        v = int(round(self.c_scale.get()))
        self.c_var.set(v)
        self.c_lbl.config(text=str(v))
        self._notify()

    def _notify(self):
        if callable(self.on_change):
            self.on_change(self.method_var.get(), self._odd(self.block_var.get()),
                           self.c_var.get(), self.inv_var.get())

    def _do_apply(self):
        if callable(self.on_apply):
            self.on_apply(self.method_var.get(), self._odd(self.block_var.get()),
                          self.c_var.get(), self.inv_var.get())
        self.destroy()

    def _do_reset(self):
        self.method_var.set("gaussian")
        self.block_var.set(11); self.block_scale.set(11); self.block_lbl.config(text="11")
        self.c_var.set(2); self.c_scale.set(2); self.c_lbl.config(text="2")
        self.inv_var.set(False)
        if callable(self.on_reset): self.on_reset()

    def _do_cancel(self):
        if callable(self.on_cancel): self.on_cancel()
        self.destroy()
