import matplotlib.pyplot as plt
import numpy as np
import math

DESCRIPTION = "Creates a model of the refractive index of crown glass."

def refractiveIdxCrownGlass(wavelength_nm):
    x = wavelength_nm / 1000  # Convert nm to microns
    # Sellmeier coefficients
    a = [1.03961212, 0.231792344, 1.01146945]
    b = [0.00600069867, 0.0200179144, 103.560653]
    y = sum((a[k] * x**2) / (x**2 - b[k]) for k in range(3))
    return math.sqrt(1 + y)

def run():
    # Wavelength range in nm
    wavelengths_nm = np.linspace(400, 800, num=1000)
    n_values = [refractiveIdxCrownGlass(w) for w in wavelengths_nm]

    # Create figure and maximize window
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
    ax.plot(wavelengths_nm, n_values, color='blue', linewidth=2)
    ax.set_xlabel("Wavelength (nm)", fontsize=12)
    ax.set_ylabel("Refractive Index (n)", fontsize=12)
    ax.set_title("Dispersion of Crown Glass", fontsize=14)
    ax.grid(True)

    plt.show()

if __name__ == "__main__":
    run()