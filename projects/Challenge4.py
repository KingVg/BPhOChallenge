import matplotlib.pyplot as plt
import numpy as np
import math
from matplotlib.widgets import Slider

DESCRIPTION = "Plots travel time t vs x and hence demonstrate Snell’s Law of refraction."

def run():
    # Initial values
    init_c1 = 345.0
    init_c2 = 230.0
    init_L = 2.0
    y = 1.0

    # Create figure and axis
    fig, ax = plt.subplots()

    # Maximize window
    manager = plt.get_current_fig_manager()
    try:
        manager.window.state('zoomed')
    except AttributeError:
        try:
            manager.window.showMaximized()
        except AttributeError:
            pass

    plt.subplots_adjust(left=0.1, bottom=0.3)
    (line,) = ax.plot([], [], lw=2)
    ax.set_xlabel("x /m")
    ax.set_ylabel("Time of flight /s")
    ax.grid(True)

    # Slider axes
    ax_c1 = plt.axes([0.1, 0.2, 0.8, 0.03])
    ax_c2 = plt.axes([0.1, 0.15, 0.8, 0.03])
    ax_L = plt.axes([0.1, 0.1, 0.8, 0.03])

    # Sliders
    slider_c1 = Slider(ax_c1, 'Speed c1 (m/s)', 100, 500, valinit=init_c1)
    slider_c2 = Slider(ax_c2, 'Speed c2 (m/s)', 100, 500, valinit=init_c2)
    slider_L = Slider(ax_L, 'Total length L (m)', 0.5, 5.0, valinit=init_L)

    # Update function
    def update(val):
        c1 = slider_c1.val
        c2 = slider_c2.val
        L = slider_L.val

        n1 = c2 / c1
        n2 = c1 / c2

        x_vals = np.linspace(0, L, 500)
        y_vals = [(math.sqrt(x**2 + y**2) / (c2 / n1)) + (math.sqrt((L - x)**2 + y**2) / (c1 / n2)) for x in x_vals]

        line.set_data(x_vals, y_vals)
        ax.set_xlim(0, L)
        ax.set_ylim(min(y_vals), max(y_vals))
        fig.canvas.draw_idle()

    # Connect sliders
    slider_c1.on_changed(update)
    slider_c2.on_changed(update)
    slider_L.on_changed(update)

    # Initial plot
    update(None)
    plt.show()

if __name__ == "__main__":
    run()