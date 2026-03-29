import matplotlib.pyplot as plt
import numpy as np

DESCRIPTION = "Plots data of u and v from a spreadsheet and plots a line of best fit."

def run():
    # Load data
    x_vals = []
    y_vals = []

    try:
        with open("challenge2data.txt", "r") as f:
            for line in f:
                parts = line.strip().split(",")
                x_vals.append(float(parts[2]))
                y_vals.append(float(parts[3]))
    except FileNotFoundError:
        print("Error: 'challenge2data.txt' not found.")
        return

    x = np.array(x_vals)
    y = np.array(y_vals)

    # Linear fit
    a, b = np.polyfit(x, y, 1)
    fit_y = a * x + b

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
    ax.plot(x, fit_y, color='red', label=f'Fit: y = {a:.3f}x + {b:.3f}')
    ax.scatter(x, y, color='blue', s=30, label='Data')
    ax.set_xlabel("1/u", fontsize=12)
    ax.set_ylabel("1/v", fontsize=12)
    ax.set_title("Linear Relationship Between 1/u and 1/v", fontsize=14)
    ax.grid(True)
    ax.legend()

    plt.show()

if __name__ == "__main__":
    run()