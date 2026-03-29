import tkinter as tk
from tkinter import ttk, messagebox
import importlib
import os
from functools import partial
import re

PROJECT_DIR = "projects"

def natural_sort_key(s):
    return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', s)]

def list_projects():
    files = [f[:-3] for f in os.listdir(PROJECT_DIR) if f.endswith(".py")]
    return sorted(files, key=natural_sort_key)

def get_description(module_name):
    try:
        module = importlib.import_module(f"{PROJECT_DIR}.{module_name}")
        return getattr(module, "DESCRIPTION", "No description available.")
    except Exception:
        return "Unable to load description."

def launch_project(name):
    try:
        module = importlib.import_module(f"{PROJECT_DIR}.{name}")
        if hasattr(module, "run"):
            module.run()
        else:
            messagebox.showerror("Error", f"'{name}.py' has no 'run()' function.")
    except Exception as e:
        messagebox.showerror("Launch Failed", str(e))

def create_gui():
    root = tk.Tk()
    root.title("🔬 BPhO Project Launcher")
    root.geometry("900x800")
    root.configure(bg="#f4f6f8")  # Soft neutral background

    ttk.Style().configure("TLabel", font=("Segoe UI", 12), background="#f4f6f8")

    # Title
    title = ttk.Label(root, text="Select a Project", font=("Segoe UI", 20, "bold"), anchor="center")
    title.pack(pady=(30, 10))

    # Grid container
    grid_frame = tk.Frame(root, bg="#f4f6f8")
    grid_frame.pack(pady=10)

    # Description box
    desc_var = tk.StringVar(value="Hover over a project to see its description.")
    desc_frame = tk.Frame(root, bg="#ffffff", bd=1, relief="solid")
    desc_frame.pack(pady=20, padx=40, fill="x")
    desc_label = ttk.Label(desc_frame, textvariable=desc_var, wraplength=780, justify="left", padding=10)
    desc_label.pack()

    # Button colors
    base_colors = ["#FFB347", "#77DD77", "#AEC6CF", "#CBAACB", "#FFD700", "#FF6961", "#B0E0E6", "#E6E6FA"]
    hover_color = "#d0d0d0"
    shadow_color = "#cccccc"

    projects = list_projects()
    for i, name in enumerate(projects):
        color = base_colors[i % len(base_colors)]
        btn_frame = tk.Frame(grid_frame, bg="#f4f6f8")
        btn_frame.grid(row=i // 3, column=i % 3, padx=20, pady=20)

        btn = tk.Canvas(btn_frame, width=180, height=60, bg="#f4f6f8", highlightthickness=0)
        btn.pack()

        # Rounded rectangle with shadow
        radius = 20
        btn.create_rectangle(5, 5, 185, 65, fill=shadow_color, outline="")  # Shadow layer

        shape_ids = []
        shape_ids.append(btn.create_oval(0, 0, radius, radius, fill=color, outline=""))
        shape_ids.append(btn.create_oval(180 - radius, 0, 180, radius, fill=color, outline=""))
        shape_ids.append(btn.create_oval(0, 60 - radius, radius, 60, fill=color, outline=""))
        shape_ids.append(btn.create_oval(180 - radius, 60 - radius, 180, 60, fill=color, outline=""))
        shape_ids.append(btn.create_rectangle(radius // 2, 0, 180 - radius // 2, 60, fill=color, outline=""))
        shape_ids.append(btn.create_rectangle(0, radius // 2, 180, 60 - radius // 2, fill=color, outline=""))

        text_id = btn.create_text(90, 30, text=name.replace("_", " ").title(), font=("Segoe UI", 11, "bold"))

        def on_enter(btn, text_id, name, color, shape_ids, event):
            for sid in shape_ids:
                btn.itemconfig(sid, fill=hover_color)
            desc_var.set(get_description(name))

        def on_leave(btn, text_id, name, color, shape_ids, event):
            for sid in shape_ids:
                btn.itemconfig(sid, fill=color)
            desc_var.set("Hover over a project to see its description.")

        def on_click(name, event):
            launch_project(name)

        btn.bind("<Enter>", partial(on_enter, btn, text_id, name, color, shape_ids))
        btn.bind("<Leave>", partial(on_leave, btn, text_id, name, color, shape_ids))
        btn.bind("<Button-1>", partial(on_click, name))

    root.mainloop()

if __name__ == "__main__":
    create_gui()