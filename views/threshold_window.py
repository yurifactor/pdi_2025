# views/threshold_window.py
import tkinter as tk
from tkinter import ttk


class ThresholdWindow(tk.Toplevel):
    """
    Limiarização Global:
      - Slider 0..255
      - Checkbox "Inverter"
      - Aplicar / Restaurar / Cancelar
    Callbacks:
      on_change(thresh:int, invert:bool)
      on_apply(thresh:int, invert:bool)
      on_reset()              -> define thresh=127, invert=False
      on_cancel()
    """
    def __init__(self, master, on_change, on_apply, on_reset, on_cancel,
                 initial_thresh=127, initial_invert=False):
        super().__init__(master)
        self.title("Limiarização Global")
        self.configure(bg="#222")
        self.resizable(False, False)

        self.on_change = on_change
        self.on_apply = on_apply
        self.on_reset = on_reset
        self.on_cancel = on_cancel

        frm = ttk.Frame(self, padding=12)
        frm.pack(fill="both", expand=True)

        ttk.Label(frm, text="Limiar (0–255)").grid(row=0, column=0, sticky="w")
        self.th_var = tk.IntVar(value=int(initial_thresh))
        self.s_th = ttk.Scale(frm, from_=0, to=255, orient="horizontal",
                              command=self._on_slider)
        self.s_th.set(int(initial_thresh))
        self.s_th.grid(row=1, column=0, sticky="ew")
        self.lbl_th = ttk.Label(frm, text=str(int(initial_thresh)))
        self.lbl_th.grid(row=1, column=1, sticky="w", padx=(8, 0))

        self.inv_var = tk.BooleanVar(value=bool(initial_invert))
        self.chk_inv = ttk.Checkbutton(frm, text="Inverter",
                                       variable=self.inv_var,
                                       command=self._on_toggle_inv)
        self.chk_inv.grid(row=2, column=0, sticky="w", pady=(8, 0))

        frm.columnconfigure(0, weight=1)

        btns = ttk.Frame(self)
        btns.pack(fill="x", padx=12, pady=(0, 12))
        ttk.Button(btns, text="Restaurar (127 / normal)", command=self._do_reset).pack(side="left")
        ttk.Button(btns, text="Aplicar", command=self._do_apply).pack(side="right")
        ttk.Button(btns, text="Cancelar", command=self._do_cancel).pack(side="right", padx=(0, 8))

        self.protocol("WM_DELETE_WINDOW", self._do_cancel)

        # aplica estado inicial na pré-visualização
        self._notify_change()

    def _on_slider(self, _evt=None):
        val = int(round(self.s_th.get()))
        self.th_var.set(val)
        self.lbl_th.config(text=str(val))
        self._notify_change()

    def _on_toggle_inv(self):
        self._notify_change()

    def _notify_change(self):
        if callable(self.on_change):
            self.on_change(self.th_var.get(), self.inv_var.get())

    def _do_apply(self):
        if callable(self.on_apply):
            self.on_apply(self.th_var.get(), self.inv_var.get())
        self.destroy()

    def _do_reset(self):
        self.th_var.set(127)
        self.s_th.set(127)
        self.lbl_th.config(text="127")
        self.inv_var.set(False)
        if callable(self.on_reset):
            self.on_reset()

    def _do_cancel(self):
        if callable(self.on_cancel):
            self.on_cancel()
        self.destroy()
