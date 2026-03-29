import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from numba import njit, prange
from PIL import Image
import numpy as np

DESCRIPTION = "Creates an interactive model of an image created by a convex lens."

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
    f = 300.0
    x_pos, y_pos = 400.0, 60.0

    # --- figure ---
    fig, ax = plt.subplots()
    fig.canvas.manager.set_window_title("Real Image Simulation - Thin Lens")
    ax.invert_yaxis()
    ax.set_xlim(-3000, 3000)
    ax.set_ylim(-2000, 2000)
    plt.subplots_adjust(bottom=0.25)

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

    # --- slider ---
    ax_focal = plt.axes([0.25, 0.1, 0.65, 0.03])
    slider_focal = Slider(ax_focal, 'Focal length', valmin=10, valmax=500, valinit=f, valstep=1)


    @njit(parallel=True, fastmath=True)
    def calculate_fields(img_arr, x_pos, y_pos, f_val):
        H, W, _ = img_arr.shape
        X = np.full((H, W), np.nan, dtype=np.float32)
        Y = np.full((H, W), np.nan, dtype=np.float32)
        C = np.empty((H, W, 3), dtype=np.float32)

        for row in prange(H):
            py = y_pos + (H - row + 0.5)
            for col in prange(W):
                px = x_pos + (col + 0.5)

                if px > f_val:
                    Xval = (-f_val / (px - f_val)) * px
                elif 0.0 < px < f_val:
                    Xval = (-f_val / (px - f_val)) * px
                else:
                    C[row, col] = img_arr[row, col] / 255.0
                    continue

                Yval = (py / px) * Xval
                X[row, col] = Xval
                Y[row, col] = Yval
                C[row, col] = img_arr[row, col] / 255.0

        return X, Y, C

    # --- initial draw ---
    bg_image = ax.imshow(
        img_np,
        extent=[x_pos, x_pos + img_np.shape[1], y_pos, y_pos + img_np.shape[0]],
        zorder=1
    )

    Xgrid, Ygrid, Cgrid = calculate_fields(img_np, x_pos, y_pos, f)
    mask = np.isfinite(Xgrid)
    Xs = Xgrid[mask]
    Ys = Ygrid[mask]
    Cs = Cgrid[mask]
    scat = ax.scatter(Xs, Ys, color=Cs, s=20, marker="s", zorder=2)

    lens_line = ax.axvline(lens_pos, color='blue', linestyle='--', linewidth=1.5, zorder=3, label="Lens")
    ax.legend(loc='upper right')

    # principal rays (placeholders)
    ray1 = None
    ray2 = None
    ray3 = None

    def update_rays():
        nonlocal ray1, ray2, ray3, img_np, x_pos, y_pos, f
        midXObj = x_pos + img_np.shape[1] / 2.0
        midYObj = y_pos + img_np.shape[0] / 2.0

        if not (midXObj > 0.0 and midXObj != f):
            if ray1 is not None:
                ray1.set_data([], [])
                ray2.set_data([], [])
                ray3.set_data([], [])
            return

        if midXObj > f:
            midXImg = (-f / (midXObj - f)) * midXObj
        elif 0.0 < midXObj < f:
            midXImg = (-f / (midXObj - f)) * midXObj
        else:
            if ray1 is not None:
                ray1.set_data([], [])
                ray2.set_data([], [])
                ray3.set_data([], [])
            return

        midYImg = (midYObj / midXObj) * midXImg

        if ray1 is None:
            (ray1,) = ax.plot([midXObj, lens_pos], [midYObj, midYObj], color="red", zorder=4)
            (ray2,) = ax.plot([lens_pos, midXImg], [midYObj, midYImg], color="red", zorder=4)
            (ray3,) = ax.plot([midXObj, midXImg], [midYObj, midYImg], color="red", zorder=4)
        else:
            ray1.set_data([midXObj, lens_pos], [midYObj, midYObj])
            ray2.set_data([lens_pos, midXImg], [midYObj, midYImg])
            ray3.set_data([midXObj, midXImg], [midYObj, midYImg])

    focal_point_left  = ax.scatter([-f], [0], color='blue', zorder=3, marker="x")
    focal_point_right = ax.scatter([ f], [0], color='blue', zorder=3, marker="x")

    def update_scatter_and_bg():
        nonlocal img_np, x_pos, y_pos, f
        bg_image.set_data(img_np)
        bg_image.set_extent([x_pos, x_pos + img_np.shape[1], y_pos, y_pos + img_np.shape[0]])

        Xgrid, Ygrid, Cgrid = calculate_fields(img_np, x_pos, y_pos, f)
        mask = np.isfinite(Xgrid)
        scat.set_offsets(np.column_stack((Xgrid[mask], Ygrid[mask])))
        scat.set_facecolors(Cgrid[mask])

    def update_image():
        update_scatter_and_bg()
        update_rays()
        fig.canvas.draw_idle()

    def update_focal(_):
        nonlocal f
        f = float(slider_focal.val)
        focal_point_left.set_offsets([[-f, 0]])
        focal_point_right.set_offsets([[ f, 0]])
        update_image()

    slider_focal.on_changed(update_focal)

    def on_key(event):
        nonlocal x_pos, y_pos
        step = 20.0
        if event.key == 'left' and x_pos > 0:
            x_pos -= step
        elif event.key == 'right':
            x_pos += step
        elif event.key == 'up':
            y_pos += step
        elif event.key == 'down':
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

    # --- first draw ---
    update_image()
    plt.show()

def run():
    run_sim("BPhO_Logo.png")

if __name__ == "__main__":
    run()
