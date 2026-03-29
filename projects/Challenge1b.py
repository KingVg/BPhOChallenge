import matplotlib.pyplot as plt
import numpy as np
import math
from matplotlib.collections import LineCollection

DESCRIPTION = "Creates a model of the refractive index of water with frequency(and hence wavelength in a vacuum), over the range 405nm to 790nm."

def getColour(f_THz):
    if f_THz < 405:
        return [0, 0, 0], 'Infrared'
    elif f_THz < 480:
        return [1, 0, 0], 'Red'
    elif f_THz < 510:
        return [1, 127/255, 0], 'Orange'
    elif f_THz < 530:
        return [1, 1, 0], 'Yellow'
    elif f_THz < 600:
        return [0, 1, 0], 'Green'
    elif f_THz < 620:
        return [0, 1, 1], 'Cyan'
    elif f_THz < 680:
        return [0, 0, 1], 'Blue'
    elif f_THz <= 790:
        return [127/255, 0, 1], 'Violet'
    else:
        return [0, 0, 0], 'Black'

def refractiveIdxWater(f_Hz):
    a = 1.731
    b = 0.261
    n = math.sqrt(math.sqrt(1 / (a - (b * (f_Hz / 1e15)**2))) + 1)
    return n

def run():
    # Frequency range in THz
    frequencies_THz = np.linspace(405, 790, num=1500)
    frequencies_Hz = frequencies_THz * 1e12
    n_values = [refractiveIdxWater(f) for f in frequencies_Hz]

    # Prepare segments for gradient line
    points = np.array([frequencies_THz, n_values]).T.reshape(-1, 1, 2)
    segments = np.concatenate([points[:-1], points[1:]], axis=1)

    # Get RGB colors from frequency
    colors = [getColour(f)[0] for f in frequencies_THz]
    lc = LineCollection(segments, colors=colors, linewidths=2)

    # Create figure and maximize
    fig, ax = plt.subplots()
    manager = plt.get_current_fig_manager()
    try:
        manager.window.state('zoomed')
    except AttributeError:
        try:
            manager.window.showMaximized()
        except AttributeError:
            pass

    # Plot
    ax.add_collection(lc)
    ax.set_xlim(frequencies_THz.min(), frequencies_THz.max())
    ax.set_ylim(min(n_values), max(n_values))
    ax.set_xlabel("Frequency (THz)", fontsize=12)
    ax.set_ylabel("Refractive Index of Water", fontsize=12)
    ax.set_title("Dispersion of Water vs Frequency", fontsize=14)
    ax.grid(True)

    plt.show()

if __name__ == "__main__":
    run()