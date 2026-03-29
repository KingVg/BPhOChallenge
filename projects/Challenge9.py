import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from numba import njit, prange
from PIL import Image
import numpy as np

DESCRIPTION = "An interactive model of the virtual image of an object in a convex spherical mirror."

# === Load image ===
max_import_size = 256

def load_and_prepare(path, max_size=max_import_size):
    img = Image.open(path).convert("RGB")
    if max(img.size) > max_size:
        scale = max_size / max(img.size)
        new_size = (int(img.width * scale), int(img.height * scale))
        img = img.resize(new_size, Image.LANCZOS)
    return np.array(img)

def run_sim(image_path="BPhO_Logo.png"):
    # --- state ---
    img_np = load_and_prepare(image_path)
    lens_pos = 0.0
    x_pos, y_pos = 700.0, 60.0
    R = 600

    # --- figure ---
    fig, ax = plt.subplots()
    fig.canvas.manager.set_window_title("Real Image Simulation - Thin Lens")
    ax.invert_yaxis()
    ax.set_xlim(-50, 1500)
    ax.set_ylim(-600, 600)
    plt.subplots_adjust(bottom=0.25)
    circle_line = None
    circle_theta = np.linspace(3 * np.pi / 2, 5 * np.pi / 2, 100)

    mng = plt.get_current_fig_manager()
    try:
        mng.window.state('zoomed')  # works on TkAgg
    except Exception:
        try:
            mng.window.showMaximized()  # works on QtAgg
        except Exception:
            try:
                mng.frame.Maximize(True)  # works on WXAgg
            except Exception:
                pass  # fallback: ignore if unsupported

    def plot_half_circle(radius):
        nonlocal circle_line
        x = radius * np.cos(circle_theta)
        y = radius * np.sin(circle_theta)

        if circle_line is None:
            circle_line, = ax.plot(x, y, color='blue', linewidth=2, zorder=4)
        else:
            circle_line.set_data(x, y)

        fig.canvas.draw_idle()

    @njit(parallel=True, fastmath=True)
    def calculate_fields(img_arr, x_pos, y_pos, R):
        H, W, _ = img_arr.shape
        X = np.full((H, W), np.nan, dtype=np.float32)
        Y = np.full((H, W), np.nan, dtype=np.float32)
        C = np.empty((H, W, 3), dtype=np.float32)

        for row in prange(H):
            py = y_pos + (row + 0.5)
            for col in prange(W):
                px = x_pos + (col + 0.5)

                theta = 0.5 * np.arctan(py/px)
                k = px/np.cos(2*theta)
                Yi = (k*np.sin(theta))/((k/R)-np.cos(theta) + (px/py)*np.sin(theta))
                Xi = px*(Yi/py)

                X[row, col] = Xi
                Y[row, col] = Yi
                C[row, col] = img_arr[row, col] / 255.0

        return X, Y, C

    # --- initial draw ---
    bg_image = ax.imshow(
        img_np,
        extent=[x_pos, x_pos + img_np.shape[1], y_pos, y_pos + img_np.shape[0]],
        zorder=1
    )

    Xgrid, Ygrid, Cgrid = calculate_fields(img_np, x_pos, y_pos, R)
    mask = np.isfinite(Xgrid)
    Xs = Xgrid[mask]
    Ys = Ygrid[mask]
    Cs = Cgrid[mask]
    scat = ax.scatter(Xs, Ys, color=Cs, s=20, marker="s", zorder=2)

    mid_line = ax.axvline(lens_pos, color='blue', linestyle='--', linewidth=1.5, zorder=3, label="Lens")
    ax.legend(loc='upper right')
    center_point  = ax.scatter([0], [0], color='blue', zorder=3, marker="x")

    # --- slider ---
    ax_radius = plt.axes([0.25, 0.1, 0.65, 0.03])
    slider_radius = Slider(ax_radius, 'Focal length', valmin=300, valmax=600, valinit=R, valstep=5)

    def update_scatter_and_bg():
        nonlocal img_np, x_pos, y_pos
        bg_image.set_data(img_np)
        bg_image.set_extent([x_pos, x_pos + img_np.shape[1], y_pos, y_pos + img_np.shape[0]])

        Xgrid, Ygrid, Cgrid = calculate_fields(img_np, x_pos, y_pos, R)
        mask = np.isfinite(Xgrid)
        scat.set_offsets(np.column_stack((Xgrid[mask], Ygrid[mask])))
        scat.set_facecolors(Cgrid[mask])

    def update_image():
        update_scatter_and_bg()
        update_extent()
        plot_half_circle(R)
        fig.canvas.draw_idle()

    def update_radius(_):
        nonlocal R
        R = slider_radius.val
        update_image()

    def update_extent():
        ax.set_xlim(-50, 1500)
        ax.set_ylim(-600, 600)

    def on_key(event):
        nonlocal x_pos, y_pos
        step = 20.0
        distance_center = np.sqrt(x_pos**2 + y_pos**2)
        if event.key == 'left' and (x_pos > R or distance_center > R):
            x_pos -= step
        elif event.key == 'right':
            x_pos += step
        elif event.key == 'up' and (y_pos < -R or distance_center > R):
            y_pos += step
        elif event.key == 'down'and (y_pos+img_np.shape[0] > R or distance_center > R):
            y_pos -= step
        update_image()

    fig.canvas.mpl_connect('key_press_event', on_key)

    # --- Load Image button that restarts the simulation fresh ---
    ax_btn_load = plt.axes([0.025, 0.06, 0.18, 0.05])
    btn_load = Button(ax_btn_load, 'Load Image')

    def on_load_image(_):
        try:
            import tkinter as tk
            from tkinter import filedialog
            root = tk.Tk()
            root.withdraw()
            filetypes = [
                ("Image files", "*.png;*.jpg;*.jpeg;*.bmp;*.tif;*.tiff"),
                ("All files", "*.*")
            ]
            path = filedialog.askopenfilename(title="Choose an image", filetypes=filetypes)
            root.destroy()
            if not path:
                return
            # Close current figure and start a fresh simulation with the new image
            plt.close(fig)
            run_sim(path)
        except Exception as e:
            print("Image load failed:", e)

    btn_load.on_clicked(on_load_image)
    slider_radius.on_changed(update_radius)

    # --- first draw ---
    update_image()
    plt.show()

def run():
    run_sim("BPhO_Logo.png")

if __name__ == "__main__":
    run()