# views/posterize_window.py
import tkinter as tk
from tkinter import ttk


class PosterizeWindow(tk.Toplevel):
    """
    Posterização RGB (multissegmentada por canal).
    Controles:
      - Botões de opção: 2, 4, 8, 16 níveis
      - Aplicar / Restaurar / Cancelar
    Callbacks:
      - on_change(levels:int)
      - on_apply(levels:int)
      - on_reset()           -> volta p/ nível default (4)
      - on_cancel()
    """
    def __init__(self, master, on_change, on_apply, on_reset, on_cancel, initial_levels=4):
        super().__init__(master)
        self.title("Posterização RGB (por canal)")
        self.configure(bg="#222")
        self.resizable(False, False)

        self.on_change = on_change
        self.on_apply = on_apply
        self.on_reset = on_reset
        self.on_cancel = on_cancel

        frm = ttk.Frame(self, padding=12)
        frm.pack(fill="both", expand=True)

        ttk.Label(frm, text="Níveis por canal (tons):").grid(row=0, column=0, sticky="w", pady=(0, 6))

        self.levels_var = tk.IntVar(value=int(initial_levels))
        opts = [2, 4, 8, 16]
        row = 1
        for lv in opts:
            ttk.Radiobutton(
                frm, text=str(lv), value=lv, variable=self.levels_var,
                command=self._notify_change
            ).grid(row=row, column=0, sticky="w")
            row += 1

        # botões
        btns = ttk.Frame(self)
        btns.pack(fill="x", padx=12, pady=(0, 12))
        ttk.Button(btns, text="Restaurar (4 níveis)", command=self._do_reset).pack(side="left")
        ttk.Button(btns, text="Aplicar", command=self._do_apply).pack(side="right")
        ttk.Button(btns, text="Cancelar", command=self._do_cancel).pack(side="right", padx=(0, 8))

        self.protocol("WM_DELETE_WINDOW", self._do_cancel)

        # aplica estado inicial
        self._notify_change()

    def _notify_change(self):
        if callable(self.on_change):
            self.on_change(int(self.levels_var.get()))

    def _do_apply(self):
        if callable(self.on_apply):
            self.on_apply(int(self.levels_var.get()))
        self.destroy()

    def _do_reset(self):
        self.levels_var.set(4)
        if callable(self.on_reset):
            self.on_reset()

    def _do_cancel(self):
        if callable(self.on_cancel):
            self.on_cancel()
        self.destroy()
