import tkinter as tk
from tkinter import ttk, filedialog
from tkinter import messagebox
from tkinter import colorchooser
from PIL import Image, ImageTk, ImageDraw, ImageFont
from state import state
from image_setup import get_position_xy, calculate_size
from ui_functions import text_change, position_change, fontsize_change, opacity_change, hex_to_rgb

original_image = None
preview_image = None
tk_preview = None


def upload_image():
    global original_image
    path = filedialog.askopenfilename(
        filetypes=[("Images", "*.png *.jpg *.jpeg *.webp *.bmp")]
    )
    if not path:
        return
    original_image = Image.open(path).convert("RGBA")
    preview()


def render_img_on_original():
    if original_image is None:
        return None

    img = original_image.convert("RGBA")
    draw = ImageDraw.Draw(img)

    text = state["text"]

    try:
        font = ImageFont.truetype("arial.ttf", state["font_size"])
    except OSError:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), text, font=font)

    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    img_width = img.size[0]
    img_height = img.size[1]

    x, y = get_position_xy(state["position"],
                           img_width,
                           img_height,
                           text_width,
                           text_height,
                           padding=20)

    rgb = hex_to_rgb(state["color"])
    alpha = max(0, min(255, int(float(state["opacity"]))))
    draw.text((x, y), text, font=font, fill=(*rgb, alpha))

    return img


def save_file():
    if original_image is None:
        messagebox.showwarning(title="Error", message="No Image, Please upload an image first.")
        return

    final_image = render_img_on_original()
    if final_image is None:
        messagebox.showwarning(title="Error", message="Nothing to save, Generate watermark first.")
        return

    path = filedialog.asksaveasfilename(
        defaultextension=".png",
        filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg;*.jpeg"), ("WEBP", "*.webp"), ("BMP", "*.bmp"),
                   ])

    if not path:
        return

    if path.lower().endswith(".jpg") or path.lower().endswith(".jpeg"):
        final_image = final_image.convert("RGB")
        final_image.save(path, quality=95, optimize=True)
    else:
        final_image.save(path)

    messagebox.showinfo(title="Saved", message="Successfully saved")


def change_color():
    if original_image is None:
        messagebox.showwarning("Put image first")
        return

    color = colorchooser.askcolor(title="Chose text color")
    if color[1]:
        state["color"] = color[1]
        preview()


def preview():
    global preview_image, tk_preview

    if original_image is None:
        canvas.delete("all")
        canvas_width = canvas.winfo_width()
        canvas_height = canvas.winfo_height()
        canvas.create_text(canvas_width // 2, canvas_height // 2,
                           anchor="center",
                           text="Please Upload your image so Watermark can be shown")
        return

    canvas_width = canvas.winfo_width()
    canvas_height = canvas.winfo_height()

    if canvas_width < 2 or canvas_height < 2:
        return

    img_width = original_image.size[0]
    img_height = original_image.size[1]

    new_width, new_height = calculate_size(img_width, img_height, canvas_width, canvas_height)
    resized_img = original_image.resize((new_width, new_height), Image.LANCZOS)
    preview_image = resized_img.convert("RGBA")
    draw = ImageDraw.Draw(preview_image)

    text = state["text"]

    try:
        font = ImageFont.truetype("arial.ttf", state["font_size"])
    except OSError:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    new_img_width = preview_image.size[0]
    new_img_height = preview_image.size[1]

    x, y = get_position_xy(state["position"], new_img_width, new_img_height, text_width, text_height, padding=20)

    alpha = max(0, min(255, int(float(state["opacity"]))))
    rgb = hex_to_rgb(state["color"])
    draw.text((x, y), text, font=font, fill=(*rgb, alpha))

    tk_preview = ImageTk.PhotoImage(preview_image)
    canvas.delete("all")
    canvas.create_image(canvas_width // 2, canvas_height // 2, image=tk_preview, anchor="center")


window = tk.Tk()
window.geometry("1200x800")
window.title("Watermarking App")

window.columnconfigure(0, weight=1)
window.columnconfigure(1, weight=1)
window.rowconfigure(0, weight=1)

left_frame = tk.Frame(window)
right_frame = tk.Frame(window)

left_frame.grid(column=0, row=0, sticky="nsew", pady=20, padx=20)
right_frame.grid(column=1, row=0, sticky="ns", pady=20, padx=20)

left_frame.columnconfigure(0, weight=1)
left_frame.rowconfigure(0, weight=1)

canvas = tk.Canvas(left_frame, background="lightgrey")
canvas.grid(column=0, row=0, sticky="nsew")

watermarket_l = tk.Label(right_frame, text="Watermarking App", font=("Arial", 18, "bold"))
watermarket_l.grid(column=0, row=1, sticky="w", pady=(20, 12))

add_watermark_lf = ttk.LabelFrame(right_frame, text="Add Watermark", padding=12)
add_watermark_lf.grid(column=0, row=2, sticky="ew", pady=180)

add_watermark_lf.columnconfigure(1, weight=1)
add_watermark_lf.rowconfigure(5, weight=1)

text_l = tk.Label(add_watermark_lf, text="Text:")
text_l.grid(column=0, row=0, sticky="w", pady=5)

text_entry = ttk.Entry(add_watermark_lf)
text_entry.grid(column=1, row=0, sticky="ew", pady=5)
text_entry.insert(0, state["text"])

position_l = tk.Label(add_watermark_lf, text="Position:")
position_l.grid(column=0, row=1, sticky="w", pady=5)

position_combobox = ttk.Combobox(add_watermark_lf,
                                 values=["Top Left", "Top Right", "Bottom Left", "Bottom Right"],
                                 state="readonly")

position_combobox.grid(column=1, row=1, sticky="ew", pady=5)
position_combobox.set(state["position"])

fontsize_l = tk.Label(add_watermark_lf, text="Font size:")
fontsize_l.grid(column=0, row=2, sticky="w", pady=5)

fontsize_scale = tk.Scale(add_watermark_lf, from_=10, to=200, orient="horizontal")
fontsize_scale.grid(column=1, row=2, sticky="ew", pady=5)
fontsize_scale.set(state["font_size"])
fontsize_scale.configure(command=lambda value: fontsize_change(value, state, preview))

opacity_l = tk.Label(add_watermark_lf, text="Opacity:")
opacity_l.grid(column=0, row=3, sticky="w", pady=5)

opacity_scale = tk.Scale(add_watermark_lf, from_=0, to=255, orient="horizontal")
opacity_scale.set(state["opacity"])
opacity_scale.configure(command=lambda value: opacity_change(value, state, preview))
opacity_scale.grid(column=1, row=3, sticky="ew", pady=5)

upload_img_button = ttk.Button(add_watermark_lf, text="Upload Image", command=upload_image)
upload_img_button.grid(column=0, row=4, columnspan=2, sticky="ew", pady=5)

change_color_button = ttk.Button(add_watermark_lf, text="Change Color", command=change_color)
change_color_button.grid(column=0, columnspan=2, row=5, sticky="ew", pady=5)

save_button = ttk.Button(add_watermark_lf, text="Save Image", command=save_file)
save_button.grid(column=0, columnspan=2, row=6, sticky="ew", pady=5)

text_entry.bind("<KeyRelease>", lambda event: text_change(event, state, text_entry, preview))
position_combobox.bind("<<ComboboxSelected>>", lambda event: position_change(event, state, position_combobox, preview))
canvas.bind("<Configure>", lambda e: preview())

window.mainloop()
