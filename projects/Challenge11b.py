import numpy as np
import matplotlib.pyplot as plt

DESCRIPTION = "Graph of rainbow elevation epsilon vs frequency of light."

def refractive_index_water(f_THz: np.ndarray) -> np.ndarray:

    f_over_1e15 = (f_THz * 1e12) / 1e15  # = f_THz / 1000
    denom = 1.731 - 0.261 * (f_over_1e15 ** 2)

    denom = np.maximum(denom, 1e-9)
    n_sq_minus_1 = 1.0 / np.sqrt(denom)
    n = np.sqrt(1.0 + n_sq_minus_1)
    return n

def spectral_rgb(f_THz):
    R = np.zeros_like(f_THz, dtype=float)
    G = np.zeros_like(f_THz, dtype=float)
    B = np.zeros_like(f_THz, dtype=float)

    for i, f in enumerate(f_THz):
        if f < 405:
            R[i], G[i], B[i] = (0, 0, 0)  # Infrared (out of range)
        elif f < 480:   # Red
            R[i], G[i], B[i] = (1, 0, 0)
        elif f < 510:   # Orange
            R[i], G[i], B[i] = (1, 127/255, 0)
        elif f < 530:   # Yellow
            R[i], G[i], B[i] = (1, 1, 0)
        elif f < 600:   # Green
            R[i], G[i], B[i] = (0, 1, 0)
        elif f < 620:   # Cyan
            R[i], G[i], B[i] = (0, 1, 1)
        elif f < 680:   # Blue
            R[i], G[i], B[i] = (0, 0, 1)
        elif f <= 790:  # Violet
            R[i], G[i], B[i] = (127/255, 0, 1)
        else:
            R[i], G[i], B[i] = (0, 0, 0)  # UV (out of range)
    return np.stack([R, G, B], axis=1)

def primary_elevation_deg(n: np.ndarray) -> np.ndarray:
    theta = np.arcsin(np.sqrt((4.0 - n**2) / 3.0))
    phi = np.arcsin(np.sin(theta) / n)
    eps = 4.0 * phi - 2.0 * theta
    return np.degrees(eps)


def secondary_elevation_deg(n: np.ndarray) -> np.ndarray:
    theta = np.arcsin(np.sqrt((9.0 - n**2) / 8.0))
    phi = np.arcsin(np.sin(theta) / n)
    eps = np.pi - 6.0 * phi + 2.0 * theta
    return np.degrees(eps)

def plot_challenge_11b(f_min=405.0, f_max=790.0, num=1000, cmap_name="turbo"):
    f = np.linspace(f_min, f_max, num)
    n = refractive_index_water(f)

    # Compute elevations
    eps1 = primary_elevation_deg(n)
    eps2 = secondary_elevation_deg(n)

    # Colors along frequency axis
    colors = spectral_rgb(f)

    # Plot
    fig, ax = plt.subplots(figsize=(12, 8))

    # Lines
    ax.plot(f, eps1, color="black", lw=2, alpha=0.6, label="Primary (line)")
    ax.plot(f, eps2, color="black", lw=2, alpha=0.6, linestyle="--", label="Secondary (line)")

    # Colored points to show spectral mapping
    ax.scatter(f, eps1, c=colors, s=10, label="Primary (colored)")
    ax.scatter(f, eps2, c=colors, s=10, marker="s", label="Secondary (colored)")

    # Axes and labels
    ax.set_title("Challenge 11b: Elevation of single and double rainbows vs frequency", fontsize=16)
    ax.set_xlabel("Frequency / THz", fontsize=12)
    ax.set_ylabel("Elevation ε / deg", fontsize=12)
    ax.grid(True, linestyle=":", alpha=0.7)

    # Expected ranges and reference bands
    ax.set_xlim(f.min(), f.max())
    ax.set_ylim(40, 54)
    ax.axhline(42.5, color="gray", linestyle="--", alpha=0.4)
    ax.axhline(40.9, color="gray", linestyle="--", alpha=0.4)
    ax.axhline(53.0, color="gray", linestyle="--", alpha=0.4)
    ax.axhline(50.2, color="gray", linestyle="--", alpha=0.4)

    # Annotations
    ax.text(0.02, 0.92, "Primary ≈ 40.9–42.5°", transform=ax.transAxes, fontsize=11, color="dimgray")
    ax.text(0.02, 0.87, "Secondary ≈ 50.2–53.0°", transform=ax.transAxes, fontsize=11, color="dimgray")

    ax.legend(loc="lower right")
    plt.tight_layout()

    try:
        mngr = plt.get_current_fig_manager()
        try:
            mngr.window.state("zoomed")
        except Exception:
            try:
                mngr.window.showMaximized()
            except Exception:
                pass
    except Exception:
        pass

    return fig, ax


def run():
    fig, ax = plot_challenge_11b()
    plt.show()


if __name__ == "__main__":
    run()