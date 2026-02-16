def text_change(event, state, text_entry, preview):
    state["text"] = text_entry.get()
    preview()


def position_change(event, state, position_combobox, preview):
    state["position"] = position_combobox.get()
    preview()


def fontsize_change(value, state, preview):
    state["font_size"] = int(value)
    preview()


def opacity_change(value, state, preview):
    state["opacity"] = int(float(value))
    preview()


def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))