import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import Normalize
import matplotlib.cm as cm

DESCRIPTION = "Creates a model of primary and secondary rainbows that you would see at sea level (with no topographic obstructions) for different angles of (anti) solar elevation."

def get_refractive_index(f_THz):

    f_Hz = f_THz * 1e12
    f_term = (f_Hz / 1e15) ** 2
    n_squared_minus_1 = 1 / (1.731 - 0.261 * f_term)
    n = np.sqrt(1 + n_squared_minus_1)
    return n


def get_rainbow_colors(frequencies_THz):
    norm = Normalize(vmin=405, vmax=790)
    cmap = cm.get_cmap('jet')
    return cmap(norm(frequencies_THz))


def plot_challenge_11d():


    fig, axes = plt.subplots(2, 2, figsize=(12, 12))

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

    fig.suptitle('Challenge 11d: Rainbow Appearance vs. Solar Elevation', fontsize=18)
    solar_angles_alpha = [5, 20, 30, 40]

    for ax, alpha in zip(axes.flatten(), solar_angles_alpha):

        X = np.linspace(-55, 55, 2000)

        # Create a fine-grained array of frequencies to make a smooth rainbow
        frequencies_thz = np.linspace(405, 790, 100)
        n = get_refractive_index(frequencies_thz)
        colors = get_rainbow_colors(frequencies_thz)

        # Calculate epsilon for all frequencies
        with np.errstate(invalid='ignore'):
            theta_p = np.arcsin(np.sqrt((4 - n ** 2) / 3))
            theta_s = np.arcsin(np.sqrt((9 - n ** 2) / 8))
        phi_p = np.arcsin(np.sin(theta_p) / n)
        phi_s = np.arcsin(np.sin(theta_s) / n)
        epsilon_p_deg = np.rad2deg(4 * phi_p - 2 * theta_p)
        epsilon_s_deg = np.rad2deg(np.pi - 6 * phi_s + 2 * theta_s)

        # Plot a small segment of the arc for each color
        for i in range(len(frequencies_thz)):
            with np.errstate(invalid='ignore'):
                Y_p = np.sqrt(epsilon_p_deg[i] ** 2 - X ** 2) - alpha
                Y_s = np.sqrt(epsilon_s_deg[i] ** 2 - X ** 2) - alpha

            # We only plot points above the horizon (Y > 0)
            ax.scatter(X[Y_p > 0], Y_p[Y_p > 0], color=colors[i], s=2)
            ax.scatter(X[Y_s > 0], Y_s[Y_s > 0], color=colors[i], s=2)

        ax.set_title(f'Solar angle α={alpha}°')
        ax.set_xlim(-55, 55)
        ax.set_ylim(0, 55)
        ax.set_aspect('equal', adjustable='box')
        ax.set_xticks([])
        ax.set_yticks([])
        # Draw horizon line
        ax.axhline(0, color='green', linewidth=2)

    plt.tight_layout(rect=[0, 0.03, 1, 0.95])


def run():
    plot_challenge_11d()
    plt.show()

if __name__ == '__main__':
    run()