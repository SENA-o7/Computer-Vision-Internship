import reflex as rx
from demo_app.style import PIXEL_PANEL, PIXEL_LINE, PIXEL_ACCENT, pixel_button_style

def navbar() -> rx.Component:
    return rx.hstack(
        rx.link(rx.button("Ana Sayfa", **pixel_button_style), href="/", text_decoration="none"),
        rx.link(rx.button("Hafta 1", **pixel_button_style), href="/hafta1", text_decoration="none"),
        rx.link(rx.button("Hafta 2", **pixel_button_style), href="/hafta2", text_decoration="none"),
        rx.link(rx.button("Hafta 3", **pixel_button_style), href="/hafta3", text_decoration="none"),
        rx.link(rx.button("Sena'nın Minik Projeleri", **pixel_button_style), href="/ar-games", text_decoration="none"),
        rx.link(rx.button("Sunum", **pixel_button_style), href="/sunum", text_decoration="none"),
        width="100%",
        padding="18px 24px",
        background_color=PIXEL_PANEL,
        border_bottom=f"2px solid {PIXEL_LINE}",
        position="sticky",
        top="0",
        z_index="100",
        justify_content="center",
        align_items="center",
        spacing="6",
        box_shadow="0 4px 12px rgba(21, 21, 21, 0.06)",
    )
