import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Button, Slider
from matplotlib.patches import Circle

DESCRIPTION = "Creates a mapping of pixel coordinates (that are fitted into a unit circle) to an arc of a circle with radius Rf."

def ensure_rgb(img):
    img = np.asarray(img)
    if img.dtype.kind in ('u', 'i'):
        img = img.astype(np.float32) / 255.0
    else:
        img = img.astype(np.float32)
    if img.ndim == 2:
        img = np.stack([img]*3, axis=-1)
    if img.shape[2] == 4:
        rgb, a = img[..., :3], img[..., 3:4]
        img = rgb * a + (1 - a)
    return np.clip(img, 0, 1)

def center_crop_square(img):
    h, w = img.shape[:2]
    s = min(h, w)
    y0 = (h - s) // 2
    x0 = (w - s) // 2
    return img[y0:y0+s, x0:x0+s]

def bilinear_sample(img, x, y):
    H, W = img.shape[:2]
    x0 = np.floor(x).astype(int)
    y0 = np.floor(y).astype(int)
    x1 = np.clip(x0 + 1, 0, W-1)
    y1 = np.clip(y0 + 1, 0, H-1)
    x0 = np.clip(x0, 0, W-1)
    y0 = np.clip(y0, 0, H-1)

    wa = (x1 - x) * (y1 - y)
    wb = (x - x0) * (y1 - y)
    wc = (x1 - x) * (y - y0)
    wd = (x - x0) * (y - y0)

    Ia = img[y0, x0]
    Ib = img[y0, x1]
    Ic = img[y1, x0]
    Id = img[y1, x1]

    return Ia*wa[...,None] + Ib*wb[...,None] + Ic*wc[...,None] + Id*wd[...,None]

def resize_bilinear(img, out_h, out_w):
    ys = np.linspace(0, img.shape[0]-1, out_h, dtype=np.float32)
    xs = np.linspace(0, img.shape[1]-1, out_w, dtype=np.float32)
    X, Y = np.meshgrid(xs, ys)
    return bilinear_sample(img, X, Y)

def fit_to_square(img, N=900):
    sq = center_crop_square(img)
    if sq.shape[0] != N:
        sq = resize_bilinear(sq, N, N)
    return sq


def inverse_arc_to_unitdisk(X, Y, Rf, cx, cy, arc_deg, band_px):
    alpha = np.deg2rad(arc_deg)
    dx = X - cx
    dy = Y - cy  # flipped sign here
    rho = np.hypot(dx, dy)
    phi = np.arctan2(dx, dy)
    angle_ok = np.abs(phi) <= (alpha / 2.0)

    band_px = max(float(band_px), 1e-6)
    r       = 1.0 - (rho - Rf) / band_px
    radius_ok = (rho >= Rf) & (rho <= Rf + band_px)

    theta = phi * (2 * np.pi / alpha)
    xu    = r * np.sin(theta)
    yu    = r * np.cos(theta)

    mask = angle_ok & radius_ok
    return xu, yu, mask


def warp_arc_with_cyclic_center(
    img_unit, out_shape,
    Rf, cx_center, cy_center,
    arc_deg, band_px,
    bg=(1,1,1),
    arc_center=None
):
    H, W = out_shape
    out  = np.ones((H, W, 3), dtype=np.float32) * np.array(bg, dtype=np.float32)
    Y, X = np.indices((H, W), dtype=np.float32)


    if arc_center is None:
        arc_cx, arc_cy = cx_center, cy_center
    else:
        arc_cx, arc_cy = arc_center

    xu, yu, mask_arc = inverse_arc_to_unitdisk(X, Y, Rf, arc_cx, arc_cy, arc_deg, band_px)
    if mask_arc.any():
        N = img_unit.shape[0]
        u = (xu[mask_arc] + 1.0) * 0.5 * (N - 1)
        v = (1.0 - yu[mask_arc]) * 0.5 * (N - 1)
        out[mask_arc] = bilinear_sample(img_unit, u, v)


    S = img_unit.shape[0]
    half_side = Rf / np.sqrt(2.0)

    dx = X - cx_center
    dy = cy_center - Y
    x_u = dx / half_side
    y_u = dy / half_side
    mask_center = (np.abs(x_u) <= 1.0) & (np.abs(y_u) <= 1.0)

    if mask_center.any():
        u = (x_u[mask_center] + 1.0) * 0.5 * (S - 1)
        v = (1.0 - y_u[mask_center]) * 0.5 * (S - 1)
        out[mask_center] = bilinear_sample(img_unit, u, v)

    return np.clip(out, 0, 1)


