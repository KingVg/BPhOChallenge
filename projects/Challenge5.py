import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
import tkinter as tk
from tkinter import filedialog
from matplotlib.widgets import Button

DESCRIPTION = "Computes the locations of the pixel coordinates that constitute a virtual image in a plane mirror."

# Initial object and mirror positions
object_x, object_y = -500, 0
mirror_x = 0
img_array = None
flipped_array = None
img_obj = None
virtual_obj = None

def load_image(event=None):
    global img_array, flipped_array, img_obj, virtual_obj, object_x, object_y

    # File dialog
    root = tk.Tk()
    root.withdraw()
    img_path = filedialog.askopenfilename(title="Select an image", filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.bmp")])
    if not img_path:
        print("No image selected.")
        return

    # Load and flip image
    img = Image.open(img_path)
    flipped_img = img.transpose(Image.FLIP_LEFT_RIGHT)
    img_array = np.array(img)
    flipped_array = np.array(flipped_img)

    # Remove previous images if any
    if img_obj:
        img_obj.remove()
    if virtual_obj:
        virtual_obj.remove()

    # Display images
    img_obj = ax.imshow(img_array, extent=[object_x, object_x + img.width, object_y, object_y + img.height])
    virtual_obj = ax.imshow(flipped_array, extent=[0, 0, 0, 0])
    update_image()

def update_image():
    if img_array is None or flipped_array is None:
        return
    img_width = img_array.shape[1]
    img_height = img_array.shape[0]
    img_obj.set_extent([object_x, object_x + img_width, object_y, object_y + img_height])
    distance = mirror_x - object_x
    virtual_x = mirror_x + distance - img_width
    virtual_obj.set_extent([virtual_x, virtual_x + img_width, object_y, object_y + img_height])
    fig.canvas.draw_idle()

def on_key(event):
    global object_x, object_y
    if event.key == 'left':
        object_x -= 10
    elif event.key == 'right':
        object_x += 10
    elif event.key == 'up':
        object_y += 10
    elif event.key == 'down':
        object_y -= 10
    update_image()

def run():
    global fig, ax, img_obj, virtual_obj

    # Setup plot
    fig, ax = plt.subplots()
    manager = plt.get_current_fig_manager()
    try:
        manager.window.state('zoomed')
    except AttributeError:
        try:
            manager.window.showMaximized()
        except AttributeError:
            pass

    fig.canvas.manager.set_window_title('Mirror Image Simulation')
    ax.set_xlim(-600, 600)
    ax.set_ylim(-400, 400)
    ax.grid(True)

    # Mirror line
    ax.axvline(mirror_x, color='black', linestyle='--')

    # Upload button
    button_ax = plt.axes([0.8, 0.92, 0.15, 0.05])
    upload_button = Button(button_ax, 'Upload Image')
    upload_button.on_clicked(load_image)

    fig.canvas.mpl_connect('key_press_event', on_key)
    plt.show()

# Launch
if __name__ == "__main__":
    run()