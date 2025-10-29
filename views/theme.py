# views/theme.py
import importlib.util

def _has_module(name: str) -> bool:
    return importlib.util.find_spec(name) is not None

def apply_theme(root):
    """Aplica um tema escuro moderno com fallback seguro."""
    try:
        if _has_module("ttkbootstrap"):
            import ttkbootstrap as tb  # type: ignore
            tb.Style(theme="darkly")
            root.configure(bg="#0f1115")
            return
    except Exception:
        pass

    # fallback: ttk padrão customizado
    try:
        import tkinter as tk
        from tkinter import ttk

        root.configure(bg="#0f1115")
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass

        bg = "#0f1115"
        fg = "#EAEAEA"
        panel = "#1b1f2a"
        active = "#263043"

        style.configure(".", background=bg, foreground=fg, fieldbackground=panel)
        style.configure("TFrame", background=bg)
        style.configure("TLabel", background=bg, foreground=fg)
        style.configure("TButton", background=panel, foreground=fg, padding=6, relief="flat")
        style.map("TButton", background=[("active", active)])
        style.configure("TNotebook", background=bg)
        style.configure("TNotebook.Tab", background=panel, foreground=fg, padding=(10, 6))
        style.map("TNotebook.Tab",
                  background=[("selected", active)],
                  foreground=[("selected", "#ffffff")])
        try:
            root.option_add("*Menu*background", panel)
            root.option_add("*Menu*foreground", fg)
            root.option_add("*Menu*activeBackground", active)
            root.option_add("*Menu*activeForeground", "#ffffff")
        except Exception:
            pass
    except Exception:
        try:
            root.configure(bg="#0f1115")
        except Exception:
            pass
