# models/histogram_model.py
import cv2
import numpy as np


def _ensure_gray(bgr):
    """Garante imagem em escala de cinza (uint8)."""
    if bgr.ndim == 2:
        gray = bgr
    else:
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    if gray.dtype != np.uint8:
        gray = np.clip(gray, 0, 255).astype(np.uint8)
    return gray


def compute_gray_hist(img_bgr):
    """
    Calcula o histograma (256 bins) da imagem atual em cinza.
    Retorna: (gray_uint8, hist_256_int, is_binary)
    is_binary é True se os valores únicos forem subset de {0, 255}.
    """
    gray = _ensure_gray(img_bgr)
    hist = cv2.calcHist([gray], [0], None, [256], [0, 256]).ravel().astype(int)
    unique_vals = np.unique(gray)
    is_binary = set(unique_vals.tolist()).issubset({0, 255}) and len(unique_vals) <= 2
    return gray, hist, bool(is_binary)


def compute_original_and_equalized_hist(original_bgr):
    """
    Compatível com a janela de histograma original × equalizado:
    retorna (gray_original, hist_gray, equalizada, hist_eq).
    """
    gray = _ensure_gray(original_bgr)
    hist_g = cv2.calcHist([gray], [0], None, [256], [0, 256]).ravel().astype(int)
    eq = cv2.equalizeHist(gray)
    hist_e = cv2.calcHist([eq], [0], None, [256], [0, 256]).ravel().astype(int)
    return gray, hist_g, eq, hist_e
