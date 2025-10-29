# controllers/controller.py
import tkinter as tk
from tkinter import filedialog, messagebox
from models.model import Model
from models.histogram_model import compute_original_and_equalized_hist, compute_gray_hist
from views.view import MainView
from views.histogram_window import HistogramWindow
from views.adjust_window import AdjustWindow
from views.threshold_window import ThresholdWindow
from views.posterize_window import PosterizeWindow
from views.adaptive_window import AdaptiveWindow
from views.binary_hist_window import BinaryHistWindow
from views.edges_window import EdgesWindow
from views.theme import apply_theme


class Controller:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("PDI Studio")
        apply_theme(self.root)

        self.model = Model()
        self.view = MainView(self.root, self)

        self._hist_win = None
        self._adj_win = None
        self._th_win = None
        self._post_win = None
        self._ath_win = None
        self._bin_hist_win = None
        self._edge_win = None

        self.root.bind("<Control-o>", lambda e: self.open_image())
        self.root.bind("<Control-s>", lambda e: self.save_image())
        self.root.bind("<Control-r>", lambda e: self.reset_image())

        self.view.add_history("Aplicativo iniciado")

    # --------------------------------------------------
    def _refresh_view(self, ok_msg=None):
        if not self.model.has_image():
            return
        self.view.show_images_cv(self.model.original, self.model.image)
        if ok_msg:
            self.view.add_history(ok_msg)
            self.view.set_status(ok_msg)

    # -------------------- Arquivo ----------------------
    def open_image(self):
        path = filedialog.askopenfilename(
            title="Abrir imagem",
            filetypes=[("Imagens", "*.png *.jpg *.jpeg *.bmp *.tif *.tiff")]
        )
        if not path:
            return
        try:
            self.model.load_image(path)
            self._refresh_view(f"Abrir imagem: {path}")
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível abrir a imagem:\n{e}")

    def save_image(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg;*.jpeg"),
                       ("BMP", "*.bmp"), ("TIFF", "*.tif;*.tiff")],
            title="Salvar imagem como"
        )
        if not path:
            return
        try:
            saved = self.model.save_image(path)
            self.view.add_history(f"Imagem salva: {saved}")
            self.view.set_status("Imagem salva com sucesso")
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def reset_image(self):
        if not self.model.reset_image():
            messagebox.showinfo("Info", "Nenhuma imagem carregada.")
            return
        self._refresh_view("Imagem restaurada")

    # ------------------ Exportar PDF -------------------
    def export_report_pdf(self):
        """Gera um relatório PDF contendo: capa, original, processada e gráficos (histogramas)."""
        if not self.model.has_image():
            messagebox.showinfo("Exportar", "Carregue uma imagem primeiro.")
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF", "*.pdf")],
            title="Exportar relatório em PDF"
        )
        if not path:
            return

        try:
            import matplotlib
            matplotlib.use("Agg")  # backend não interativo (seguro no Tk)
            import matplotlib.pyplot as plt
            from matplotlib.backends.backend_pdf import PdfPages
            import numpy as np
            import cv2
            import datetime as _dt

            def bgr2rgb(img_bgr):
                return cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)

            orig = self.model.original.copy()
            proc = self.model.image.copy()

            # --- histogramas (já temos utilitários no projeto)
            _, hist_g_orig, _, hist_eq_orig = compute_original_and_equalized_hist(orig)
            _, hist_proc, _is_bin = compute_gray_hist(proc)

            with PdfPages(path) as pdf:
                # CAPA
                fig = plt.figure(figsize=(8.27, 11.69))  # A4 retrato em polegadas
                fig.suptitle("Relatório PDI Studio", fontsize=22, fontweight="bold")
                plt.axis("off")
                txt = (
                    f"Data/Hora: {_dt.datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n"
                    f"Conteúdo:\n"
                    f" • Imagem Original\n"
                    f" • Imagem Processada\n"
                    f" • Histogramas (Original, Equalizado, Processada)\n"
                )
                plt.text(0.1, 0.8, txt, fontsize=12, va="top")
                pdf.savefig(fig, bbox_inches="tight")
                plt.close(fig)

                # ORIGINAL
                fig = plt.figure(figsize=(11.69, 8.27))  # A4 paisagem
                plt.imshow(bgr2rgb(orig))
                plt.title("Imagem Original")
                plt.axis("off")
                pdf.savefig(fig, bbox_inches="tight")
                plt.close(fig)

                # PROCESSADA
                fig = plt.figure(figsize=(11.69, 8.27))
                plt.imshow(bgr2rgb(proc))
                plt.title("Imagem Processada")
                plt.axis("off")
                pdf.savefig(fig, bbox_inches="tight")
                plt.close(fig)

                # COMPARATIVO lado a lado
                fig, axes = plt.subplots(1, 2, figsize=(11.69, 8.27))
                axes[0].imshow(bgr2rgb(orig)); axes[0].set_title("Original"); axes[0].axis("off")
                axes[1].imshow(bgr2rgb(proc)); axes[1].set_title("Processada"); axes[1].axis("off")
                fig.suptitle("Comparativo", fontsize=16, fontweight="bold")
                pdf.savefig(fig, bbox_inches="tight")
                plt.close(fig)

                # HISTOGRAMAS
                # 1) Original (cinza) vs Equalizado
                fig, ax = plt.subplots(1, 1, figsize=(11.69, 4.5))
                ax.plot(hist_g_orig, label="Original (Gray)")
                ax.plot(hist_eq_orig, label="Equalizado", linestyle="--")
                ax.set_title("Histograma - Original vs Equalizado")
                ax.set_xlabel("Níveis de Cinza"); ax.set_ylabel("Contagem")
                ax.legend(); ax.grid(True, alpha=0.3)
                pdf.savefig(fig, bbox_inches="tight")
                plt.close(fig)

                # 2) Processada (cinza)
                fig, ax = plt.subplots(1, 1, figsize=(11.69, 4.5))
                ax.plot(hist_proc, color="tab:blue")
                ax.set_title("Histograma - Imagem Processada (Gray)")
                ax.set_xlabel("Níveis de Cinza"); ax.set_ylabel("Contagem")
                ax.grid(True, alpha=0.3)
                pdf.savefig(fig, bbox_inches="tight")
                plt.close(fig)

            self.view.add_history(f"Relatório exportado: {path}")
            self.view.set_status("Relatório PDF exportado")
            messagebox.showinfo("Exportar", f"Relatório gerado com sucesso:\n{path}")

        except Exception as e:
            messagebox.showerror("Erro ao exportar PDF", str(e))
            self.view.add_history(f"Erro ao exportar PDF: {e}")

    # ----------------- Conversões ----------------------
    def apply_rgb(self):
        if self.model.convert_to_rgb():
            self._refresh_view("Converter para RGB")

    def apply_rgba(self):
        if self.model.convert_to_rgba():
            self._refresh_view("Converter para RGBA")

    def apply_gray(self):
        if self.model.convert_to_gray():
            self._refresh_view("Converter para tons de cinza")

    def apply_hsv(self):
        if self.model.convert_to_hsv():
            self._refresh_view("Converter para HSV")

    def apply_lab(self):
        if self.model.convert_to_lab():
            self._refresh_view("Converter para LAB")

    def apply_cmyk(self):
        if self.model.convert_to_cmyk():
            self._refresh_view("Converter para CMYK")

    # ------------------- Filtros -----------------------
    def apply_equalization(self):
        if self.model.equalize_histogram():
            self._refresh_view("Equalização de histograma automática")

    # ------------------ Análise ------------------------
    def show_histograms(self):
        if not self.model.has_image():
            messagebox.showinfo("Histograma", "Carregue uma imagem primeiro.")
            return
        _, hist_g, _, hist_e = compute_original_and_equalized_hist(self.model.original)
        if not self._hist_win or not self._hist_win.winfo_exists():
            self._hist_win = HistogramWindow(self.root, "Histograma (Original × Equalizado)")
        self._hist_win.update_histograms(hist_g, hist_e)

    def show_binary_with_hist(self):
        if not self.model.has_image():
            messagebox.showinfo("Histograma", "Carregue uma imagem primeiro.")
            return
        _, hist, is_bin = compute_gray_hist(self.model.image)
        if not self._bin_hist_win or not self._bin_hist_win.winfo_exists():
            self._bin_hist_win = BinaryHistWindow(self.root, "Imagem atual + Histograma")
        self._bin_hist_win.update(self.model.image, hist, is_bin)

    # -------------- Brilho / Contraste ----------------
    def open_brightness_contrast(self):
        if not self.model.begin_brightness_contrast():
            messagebox.showinfo("Ajuste", "Carregue uma imagem primeiro.")
            return

        def on_change(b, c):
            if self.model.preview_brightness_contrast(b, c):
                self._refresh_view()

        def on_apply(b, c):
            if self.model.commit_brightness_contrast():
                self._refresh_view(f"Ajuste aplicado (B={b}, C={c})")

        def on_reset():
            if self.model.preview_brightness_contrast(0, 0):
                self._refresh_view()

        def on_cancel():
            if self.model.cancel_brightness_contrast():
                self._refresh_view("Ajuste cancelado")

        self._adj_win = AdjustWindow(self.root, on_change, on_apply, on_reset, on_cancel)

    # ------------------- Limiarização ------------------
    def open_threshold_window(self):
        if not self.model.begin_threshold():
            messagebox.showinfo("Limiarização", "Carregue uma imagem primeiro.")
            return

        def on_change(t, inv):
            if self.model.preview_threshold(t, inv):
                self._refresh_view()

        def on_apply(t, inv):
            if self.model.commit_threshold():
                self._refresh_view(f"Limiar aplicado T={t}, invertido={inv}")

        def on_reset():
            if self.model.preview_threshold(127, False):
                self._refresh_view()

        def on_cancel():
            if self.model.cancel_threshold():
                self._refresh_view("Limiar cancelado")

        self._th_win = ThresholdWindow(self.root, on_change, on_apply, on_reset, on_cancel)

    def apply_threshold_128(self):
        if self.model.apply_threshold_fixed(128):
            self._refresh_view("Limiarização global (T=128)")

    # ------------------- Posterização ------------------
    def open_posterize_window(self):
        if not self.model.begin_posterize():
            messagebox.showinfo("Posterização", "Carregue uma imagem primeiro.")
            return

        def on_change(levels):
            if self.model.preview_posterize(levels):
                self._refresh_view()

        def on_apply(levels):
            if self.model.commit_posterize():
                self._refresh_view(f"Posterização aplicada ({levels} níveis/canal)")

        def on_reset():
            if self.model.preview_posterize(4):
                self._refresh_view()

        def on_cancel():
            if self.model.cancel_posterize():
                self._refresh_view("Posterização cancelada")

        self._post_win = PosterizeWindow(self.root, on_change, on_apply, on_reset, on_cancel, initial_levels=4)

    # -------- Limiar Adaptativo / Otsu ----------------
    def open_adaptive_window(self):
        if not self.model.begin_adaptive_threshold():
            messagebox.showinfo("Limiarização", "Carregue uma imagem primeiro.")
            return

        def on_change(method, block, C, inv):
            if self.model.preview_adaptive_threshold(method, block, C, inv):
                self._refresh_view()

        def on_apply(method, block, C, inv):
            if self.model.commit_adaptive_threshold():
                self._refresh_view("Limiar adaptativo aplicado")

        def on_reset():
            if self.model.preview_adaptive_threshold("gaussian", 11, 2, False):
                self._refresh_view()

        def on_cancel():
            if self.model.cancel_adaptive_threshold():
                self._refresh_view("Limiar adaptativo cancelado")

        self._ath_win = AdaptiveWindow(self.root, on_change, on_apply, on_reset, on_cancel)

    def apply_otsu(self, invert=False):
        if self.model.apply_otsu(invert):
            self._refresh_view(f"Otsu {'invertido' if invert else ''}")

    # ----------------- Bordas --------------------------
    def open_edges_window(self):
        if not self.model.begin_edges():
            messagebox.showinfo("Bordas", "Carregue uma imagem primeiro.")
            return

        def on_change(method, params):
            if self.model.preview_edges(method, params):
                self._refresh_view()

        def on_apply(method, params):
            if self.model.commit_edges():
                self._refresh_view(f"Bordas aplicadas ({method})")

        def on_reset():
            if self.model.preview_edges("canny", {"t1": 50, "t2": 150, "aperture": 3, "l2": True, "ksize": 3}):
                self._refresh_view()

        def on_cancel():
            if self.model.cancel_edges():
                self._refresh_view("Detecção de bordas cancelada")

        self._edge_win = EdgesWindow(self.root, on_change, on_apply, on_reset, on_cancel)

    # -------------------- Sobre ------------------------
    def show_about(self):
        import importlib.util
        def ver(mod, default="não instalada", attr="__version__"):
            try:
                if importlib.util.find_spec(mod) is None:
                    return default
                m = __import__(mod)
                return getattr(m, attr, default)
            except Exception:
                return default
        v_cv = ver("cv2", "desconhecida")
        v_pil = ver("PIL.Image", "desconhecida")
        v_mpl = ver("matplotlib", "desconhecida")
        v_ttk = ver("ttkbootstrap", "não instalada")
        msg = (f"PDI Studio\nAutor: Yuri Adriel Factor\n\n"
               f"OpenCV: {v_cv}\nPillow: {v_pil}\nMatplotlib: {v_mpl}\n"
               f"ttkbootstrap: {v_ttk}")
        messagebox.showinfo("Sobre o PDI Studio", msg)

    def run(self):
        self.root.mainloop()
