import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
import matplotlib.cm as cm

DESCRIPTION = "Graph of rainbow elevation epsilon vs angle of incidence theta "

def get_refractive_index(f_THz):
    # Convert frequency from THz to Hz for the formula
    f_Hz = f_THz * 1e12

    # The term inside the formula
    f_term = (f_Hz / 1e15) ** 2

    # Calculate (n^2 - 1) by rearranging the formula
    n_squared_minus_1 = 1 / (1.731 - 0.261 * f_term)

    # Solve for n
    n = np.sqrt(1 + n_squared_minus_1)
    return n


def get_rainbow_colors(frequencies_THz):
    # Normalize the frequency range (405-790 THz) to the interval [0, 1]
    norm = Normalize(vmin=405, vmax=790)
    # We use the 'jet' colormap which gives a nice rainbow spectrum.
    cmap = cm.get_cmap('jet')
    return cmap(norm(frequencies_THz))


def plot_challenge_11a():
    fig, ax = plt.subplots(figsize=(12, 8))
    theta_deg = np.linspace(0, 90, 500)
    theta_rad = np.deg2rad(theta_deg)
    frequencies_to_plot = {'Red': 430, 'Green': 550, 'Violet': 720}

    manager = plt.get_current_fig_manager()
    try:
        manager.window.state('zoomed')
    except AttributeError:
        try:
            manager.window.showMaximized()
        except AttributeError:
            pass

    for color_name, f_thz in frequencies_to_plot.items():
        n = get_refractive_index(f_thz)
        phi_rad = np.arcsin(np.sin(theta_rad) / n)
        epsilon_primary_rad = 4 * phi_rad - 2 * theta_rad
        epsilon_secondary_rad = np.pi - 6 * phi_rad + 2 * theta_rad
        color = get_rainbow_colors(np.array([f_thz]))[0]
        ax.plot(theta_deg, np.rad2deg(epsilon_primary_rad), color=color, label=f'Primary ({color_name})')
        ax.plot(theta_deg, np.rad2deg(epsilon_secondary_rad), color=color, linestyle='--',
                label=f'Secondary ({color_name})')

    ax.set_title('Challenge 11a: Rainbow Elevation vs. Angle of Incidence', fontsize=16)
    ax.set_xlabel('Angle of Incidence θ /deg', fontsize=12)
    ax.set_ylabel('Elevation of Deflected Beam ε /deg', fontsize=12)
    ax.set_xlim(0, 90)
    ax.set_ylim(0, 180)
    ax.grid(True, linestyle=':', alpha=0.7)
    ax.legend()
    ax.axhline(42, color='gray', linestyle='-.', alpha=0.5)
    ax.axhline(51, color='gray', linestyle='-.', alpha=0.5)
    ax.text(5, 43, 'Primary Rainbow Angle (~40-42°)', fontsize=10)
    ax.text(5, 52, 'Secondary Rainbow Angle (~50-53°)', fontsize=10)

def run():
    plot_challenge_11a()
    plt.show()

if __name__ == '__main__':
    run()