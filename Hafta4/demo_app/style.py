import reflex as rx

BG_COLOR = "#f7f4ed"
TEXT_COLOR = "#2c1a0e"
MUTED_COLOR = "rgba(44, 26, 14, 0.55)"

PIXEL_BG = "#f8f3e7"
PIXEL_PANEL = "#efe7d6"
PIXEL_LINE = "#3b2111"
PIXEL_ACCENT = "#b1464a"
PIXEL_SHADOW = "#cbbda1"

style = {
    "background_color": BG_COLOR,
    "color": TEXT_COLOR,
    "font_family": '"Iowan Old Style", "Palatino Linotype", serif',
    "::selection": {
        "background_color": PIXEL_ACCENT,
        "color": "white",
    },
}

pixel_box_style = {
    "background_color": PIXEL_PANEL,
    "border": f"2px solid {PIXEL_LINE}",
    "box_shadow": f"4px 4px 0 {PIXEL_SHADOW}",
    "padding": "20px",
    "margin_bottom": "20px",
    "position": "relative",
}

pixel_button_style = {
    "background": "transparent",
    "border": "none",
    "color": PIXEL_LINE,
    "cursor": "pointer",
    "padding": "8px 12px",
    "font_family": '"Dogica", "Courier New", monospace',
    "font_size": "0.65rem",
    "letter_spacing": "0.1em",
    "text_transform": "uppercase",
    "transition": "color 0.2s, transform 0.2s",
    "_hover": {
        "color": PIXEL_ACCENT,
        "transform": "translateY(-2px)",
        "text_decoration": "underline",
        "text_decoration_thickness": "2px",
        "text_underline_offset": "4px",
    }
}

def icon_button(text: str, icon_src: str, on_click, width="100%"):
    return rx.button(
        rx.hstack(
            rx.image(src=icon_src, width="36px", height="36px", image_rendering="pixelated"),
            rx.text(text, font_weight="bold"),
            align_items="center",
            spacing="3",
            width="100%"
        ),
        on_click=on_click,
        width=width,
        background_color="rgba(255, 255, 255, 0.7)",
        color=TEXT_COLOR,
        border=f"2px solid {PIXEL_LINE}",
        border_radius="4px",
        padding="12px 16px",
        transition="transform 0.1s, background-color 0.1s",
        _hover={
            "transform": "translateY(-2px)",
            "background_color": "white",
            "box_shadow": f"2px 2px 0 {PIXEL_SHADOW}"
        }
    )
