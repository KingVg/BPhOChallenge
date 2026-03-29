import numpy as np
import matplotlib.pyplot as plt

DESCRIPTION = "Recreates given graphs using our model of glass refractive index and dispersion in a triangular prism."

def n_BK7(lambda_nm: float) -> float:
    x = lambda_nm / 1000.0
    B = np.array([1.03961212, 0.231792344, 1.01146945])
    C = np.array([0.00600069867, 0.0200179144, 103.560653])
    y = np.sum((B * x**2) / (x**2 - C))
    return np.sqrt(1.0 + y)

def wavelength_nm_from_frequency_THz(f_THz: float) -> float:
    c = 299_792_458.0
    f_Hz = f_THz * 1e12
    lam_m = c / f_Hz
    return lam_m * 1e9

def prism_output(alpha_deg, theta_i_deg, n_glass, n_air=1.0):
    alpha = np.deg2rad(alpha_deg)
    theta_i = np.deg2rad(theta_i_deg)
    sin_r1 = (n_air / n_glass) * np.sin(theta_i)
    sin_r1 = np.clip(sin_r1, -1.0, 1.0)
    r1 = np.arcsin(sin_r1)
    r2 = alpha - r1
    sin_theta_t = (n_glass / n_air) * np.sin(r2)
    valid = np.abs(sin_theta_t) <= 1.0
    theta_t = np.full_like(theta_i, np.nan)
    theta_t[valid] = np.arcsin(np.clip(sin_theta_t[valid], -1.0, 1.0))
    delta = np.full_like(theta_i, np.nan)
    delta[valid] = theta_i[valid] + theta_t[valid] - alpha
    return np.rad2deg(theta_t), np.rad2deg(delta), valid


def wavelength_to_srgb(lam_nm: float):
    w = lam_nm
    if w < 380: w = 380
    if w > 780: w = 780
    if 380 <= w < 440:
        t = (w - 380) / (440 - 380)
        R, G, B = (-(t) + 1.0), 0.0, 1.0
    elif 440 <= w < 490:
        t = (w - 440) / (490 - 440)
        R, G, B = 0.0, t, 1.0
    elif 490 <= w < 510:
        t = (w - 490) / (510 - 490)
        R, G, B = 0.0, 1.0, (-(t) + 1.0)
    elif 510 <= w < 580:
        t = (w - 510) / (580 - 510)
        R, G, B = t, 1.0, 0.0
    elif 580 <= w < 645:
        t = (w - 580) / (645 - 580)
        R, G, B = 1.0, (-(t) + 1.0), 0.0
    else:
        R, G, B = 1.0, 0.0, 0.0
    if 380 <= w < 420:
        a = 0.3 + 0.7 * (w - 380) / (420 - 380)
    elif 420 <= w < 701:
        a = 1.0
    else:
        a = 0.3 + 0.7 * (780 - w) / (780 - 700)
    gamma = 0.8
    def adj(c):
        c = max(0.0, min(1.0, c * a))
        return c ** gamma
    return (adj(R), adj(G), adj(B))

def spectral_rainbow_colors(n: int):
    wl = np.linspace(650, 400, n)
    return [wavelength_to_srgb(l) for l in wl]




def run():
    f_THz = 542.5
    alpha_deg = 45.0
    lambda_nm = wavelength_nm_from_frequency_THz(f_THz)
    n = n_BK7(lambda_nm)
    theta_i_deg = np.linspace(0.0, 89.9, 3001)
    theta_t_deg, delta_deg, valid = prism_output(alpha_deg, theta_i_deg, n)

    fig, axs = plt.subplots(1, 3, figsize=(16, 5), dpi=110)
    try:
        mng = plt.get_current_fig_manager()
        try:
            mng.window.state('zoomed')
        except:
            try:
                mng.window.showMaximized()
            except:
                try:
                    mng.frame.Maximize(True)
                except:
                    try:
                        mng.full_screen_toggle()
                    except:
                        pass
    except:
        pass


    ax = axs[0]
    ax.plot(theta_i_deg[valid], theta_t_deg[valid], color="tab:blue", lw=2, label=r"$\theta_t$")
    ax.set_xlabel(r"$\theta_i$ / deg")
    ax.set_ylabel(r"$\theta_t$ / deg")
    ax.set_title(fr"Transmission vs incidence ($\alpha={alpha_deg}^\circ$)")
    ax.grid(True, ls=":", alpha=0.6)
    if np.any(valid):
        idx_max = np.nanargmax(theta_t_deg)
        x0, y0 = theta_i_deg[idx_max], theta_t_deg[idx_max]
        dy = np.gradient(theta_t_deg, theta_i_deg)
        m = dy[idx_max]
        x_tan = np.linspace(max(0, x0 - 8), min(89.9, x0 + 8), 200)
        y_tan = y0 + m * (x_tan - x0)
        ax.plot(x_tan, y_tan, linestyle="--", color="crimson", lw=2.5, label="Tangent at max")
        ax.scatter([x0], [y0], color="crimson", s=40, zorder=3)
        ax.legend()

    ax = axs[1]
    ax.plot(theta_i_deg[valid], delta_deg[valid], color="tab:green", lw=2)
    ax.set_xlabel(r"$\theta_i$ / deg")
    ax.set_ylabel(r"$\delta$ / deg")
    ax.set_title(fr"Deflection vs incidence ($\alpha={alpha_deg}^\circ$)")
    ax.grid(True, ls=":", alpha=0.6)
    if np.any(valid):
        idx_min = np.nanargmin(delta_deg)
        ax.scatter(theta_i_deg[idx_min], delta_deg[idx_min], color="orange", s=40, zorder=3)


    apex_list = [80, 75, 70, 65, 60, 55, 50, 45,
                 40, 35, 30, 25, 20, 15, 10]
    colors = spectral_rainbow_colors(len(apex_list))
    ax = axs[2]
    for alpha_i, col in zip(apex_list, colors):
        theta_t_i, delta_i, valid_i = prism_output(alpha_i, theta_i_deg, n)
        ax.plot(theta_i_deg[valid_i], delta_i[valid_i], lw=1.7, color=col, label=fr"$\alpha={alpha_i}^\circ$")
    ax.set_xlabel(r"$\theta_i$ / deg")
    ax.set_ylabel(r"$\delta$ / deg")
    ax.set_title("Deflection for multiple apex angles")
    ax.grid(True, ls=":", alpha=0.6)
    ax.legend(ncol=2, fontsize=8, frameon=False)

    fig.tight_layout()
    plt.show()

if __name__ == "__main__":
    run()