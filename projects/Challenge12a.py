import math
import tkinter as tk

DESCRIPTION = "A dynamic model of the path of a beam of white light through a triangular prism."

def n_BK7(lambda_nm: float) -> float:
    # nm -> microns
    x = lambda_nm / 1000.0
    B = (1.03961212, 0.231792344, 1.01146945)
    C = (0.00600069867, 0.0200179144, 103.560653)
    y = sum((B[k] * x * x) / (x * x - C[k]) for k in range(3))
    return math.sqrt(1.0 + y)

def srgb_gamma(c: float) -> float:
    return max(0.0, min(1.0, c)) ** 0.8

def wavelength_to_srgb(lam_nm: float):
    w = max(380.0, min(780.0, lam_nm))
    if 380 <= w < 440:
        t = (w - 380) / (440 - 380); R, G, B = (1 - t), 0.0, 1.0
    elif 440 <= w < 490:
        t = (w - 440) / (490 - 440); R, G, B = 0.0, t, 1.0
    elif 490 <= w < 510:
        t = (w - 490) / (510 - 490); R, G, B = 0.0, 1.0, (1 - t)
    elif 510 <= w < 580:
        t = (w - 510) / (580 - 510); R, G, B = t, 1.0, 0.0
    elif 580 <= w < 645:
        t = (w - 580) / (645 - 580); R, G, B = 1.0, (1 - t), 0.0
    else:
        R, G, B = 1.0, 0.0, 0.0
    # intensity near vision limits
    if 380 <= w < 420:
        a = 0.3 + 0.7 * (w - 380) / (420 - 380)
    elif 420 <= w < 701:
        a = 1.0
    else:
        a = 0.3 + 0.7 * (780 - w) / (780 - 700)
    R, G, B = srgb_gamma(R * a), srgb_gamma(G * a), srgb_gamma(B * a)
    return (R, G, B)

def rgb_to_hex(rgb):
    r = max(0, min(255, int(round(rgb[0] * 255))))
    g = max(0, min(255, int(round(rgb[1] * 255))))
    b = max(0, min(255, int(round(rgb[2] * 255))))
    return f"#{r:02x}{g:02x}{b:02x}"


def add(a, b): return (a[0] + b[0], a[1] + b[1])
def sub(a, b): return (a[0] - b[0], a[1] - b[1])
def mul(a, s): return (a[0] * s, a[1] * s)
def dot(a, b): return a[0] * b[0] + a[1] * b[1]
def norm(v): return math.hypot(v[0], v[1])
def normalize(v):
    n = norm(v)
    if n == 0: return (0.0, 0.0)
    return (v[0] / n, v[1] / n)
def cross2(u, v): return u[0] * v[1] - u[1] * v[0]

def ray_segment_intersection(P, v, A, B):
    s = sub(B, A)
    denom = cross2(v, s)
    if abs(denom) < 1e-12:
        return None
    AP = sub(A, P)
    t = cross2(AP, s) / denom
    u = cross2(AP, v) / denom
    if t >= 0.0 and 0.0 <= u <= 1.0:
        X = add(P, mul(v, t))
        return (t, u, X)
    return None

def refract(v_inc, n_hat, n1, n2):
    v = normalize(v_inc)
    n = normalize(n_hat)

    if dot(n, v) > 0:
        n = (-n[0], -n[1])

    cosi = -dot(n, v)
    eta = n1 / n2
    k = 1.0 - eta * eta * (1.0 - cosi * cosi)
    if k < 0.0:
        return None  # TIR
    t = add(mul(v, eta), mul(n, (eta * cosi - math.sqrt(k))))
    return normalize(t)


class PrismModel:
    def __init__(self, cx, cy, height_px=320, apex_deg=45.0):
        self.cx, self.cy = cx, cy
        self.height = height_px
        self.apex_deg = apex_deg
        self.update_vertices()

    def update_vertices(self):
        a = math.radians(self.apex_deg)
        h = self.height
        b = h * math.tan(a / 2.0)
        A = (self.cx, self.cy - h / 2.0)
        L = (self.cx - b, self.cy + h / 2.0)
        R = (self.cx + b, self.cy + h / 2.0)

        self.verts = (L, R, A)
        self.edges = ((L, R), (R, A), (A, L))

        cx = (L[0] + R[0] + A[0]) / 3.0
        cy = (L[1] + R[1] + A[1]) / 3.0
        centroid = (cx, cy)

        self.normals_in = []
        self.normals_out = []
        for (P, Q) in self.edges:
            e = sub(Q, P)
            # Candidate normals (left/right 90° rotations)
            nL = normalize((e[1], -e[0]))
            nR = normalize((-e[1], e[0]))
            mid = ((P[0] + Q[0]) / 2.0, (P[1] + Q[1]) / 2.0)
            to_c = sub(centroid, mid)
            n_in = nL if dot(nL, to_c) > dot(nR, to_c) else nR
            n_out = (-n_in[0], -n_in[1])
            self.normals_in.append(n_in)
            self.normals_out.append(n_out)

    def faces(self):
        return [
            (self.edges[1], self.normals_in[1], self.normals_out[1]),  # R->A
            (self.edges[2], self.normals_in[2], self.normals_out[2]),  # A->L
        ]

class PrismApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Triangular Prism — Single Entry Ray, Colourful Exit (BK7)")
        try:
            self.root.state('zoomed')      # Windows
        except Exception:
            self.root.attributes('-zoomed', True)  # X11
        self.W, self.H = 1200, 780
        self.canvas = tk.Canvas(self.root, width=self.W, height=self.H, bg="white")
        self.canvas.pack(fill="both", expand=True)

        # Controls
        ctrl = tk.Frame(self.root)
        ctrl.pack(fill="x", padx=6, pady=4)

        tk.Label(ctrl, text="Incidence angle θi (deg)").pack(side="left", padx=6)
        self.s_theta = tk.Scale(ctrl, from_=-30, to=30, orient="horizontal", length=260,
                                command=lambda _: self.redraw(), resolution=0.1)
        self.s_theta.set(7.0)
        self.s_theta.pack(side="left")

        tk.Label(ctrl, text="Apex angle α (deg)").pack(side="left", padx=(20,6))
        self.s_apex = tk.Scale(ctrl, from_=10, to=80, orient="horizontal", length=280,
                               command=lambda _: self.rebuild_prism(), resolution=0.5)
        self.s_apex.set(45.0)
        self.s_apex.pack(side="left")

        self.show_normals = tk.IntVar(value=0)
        tk.Checkbutton(ctrl, text="Show face normals", variable=self.show_normals,
                       command=self.redraw).pack(side="left", padx=20)

        self.prism = PrismModel(self.W * 0.58, self.H * 0.58, height_px=360, apex_deg=self.s_apex.get())

        self.wavelengths = [650, 620, 590, 560, 530, 500, 470, 445, 420]
        self.n_air = 1.0
        self.lambda_ref = 550.0

        self.redraw()
        self.root.mainloop()

    def rebuild_prism(self):
        self.prism.apex_deg = self.s_apex.get()
        self.prism.update_vertices()
        self.redraw()

    def draw_prism(self):
        L, R, A = self.prism.verts
        self.canvas.create_polygon(L[0], L[1], R[0], R[1], A[0], A[1],
                                   outline="#4b5563", fill="#e5e7ff", width=2)

        if self.show_normals.get():
            for (edge, n_in, n_out) in self.prism.faces():
                P, Q = edge
                mid = ((P[0] + Q[0]) / 2.0, (P[1] + Q[1]) / 2.0)
                scale = 34
                # inward normal (into glass)
                self.canvas.create_line(mid[0], mid[1],
                                        mid[0] + n_in[0] * scale,
                                        mid[1] + n_in[1] * scale,
                                        arrow="last", fill="#3b82f6")
                # outward normal (into air)
                self.canvas.create_line(mid[0], mid[1],
                                        mid[0] + n_out[0] * scale,
                                        mid[1] + n_out[1] * scale,
                                        arrow="last", fill="#ef4444")

    def redraw(self):
        self.canvas.delete("all")
        self.draw_prism()
        self.trace_single_entry_colourful_exit()

    def trace_single_entry_colourful_exit(self):
        theta = math.radians(self.s_theta.get())
        v_inc = normalize((math.cos(theta), -math.sin(theta)))
        P0 = (80.0, self.prism.cy)  # start near left

        faces = self.prism.faces()
        hits = []
        for (edge, n_in, n_out) in faces:
            A, B = edge
            hit = ray_segment_intersection(P0, v_inc, A, B)
            if hit:
                t, u, X = hit
                hits.append((t, X, edge, n_in, n_out))
        if not hits:
            P1 = add(P0, mul(v_inc, 2000))
            self.canvas.create_line(P0[0], P0[1], P1[0], P1[1], fill="#555555", width=2)
            return

        hits.sort(key=lambda h: h[0])
        _, X1, edge1, n_in1, n_out1 = hits[0]

        self.canvas.create_line(P0[0], P0[1], X1[0], X1[1], fill="#555555", width=2)

        # First refraction (air -> glass) at reference wavelength
        n_glass_ref = n_BK7(self.lambda_ref)
        v_inside = refract(v_inc, n_in1, self.n_air, n_glass_ref)
        if v_inside is None:
            # Shouldn't TIR at entry; reflect if so, and stop
            n = n_out1
            v_ref = sub(v_inc, mul(n, 2.0 * dot(v_inc, n)))
            P2 = add(X1, mul(v_ref, 1200))
            self.canvas.create_line(X1[0], X1[1], P2[0], P2[1], fill="#999999", dash=(5,3), width=2)
            return

        hits2 = []
        for (edge, n_in2, n_out2) in faces:
            if edge == edge1:
                continue
            A2, B2 = edge
            hit2 = ray_segment_intersection(X1, v_inside, A2, B2)
            if hit2:
                t2, u2, X2 = hit2
                if t2 > 1e-6:
                    hits2.append((t2, X2, edge, n_in2, n_out2))
        if not hits2:

            P_in = add(X1, mul(v_inside, 1400))
            self.canvas.create_line(X1[0], X1[1], P_in[0], P_in[1], fill="#555555", width=2)
            return

        hits2.sort(key=lambda h: h[0])
        _, X2, edge2, n_in2, n_out2 = hits2[0]

        self.canvas.create_line(X1[0], X1[1], X2[0], X2[1], fill="#777777", width=2)

        for lam in self.wavelengths:
            n_glass = n_BK7(lam)
            v_exit = refract(v_inside, n_out2, n_glass, self.n_air)  # outward normal into air
            colour = rgb_to_hex(wavelength_to_srgb(lam))
            if v_exit is None:
                n = n_out2
                v_ref = sub(v_inside, mul(n, 2.0 * dot(v_inside, n)))
                P_ref = add(X2, mul(v_ref, 900))
                self.canvas.create_line(X2[0], X2[1], P_ref[0], P_ref[1], fill=colour, dash=(5,3), width=2)
            else:
                P_out = add(X2, mul(v_exit, 1800))
                self.canvas.create_line(X2[0], X2[1], P_out[0], P_out[1], fill=colour, width=3)

def run():
    PrismApp()

if __name__ == "__main__":
    run()