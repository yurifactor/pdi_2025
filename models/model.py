# models/model.py
import cv2
from PIL import Image, ImageTk
import numpy as np
import os


class Model:
    def __init__(self):
        self.image = None          # imagem atual (BGR)
        self.original = None       # imagem original (BGR)

        # sessões temporárias p/ janelas com preview
        self._adjust_base = None      # brilho/contraste
        self._th_base = None          # limiar global
        self._post_base = None        # posterização RGB
        self._ath_base = None         # limiar adaptativo
        self._edge_base = None        # detecção de bordas

    # ========== Arquivo ==========
    def load_image(self, path: str):
        img = cv2.imread(path, cv2.IMREAD_UNCHANGED)
        if img is None:
            raise ValueError("Falha ao abrir imagem. Verifique o arquivo.")
        if img.ndim == 2:
            img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
        elif img.ndim == 3 and img.shape[2] == 4:
            img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
        self.original = img.copy()
        self.image = img.copy()
        return True

    def save_image(self, path: str) -> str:
        if self.image is None:
            raise ValueError("Nenhuma imagem carregada.")
        root, ext = os.path.splitext(path)
        if not ext:
            ext = ".png"
            path = root + ext
        path = os.path.abspath(os.path.normpath(path))
        img = self.image
        if img.dtype != np.uint8:
            img = np.clip(img, 0, 255).astype(np.uint8)
        ok = cv2.imwrite(path, img)
        if not ok or not os.path.exists(path):
            raise IOError(f"Falha ao salvar a imagem em: {path}")
        return path

    def reset_image(self):
        if self.original is None:
            return None
        self.image = self.original.copy()
        return True

    # ========== Helpers ==========
    def has_image(self) -> bool:
        return self.image is not None and self.original is not None

    # ========== Conversões ==========
    def convert_to_rgb(self):
        if self.image is None: return False
        if self.image.dtype != np.uint8:
            self.image = np.clip(self.image, 0, 255).astype(np.uint8)
        return True

    def convert_to_rgba(self):
        if self.image is None: return False
        bgra = cv2.cvtColor(self.image, cv2.COLOR_BGR2BGRA)
        bgra[:, :, 3] = 255
        self.image = cv2.cvtColor(bgra, cv2.COLOR_BGRA2BGR)
        return True

    def convert_to_gray(self):
        if self.image is None: return False
        gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        self.image = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        return True

    def convert_to_hsv(self):
        if self.image is None: return False
        hsv = cv2.cvtColor(self.image, cv2.COLOR_BGR2HSV)
        self.image = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
        return True

    def convert_to_lab(self):
        if self.image is None: return False
        lab = cv2.cvtColor(self.image, cv2.COLOR_BGR2LAB)
        self.image = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
        return True

    def convert_to_cmyk(self):
        if self.image is None: return False
        rgb = cv2.cvtColor(self.image, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
        R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        K = 1.0 - np.maximum.reduce([R, G, B])
        C = np.where(K < 1.0, (1.0 - R - K) / (1.0 - K + 1e-8), 0.0)
        M = np.where(K < 1.0, (1.0 - G - K) / (1.0 - K + 1e-8), 0.0)
        Y = np.where(K < 1.0, (1.0 - B - K) / (1.0 - K + 1e-8), 0.0)
        Rv = (1.0 - C) * (1.0 - K); Gv = (1.0 - M) * (1.0 - K); Bv = (1.0 - Y) * (1.0 - K)
        rgb_vis = np.dstack([Rv, Gv, Bv])
        self.image = cv2.cvtColor(np.clip(rgb_vis * 255.0, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
        return True

    # ========== Filtros ==========
    def equalize_histogram(self):
        if self.image is None: return False
        gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        eq = cv2.equalizeHist(gray)
        self.image = cv2.cvtColor(eq, cv2.COLOR_GRAY2BGR)
        return True

    # ========== Brilho/Contraste ==========
    def begin_brightness_contrast(self):
        if self.image is None: return False
        self._adjust_base = self.image.copy(); return True
    def preview_brightness_contrast(self, b: int, c: int):
        if self._adjust_base is None: return False
        alpha = 1.0 + (c / 100.0); beta = float(b)
        self.image = cv2.convertScaleAbs(self._adjust_base, alpha=alpha, beta=beta); return True
    def commit_brightness_contrast(self):
        if self._adjust_base is None: return False
        self._adjust_base = None; return True
    def cancel_brightness_contrast(self):
        if self._adjust_base is None: return False
        self.image = self._adjust_base; self._adjust_base = None; return True

    # ========== Limiarização Global ==========
    def _threshold_from_src(self, src_bgr: np.ndarray, thresh: int, invert: bool) -> np.ndarray:
        gray = cv2.cvtColor(src_bgr, cv2.COLOR_BGR2GRAY)
        ttype = cv2.THRESH_BINARY_INV if invert else cv2.THRESH_BINARY
        _, binary = cv2.threshold(gray, int(thresh), 255, ttype)
        return cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR)
    def begin_threshold(self):
        if self.image is None: return False
        self._th_base = self.image.copy(); return True
    def preview_threshold(self, thresh: int, invert: bool):
        if self._th_base is None: return False
        self.image = self._threshold_from_src(self._th_base, thresh, invert); return True
    def commit_threshold(self):
        if self._th_base is None: return False
        self._th_base = None; return True
    def cancel_threshold(self):
        if self._th_base is None: return False
        self.image = self._th_base; self._th_base = None; return True
    def apply_threshold_fixed(self, thresh: int, invert: bool = False):
        if self.image is None: return False
        self.image = self._threshold_from_src(self.image, thresh, invert); return True

    # ========== Posterização RGB ==========
    @staticmethod
    def _posterize_array(bgr: np.ndarray, levels: int) -> np.ndarray:
        levels = int(max(2, min(16, levels)))
        arr = bgr.astype(np.float32)
        q = np.rint(arr * (levels - 1) / 255.0)
        return (q * (255.0 / (levels - 1))).clip(0, 255).astype(np.uint8)
    def begin_posterize(self):
        if self.image is None: return False
        self._post_base = self.image.copy(); return True
    def preview_posterize(self, levels: int):
        if self._post_base is None: return False
        self.image = Model._posterize_array(self._post_base, levels); return True
    def commit_posterize(self):
        if self._post_base is None: return False
        self._post_base = None; return True
    def cancel_posterize(self):
        if self._post_base is None: return False
        self.image = self._post_base; self._post_base = None; return True
    def apply_posterize_fixed(self, levels: int):
        if self.image is None: return False
        self.image = Model._posterize_array(self.image, levels); return True

    # ========== Limiarização Adaptativa & Otsu ==========
    def _adaptive_from_src(self, src_bgr: np.ndarray, method: str, block: int, C: int, invert: bool) -> np.ndarray:
        block = int(block) | 1
        block = max(3, block)
        gray = cv2.cvtColor(src_bgr, cv2.COLOR_BGR2GRAY)
        m = cv2.ADAPTIVE_THRESH_GAUSSIAN_C if method.lower().startswith("g") else cv2.ADAPTIVE_THRESH_MEAN_C
        ttype = cv2.THRESH_BINARY_INV if invert else cv2.THRESH_BINARY
        binary = cv2.adaptiveThreshold(gray, 255, m, ttype, block, C)
        return cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR)
    def begin_adaptive_threshold(self):
        if self.image is None: return False
        self._ath_base = self.image.copy(); return True
    def preview_adaptive_threshold(self, method: str, block: int, C: int, invert: bool):
        if self._ath_base is None: return False
        self.image = self._adaptive_from_src(self._ath_base, method, block, C, invert); return True
    def commit_adaptive_threshold(self):
        if self._ath_base is None: return False
        self._ath_base = None; return True
    def cancel_adaptive_threshold(self):
        if self._ath_base is None: return False
        self.image = self._ath_base; self._ath_base = None; return True
    def apply_otsu(self, invert: bool = False):
        if self.image is None: return False
        gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        flag = cv2.THRESH_BINARY_INV if invert else cv2.THRESH_BINARY
        _, binary = cv2.threshold(gray, 0, 255, flag | cv2.THRESH_OTSU)
        self.image = cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR); return True

    # ========== Detecção de Bordas (Canny/Sobel/Laplaciano) ==========
    @staticmethod
    def _edges_from_src(src_bgr: np.ndarray, method: str, params: dict) -> np.ndarray:
        gray = cv2.cvtColor(src_bgr, cv2.COLOR_BGR2GRAY)

        if method == "canny":
            t1 = int(params.get("t1", 50))
            t2 = int(params.get("t2", 150))
            ap = int(params.get("aperture", 3))
            ap = 3 if ap not in (3, 5, 7) else ap
            l2 = bool(params.get("l2", True))
            ed = cv2.Canny(gray, t1, t2, apertureSize=ap, L2gradient=l2)

        elif method in ("sobelx", "sobely", "sobelmag"):
            ks = int(params.get("ksize", 3))
            ks = 3 if ks not in (1, 3, 5, 7) else ks
            sx = cv2.Sobel(gray, cv2.CV_16S, 1, 0, ksize=ks)
            sy = cv2.Sobel(gray, cv2.CV_16S, 0, 1, ksize=ks)
            if method == "sobelx":
                ed = cv2.convertScaleAbs(sx)
            elif method == "sobely":
                ed = cv2.convertScaleAbs(sy)
            else:
                mag = np.hypot(sx.astype(np.float32), sy.astype(np.float32))
                mag = np.clip(mag / (mag.max() + 1e-8) * 255.0, 0, 255).astype(np.uint8)
                ed = mag

        elif method == "laplacian":
            ks = int(params.get("ksize", 3))
            ks = 3 if ks not in (1, 3, 5, 7) else ks
            lap = cv2.Laplacian(gray, cv2.CV_16S, ksize=ks)
            ed = cv2.convertScaleAbs(lap)

        else:
            # padrão: Canny
            ed = cv2.Canny(gray, 50, 150, apertureSize=3, L2gradient=True)

        # retorna em BGR para exibir no canvas processado
        return cv2.cvtColor(ed, cv2.COLOR_GRAY2BGR)

    def begin_edges(self):
        if self.image is None: return False
        self._edge_base = self.image.copy(); return True

    def preview_edges(self, method: str, params: dict):
        if self._edge_base is None: return False
        self.image = Model._edges_from_src(self._edge_base, method, params); return True

    def commit_edges(self):
        if self._edge_base is None: return False
        self._edge_base = None; return True

    def cancel_edges(self):
        if self._edge_base is None: return False
        self.image = self._edge_base; self._edge_base = None; return True

    def apply_edges_fixed(self, method: str, params: dict):
        if self.image is None: return False
        self.image = Model._edges_from_src(self.image, method, params); return True