class ArcApp:
    def __init__(self):
        white = np.ones((900,900,3))
        self.src_sq = fit_to_square(ensure_rgb(white), 900)

        self.H, self.W = 800, 1400
        self.arc_deg  = 200.0
        self.band_px  = 300.0
        self.Rf       = 180.0
        self.cx       = self.W * 0.5
        self.cy_ratio = 0.2
        self.cy       = self.H * self.cy_ratio
        self.bg       = (1.0,1.0,1.0)

        self.fig, self.ax = plt.subplots(figsize=(16,9))
        plt.subplots_adjust(left=0.04, right=0.99, top=0.95, bottom=0.18)
        self.ax.axis('off')

        self._draw_image()
        self._draw_overlays()
        self._build_sliders()
        self._build_button()
        maximize_window(self.fig)
        plt.show()

    def _draw_image(self):
        half_side = self.Rf / np.sqrt(2.0)
        arc_center = (self.cx, self.cy + half_side)  # bottom of the square

        img = warp_arc_with_cyclic_center(
            self.src_sq, (self.H, self.W),
            self.Rf, self.cx, self.cy,
            self.arc_deg, self.band_px,
            self.bg, arc_center=arc_center
        )

        if hasattr(self, 'im'):
            self.im.set_data(img)
        else:
            self.im = self.ax.imshow(
                img, origin='upper',
                extent=[0, self.W, self.H, 0],
                interpolation='nearest'
            )

    def _draw_overlays(self):

        xt = np.linspace(0, self.W, 15)
        yt = np.linspace(0, self.H,  9)
        self.ax.set_xticks(xt); self.ax.set_yticks(yt)
        self.ax.grid(color='lightgray', linestyle='--', linewidth=0.6, alpha=0.7)
        self.ax.set_axisbelow(False)

        # circle outline around central square
        self.circle = Circle((self.cx, self.cy), self.Rf,
                             edgecolor='black', facecolor='none',
                             linewidth=1.5, zorder=4)
        self.ax.add_patch(self.circle)


        half_side = self.Rf / np.sqrt(2.0)
        sx, sy = self.cx, self.cy + half_side
        self.star, = self.ax.plot(
            sx, sy, marker='*', color='red',
            markersize=12, markeredgecolor='black', zorder=5
        )

    def _build_sliders(self):
        ax_arc    = self.fig.add_axes([0.04, 0.09, 0.25, 0.03])
        ax_band   = self.fig.add_axes([0.04, 0.05, 0.25, 0.03])
        ax_radius = self.fig.add_axes([0.04, 0.01, 0.25, 0.03])
        ax_vpos   = self.fig.add_axes([0.35, 0.01, 0.25, 0.03])

        self.slider_arc    = Slider(ax_arc,    'Arc Angle',      10, 360, valinit=self.arc_deg,   valstep=1)
        self.slider_band   = Slider(ax_band,   'Band Thickness', 10, 500, valinit=self.band_px,   valstep=1)
        self.slider_radius = Slider(ax_radius, 'Circle Radius',  10, 500, valinit=self.Rf,        valstep=1)
        self.slider_vpos   = Slider(ax_vpos,   'Vert Pos',       0.1, 0.9, valinit=self.cy_ratio, valstep=0.01)

        for s in (self.slider_arc, self.slider_band, self.slider_radius, self.slider_vpos):
            s.on_changed(self._update)

    def _build_button(self):
        ax_btn = self.fig.add_axes([0.7, 0.01, 0.2, 0.05])
        self.button = Button(ax_btn, 'Open Image')
        self.button.on_clicked(self._open_image)

    def _update(self, _):
        # 1) read new params
        self.arc_deg  = self.slider_arc.val
        self.band_px  = self.slider_band.val
        self.Rf       = self.slider_radius.val
        self.cy_ratio = self.slider_vpos.val
        self.cy       = self.H * self.cy_ratio

        self._draw_image()

        self.circle.set_radius(self.Rf)
        self.circle.set_center((self.cx, self.cy))

        # star sits at the bottom‐centre of the square
        half_side = self.Rf / np.sqrt(2.0)
        self.star.set_data([self.cx], [self.cy + half_side])

        self.fig.canvas.draw_idle()


    def _open_image(self, event):
        from tkinter import Tk, filedialog
        from PIL import Image
        Tk().withdraw()
        path = filedialog.askopenfilename(filetypes=[('Images','*.png;*.jpg;*.jpeg')])
        if not path: return
        img = Image.open(path)
        self.src_sq = fit_to_square(ensure_rgb(img), 900)
        self._draw_image()
        self.fig.canvas.draw_idle()

def maximize_window(fig):
    mng = plt.get_current_fig_manager()
    try:    mng.window.state('zoomed')
    except:
        try: mng.window.showMaximized()
        except: pass


def run():
    ArcApp()

if __name__ == '__main__':
    run()