# views/menu_bar.py
import tkinter as tk

class MenuBar(tk.Menu):
    def __init__(self, master, controller):
        super().__init__(master)

        # Arquivo
        file_menu = tk.Menu(self, tearoff=0)
        file_menu.add_command(label="Abrir...", command=controller.open_image, accelerator="Ctrl+O")
        file_menu.add_command(label="Salvar como...", command=controller.save_image, accelerator="Ctrl+S")
        file_menu.add_separator()
        file_menu.add_command(label="Exportar relatório (PDF)...", command=controller.export_report_pdf)
        file_menu.add_separator()
        file_menu.add_command(label="Restaurar original", command=controller.reset_image, accelerator="Ctrl+R")
        file_menu.add_separator()
        file_menu.add_command(label="Sair", command=master.quit)
        self.add_cascade(label="Arquivo", menu=file_menu)

        # Conversões
        conv_menu = tk.Menu(self, tearoff=0)
        conv_menu.add_command(label="RGB", command=controller.apply_rgb)
        conv_menu.add_command(label="RGBA", command=controller.apply_rgba)
        conv_menu.add_command(label="L (tons de cinza)", command=controller.apply_gray)
        conv_menu.add_command(label="HSV", command=controller.apply_hsv)
        conv_menu.add_command(label="LAB", command=controller.apply_lab)
        conv_menu.add_command(label="CMYK (visualização)", command=controller.apply_cmyk)
        self.add_cascade(label="Conversões", menu=conv_menu)

        # Filtros
        filt_menu = tk.Menu(self, tearoff=0)
        filt_menu.add_command(label="Equalizar histograma", command=controller.apply_equalization)
        self.add_cascade(label="Filtros", menu=filt_menu)

        # Análise
        anal_menu = tk.Menu(self, tearoff=0)
        anal_menu.add_command(label="Histograma (Original × Equalizado)", command=controller.show_histograms)
        anal_menu.add_command(label="Imagem atual + Histograma", command=controller.show_binary_with_hist)
        self.add_cascade(label="Análise", menu=anal_menu)

        # Ajustes
        adj_menu = tk.Menu(self, tearoff=0)
        adj_menu.add_command(label="Brilho/Contraste...", command=controller.open_brightness_contrast)
        self.add_cascade(label="Ajustes", menu=adj_menu)

        # Limiarização
        thr_menu = tk.Menu(self, tearoff=0)
        thr_menu.add_command(label="Global...", command=controller.open_threshold_window)
        thr_menu.add_command(label="Adaptativo...", command=controller.open_adaptive_window)
        thr_menu.add_separator()
        thr_menu.add_command(label="Otsu", command=controller.apply_otsu)
        thr_menu.add_command(label="Otsu (invertido)", command=lambda: controller.apply_otsu(invert=True))
        self.add_cascade(label="Limiarização", menu=thr_menu)

        # Bordas
        edge_menu = tk.Menu(self, tearoff=0)
        edge_menu.add_command(label="Canny / Sobel / Laplaciano...", command=controller.open_edges_window)
        self.add_cascade(label="Bordas", menu=edge_menu)

        # Posterização
        post_menu = tk.Menu(self, tearoff=0)
        post_menu.add_command(label="RGB (2/4/8/16 níveis)...", command=controller.open_posterize_window)
        self.add_cascade(label="Posterização", menu=post_menu)

        # Ajuda
        help_menu = tk.Menu(self, tearoff=0)
        help_menu.add_command(label="Sobre o PDI Studio", command=controller.show_about)
        self.add_cascade(label="Ajuda", menu=help_menu)

        master.config(menu=self)
