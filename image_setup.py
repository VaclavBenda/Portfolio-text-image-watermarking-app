def get_position_xy(position, img_width, img_height, text_width, text_height, padding=20):
    if position == "Top Left":
        return padding, padding

    elif position == "Top Right":
        return img_width - text_width - padding, padding

    elif position == "Bottom Left":
        return padding, img_height - text_height - padding

    return img_width - text_width - padding, img_height - text_height - padding


def calculate_size(image_width, image_height,  canvas_width, canvas_height):
    scale = min(canvas_width / image_width, canvas_height / image_height)

    return (max(1, int(image_width * scale)), max(1, int(image_height * scale)))
