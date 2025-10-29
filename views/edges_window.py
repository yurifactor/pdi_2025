# views/edges_window.py
import tkinter as tk
from tkinter import ttk


class EdgesWindow(tk.Toplevel):
    """
    Janela de Detecção de Bordas
    Métodos:
      - Canny (threshold1, threshold2, aperture, L2gradient)
      - Sobel X, Sobel Y, Sobel Magnitude (ksize)
      - Laplaciano (ksize)

    Callbacks:
      - on_change(method:str, params:dict)
      - on_apply(method:str, params:dict)
      - on_reset()
      - on_cancel()
    """
    def __init__(self, master, on_change, on_apply, on_reset, on_cancel):
        super().__init__(master)
        self.title("Detecção de Bordas")
        self.configure(bg="#222")
        self.resizable(False, False)

        self.on_change = on_change
        self.on_apply = on_apply
        self.on_reset = on_reset
        self.on_cancel = on_cancel

        frm = ttk.Frame(self, padding=12)
        frm.pack(fill="both", expand=True)

        # ===== Método =====
        ttk.Label(frm, text="Método:").grid(row=0, column=0, sticky="w")
        self.method_var = tk.StringVar(value="canny")
        methods = [("Canny", "canny"),
                   ("Sobel X", "sobelx"),
                   ("Sobel Y", "sobely"),
                   ("Sobel Magnitude", "sobelmag"),
                   ("Laplaciano", "laplacian")]
        row = 1
        for label, value in methods:
            ttk.Radiobutton(frm, text=label, value=value, variable=self.method_var,
                            command=self._notify).grid(row=row, column=0, sticky="w")
            row += 1

        # ===== Parâmetros: CANNY =====
        canny_box = ttk.LabelFrame(frm, text="Canny", padding=10)
        canny_box.grid(row=0, column=1, rowspan=3, sticky="nsew", padx=(12, 0))
        ttk.Label(canny_box, text="Threshold 1").grid(row=0, column=0, sticky="w")
        self.canny_t1 = tk.IntVar(value=50)
        self.canny_t1_scale = ttk.Scale(canny_box, from_=0, to=255, orient="horizontal",
                                        command=lambda _e: self._sync_scale_int(self.canny_t1, self.canny_t1_scale))
        self.canny_t1_scale.set(50)
        self.canny_t1_scale.grid(row=1, column=0, sticky="ew")
        self.canny_t1_lbl = ttk.Label(canny_box, text="50")
        self.canny_t1_lbl.grid(row=1, column=1, sticky="w", padx=(6, 0))

        ttk.Label(canny_box, text="Threshold 2").grid(row=2, column=0, sticky="w", pady=(8, 0))
        self.canny_t2 = tk.IntVar(value=150)
        self.canny_t2_scale = ttk.Scale(canny_box, from_=0, to=255, orient="horizontal",
                                        command=lambda _e: self._sync_scale_int(self.canny_t2, self.canny_t2_scale))
        self.canny_t2_scale.set(150)
        self.canny_t2_scale.grid(row=3, column=0, sticky="ew")
        self.canny_t2_lbl = ttk.Label(canny_box, text="150")
        self.canny_t2_lbl.grid(row=3, column=1, sticky="w", padx=(6, 0))

        ttk.Label(canny_box, text="Aperture").grid(row=4, column=0, sticky="w", pady=(8, 0))
        self.canny_ap = tk.IntVar(value=3)
        ap_frame = ttk.Frame(canny_box)
        ap_frame.grid(row=5, column=0, columnspan=2, sticky="w")
        for ap in (3, 5):
            ttk.Radiobutton(ap_frame, text=str(ap), value=ap, variable=self.canny_ap,
                            command=self._notify).pack(side="left")

        self.canny_l2 = tk.BooleanVar(value=True)
        ttk.Checkbutton(canny_box, text="L2 gradient", variable=self.canny_l2,
                        command=self._notify).grid(row=6, column=0, columnspan=2, sticky="w", pady=(8, 0))

        # ===== Parâmetros: SOBEL / LAPLACIAN =====
        deriv_box = ttk.LabelFrame(frm, text="Sobel / Laplaciano", padding=10)
        deriv_box.grid(row=3, column=1, rowspan=3, sticky="nsew", padx=(12, 0), pady=(12, 0))

        ttk.Label(deriv_box, text="Kernel (ímpar)").grid(row=0, column=0, sticky="w")
        self.ksize = tk.IntVar(value=3)
        ks_frame = ttk.Frame(deriv_box)
        ks_frame.grid(row=1, column=0, columnspan=2, sticky="w")
        for ks in (3, 5):
            ttk.Radiobutton(ks_frame, text=str(ks), value=ks, variable=self.ksize,
                            command=self._notify).pack(side="left")

        for c in range(2):
            frm.columnconfigure(c, weight=1)
        canny_box.columnconfigure(0, weight=1)
        deriv_box.columnconfigure(0, weight=1)

        # ===== Botões =====
        btns = ttk.Frame(self)
        btns.pack(fill="x", padx=12, pady=(0, 12))
        ttk.Button(btns, text="Restaurar", command=self._do_reset).pack(side="left")
        ttk.Button(btns, text="Aplicar", command=self._do_apply).pack(side="right")
        ttk.Button(btns, text="Cancelar", command=self._do_cancel).pack(side="right", padx=(0, 8))

        self.protocol("WM_DELETE_WINDOW", self._do_cancel)
        self._notify()

    def _sync_scale_int(self, var, scale):
        v = int(round(scale.get()))
        var.set(v)
        # atualiza rótulos de t1/t2
        if var is self.canny_t1: self.canny_t1_lbl.config(text=str(v))
        if var is self.canny_t2: self.canny_t2_lbl.config(text=str(v))
        self._notify()

    def _gather_params(self):
        method = self.method_var.get()
        params = {
            "t1": int(self.canny_t1.get()),
            "t2": int(self.canny_t2.get()),
            "aperture": int(self.canny_ap.get()),
            "l2": bool(self.canny_l2.get()),
            "ksize": int(self.ksize.get()),
        }
        return method, params

    def _notify(self):
        if callable(self.on_change):
            method, params = self._gather_params()
            self.on_change(method, params)

    def _do_apply(self):
        if callable(self.on_apply):
            method, params = self._gather_params()
            self.on_apply(method, params)
        self.destroy()

    def _do_reset(self):
        self.method_var.set("canny")
        self.canny_t1_scale.set(50);  self.canny_t1.set(50);  self.canny_t1_lbl.config(text="50")
        self.canny_t2_scale.set(150); self.canny_t2.set(150); self.canny_t2_lbl.config(text="150")
        self.canny_ap.set(3); self.canny_l2.set(True)
        self.ksize.set(3)
        if callable(self.on_reset): self.on_reset()

    def _do_cancel(self):
        if callable(self.on_cancel): self.on_cancel()
        self.destroy()
