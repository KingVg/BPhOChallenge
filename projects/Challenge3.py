import matplotlib.pyplot as plt
import numpy as np
import math
from matplotlib.widgets import Slider

DESCRIPTION = "Plots t vs x and confirms the travel time is minimized when x = L/2, which implies the angle of incidence theta equals the angle of reflection phi."

def run():
    # Initial values
    init_c = 3e8
    init_n = 1.0
    init_L = 2.0
    y = 3.0

    # Create figure and axis
    fig, ax = plt.subplots()

    manager = plt.get_current_fig_manager()
    try:
        manager.window.state('zoomed')  # For TkAgg backend on Windows
    except AttributeError:
        try:
            manager.window.showMaximized()  # For Qt backend
        except AttributeError:
            pass  # Fallback if backend doesn't support window maximization

    plt.subplots_adjust(left=0.1, bottom=0.35)
    x_vals = np.linspace(0, init_L, 500)
    (line,) = ax.plot([], [], lw=2)
    ax.set_xlabel("x /m")
    ax.set_ylabel("Time of flight /s")
    ax.grid(True)

    # Slider axes
    ax_c = plt.axes([0.1, 0.25, 0.8, 0.03])
    ax_n = plt.axes([0.1, 0.2, 0.8, 0.03])
    ax_L = plt.axes([0.1, 0.15, 0.8, 0.03])

    # Sliders
    slider_c = Slider(ax_c, 'Speed of light c (m/s)', 1e8, 5e8, valinit=init_c)
    slider_n = Slider(ax_n, 'Refractive index n', 0.5, 2.0, valinit=init_n)
    slider_L = Slider(ax_L, 'Total length L (m)', 0.5, 5.0, valinit=init_L)

    # Update function
    def update(val):
        c = slider_c.val
        n = slider_n.val
        L = slider_L.val
        x_vals = np.linspace(0, L, 500)
        y_vals = [(math.sqrt(x**2 + y**2) / (c / n)) + (math.sqrt((L - x)**2 + y**2) / (c / n)) for x in x_vals]
        line.set_data(x_vals, y_vals)
        ax.set_xlim(0, L)
        ax.set_ylim(min(y_vals), max(y_vals))
        fig.canvas.draw_idle()

    # Connect sliders
    slider_c.on_changed(update)
    slider_n.on_changed(update)
    slider_L.on_changed(update)

    # Initial plot
    update(None)
    plt.show()

if __name__ == "__main__":
    run()