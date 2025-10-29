# views/image_panel.py
import tkinter as tk
import cv2
from PIL import Image, ImageTk
import numpy as np


class ImagePanel(tk.Frame):
    """
    Painel com título + Canvas para exibição com 'fit to panel' (sem flicker).
    - Debounce no <Configure>
    - Letterbox centralizado
    - Força redesenho quando a imagem muda
    - Clique do mouse: mapeia para coordenada da imagem e devolve valores via callback
    """
    def __init__(self, master, title="Imagem", allow_upscale=False, debounce_ms=60, on_pixel=None):
        super().__init__(master, bg="#1e1e1e")
        self._cv_src = None
        self._photo = None
        self._allow_upscale = allow_upscale
        self._debounce_ms = debounce_ms
        self._pending_after = None
        self._last_drawn = (0, 0)   # (largura, altura) do canvas na última renderização
        self._fit_box = (0, 0, 0, 0)  # (x0, y0, new_w, new_h)
        self._on_pixel = on_pixel     # callback(info_dict) ou None

        # Cabeçalho
        self.title = tk.Label(self, text=title, fg="#ddd", bg="#1e1e1e",
                              font=("Segoe UI", 10, "bold"))
        self.title.pack(anchor="w", padx=8, pady=(8, 4))

        # Container fixo do canvas
        self.viewer = tk.Frame(self, bg="#000")
        self.viewer.pack(expand=True, fill="both", padx=8, pady=8)
        self.viewer.update_idletasks()
        self.viewer.pack_propagate(False)

        # Canvas onde desenhamos a imagem ajustada
        self.canvas = tk.Canvas(self.viewer, bg="#000", highlightthickness=0)
        self.canvas.pack(expand=True, fill="both")

        # Eventos
        self.canvas.bind("<Configure>", self._on_resize)
        self.canvas.bind("<Button-1>", self._on_click)

    # ===== API pública =====
    def set_cv_image(self, cv_img):
        """
        Define a imagem fonte (BGR) e renderiza ajustando ao painel.
        Invalida o cache de tamanho para forçar redesenho mesmo que o canvas
        não tenha mudado de dimensão.
        """
        self._cv_src = cv_img
        self._last_drawn = (-1, -1)  # força redraw
        self._render_fit()

    def clear(self):
        self._cv_src = None
        self._photo = None
        self.canvas.delete("all")
        self._last_drawn = (0, 0)
        self._fit_box = (0, 0, 0, 0)

    # ===== Internos =====
    def _on_resize(self, _event):
        # debounce para evitar múltiplos renders durante o resize
        if self._pending_after is not None:
            self.after_cancel(self._pending_after)
        self._pending_after = self.after(self._debounce_ms, self._render_fit)

    def _render_fit(self):
        self._pending_after = None
        if self._cv_src is None:
            self.canvas.delete("all")
            self._last_drawn = (0, 0)
            self._fit_box = (0, 0, 0, 0)
            return

        avail_w = max(self.canvas.winfo_width(), 1)
        avail_h = max(self.canvas.winfo_height(), 1)

        # evita redesenho só quando NADA mudou (canvas igual e já havia imagem)
        if (avail_w, avail_h) == self._last_drawn and self._photo is not None:
            return
        self._last_drawn = (avail_w, avail_h)

        h, w = self._cv_src.shape[:2]
        scale = min(avail_w / w, avail_h / h)
        if not self._allow_upscale:
            scale = min(scale, 1.0)
        new_w = max(1, int(w * scale))
        new_h = max(1, int(h * scale))

        interp = cv2.INTER_AREA if scale < 1.0 else cv2.INTER_LINEAR
        resized = cv2.resize(self._cv_src, (new_w, new_h), interpolation=interp)

        rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(rgb)
        self._photo = ImageTk.PhotoImage(pil_img)

        self.canvas.delete("all")
        x0 = (avail_w - new_w) // 2
        y0 = (avail_h - new_h) // 2
        self.canvas.create_image(x0, y0, anchor="nw", image=self._photo)
        self._fit_box = (x0, y0, new_w, new_h)

    def _on_click(self, event):
        """Mapeia clique do mouse em (x,y) do canvas para (ix,iy) da imagem e retorna valores."""
        if self._cv_src is None:
            return
        x0, y0, new_w, new_h = self._fit_box
        if new_w <= 0 or new_h <= 0:
            return

        mx, my = event.x, event.y
        # verifica se o clique está dentro da área da imagem renderizada
        if not (x0 <= mx < x0 + new_w and y0 <= my < y0 + new_h):
            return

        src_h, src_w = self._cv_src.shape[:2]
        # mapeia canvas -> imagem
        ix = int((mx - x0) * src_w / new_w)
        iy = int((my - y0) * src_h / new_h)
        ix = max(0, min(src_w - 1, ix))
        iy = max(0, min(src_h - 1, iy))

        # Coleta valores
        b, g, r = [int(v) for v in self._cv_src[iy, ix]]
        R, G, B = r, g, b

        one = np.array([[[b, g, r]]], dtype=np.uint8)  # 1x1 BGR

        L = int(cv2.cvtColor(one, cv2.COLOR_BGR2GRAY)[0, 0])

        hsv = cv2.cvtColor(one, cv2.COLOR_BGR2HSV)[0, 0]
        H, S, V = int(hsv[0]), int(hsv[1]), int(hsv[2])

        lab = cv2.cvtColor(one, cv2.COLOR_BGR2LAB)[0, 0]
        Lc, a, b2 = int(lab[0]), int(lab[1]), int(lab[2])

        # CMYK (aproximação a partir de RGB 0..255)
        rf, gf, bf = R / 255.0, G / 255.0, B / 255.0
        K = 1.0 - max(rf, gf, bf)
        if K < 1.0:
            C = (1.0 - rf - K) / (1.0 - K + 1e-8)
            M = (1.0 - gf - K) / (1.0 - K + 1e-8)
            Y = (1.0 - bf - K) / (1.0 - K + 1e-8)
        else:
            C = M = Y = 0.0
        Ci, Mi, Yi, Ki = int(round(C * 100)), int(round(M * 100)), int(round(Y * 100)), int(round(K * 100))

        info = {
            "x": ix, "y": iy,
            "BGR": (b, g, r),
            "RGB": (R, G, B),
            "L": L,
            "HSV": (H, S, V),
            "LAB": (Lc, a, b2),
            "CMYK": (Ci, Mi, Yi, Ki)
        }
        if callable(self._on_pixel):
            self._on_pixel(info)
