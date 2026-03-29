import numpy as np
import matplotlib.pyplot as plt

DESCRIPTION = "Refraction andle of single and double rainbows."

def refractive_index_water(f_THz: np.ndarray) -> np.ndarray:
    f_over_1e15 = (f_THz * 1e12) / 1e15  # = f_THz / 1000
    denom = 1.731 - 0.261 * (f_over_1e15 ** 2)
    denom = np.maximum(denom, 1e-12)
    n_sq_minus_1 = 1.0 / np.sqrt(denom)
    n = np.sqrt(1.0 + n_sq_minus_1)
    return n


def spectral_rgb(f_THz: np.ndarray) -> np.ndarray:
    R = np.zeros_like(f_THz, dtype=float)
    G = np.zeros_like(f_THz, dtype=float)
    B = np.zeros_like(f_THz, dtype=float)

    for i, f in enumerate(f_THz):
        if f < 405:
            R[i], G[i], B[i] = (0, 0, 0)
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
            R[i], G[i], B[i] = (0, 0, 0)
    return np.stack([R, G, B], axis=1)



def stationary_thetas(n: np.ndarray):

    x1 = np.clip((4.0 - n**2)/3.0, 0.0, 1.0)
    x2 = np.clip((9.0 - n**2)/8.0, 0.0, 1.0)
    theta1 = np.arcsin(np.sqrt(x1))
    theta2 = np.arcsin(np.sqrt(x2))
    return theta1, theta2


def refraction_angles_inside(n: np.ndarray, theta: np.ndarray):
    s = np.clip(np.sin(theta)/n, -1.0, 1.0)
    return np.arcsin(s)


def critical_angle_inside(n: np.ndarray):
    return np.arcsin(np.clip(1.0/n, -1.0, 1.0))


def plot_challenge_11c(f_min=405.0, f_max=790.0, num=800):
    f = np.linspace(f_min, f_max, num)
    n = refractive_index_water(f)

    # Stationary thetas and refraction angles inside
    theta1, theta2 = stationary_thetas(n)
    phi1 = refraction_angles_inside(n, theta1)  # primary
    phi2 = refraction_angles_inside(n, theta2)  # secondary

    # Critical angle (internal incidence water->air)
    phi_c = critical_angle_inside(n)

    # Convert to degrees
    phi1_deg = np.degrees(phi1)
    phi2_deg = np.degrees(phi2)
    phi_c_deg = np.degrees(phi_c)

    colors = spectral_rgb(f)

    fig, ax = plt.subplots(figsize=(12, 8))

    # Lines (monochrome) + colored scatter for spectral cue
    ax.plot(f, phi1_deg, color="black", lw=2, label="Primary")
    ax.plot(f, phi2_deg, color="black", lw=2, linestyle="--", label="Secondary")
    ax.plot(f, phi_c_deg, color="gray", lw=1.5, linestyle=":", label="Critical angle")

    ax.scatter(f, phi1_deg, c=colors, s=10)
    ax.scatter(f, phi2_deg, c=colors, s=10, marker="s")

    # Aesthetics
    ax.set_title("Refraction angle of single and double rainbows (inside drop) vs frequency", fontsize=16)
    ax.set_xlabel("Frequency / THz", fontsize=12)
    ax.set_ylabel("Refraction angle ø / deg", fontsize=12)
    ax.grid(True, linestyle=":", alpha=0.7)

    # Expected useful window
    ax.set_xlim(f.min(), f.max())
    ax.set_ylim(38, 50)

    # Annotation about loss vs critical angle
    ax.text(0.02, 0.92, "Loss at each internal reflection\nsince ø < critical angle", transform=ax.transAxes,
            fontsize=11, color="dimgray")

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
    fig, ax = plot_challenge_11c()
    import matplotlib.pyplot as plt
    plt.show()


if __name__ == "__main__":
    run()