import reflex as rx
from demo_app.style import PIXEL_LINE, MUTED_COLOR

def footer() -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.hstack(
                rx.image(src="/pixel_email.png", width="38px", height="38px", image_rendering="pixelated"),
                rx.link("senaamine2018@gmail.com", href="mailto:senaamine2018@gmail.com", color=PIXEL_LINE, font_weight="bold", font_family="Courier New", font_size="0.85rem", text_decoration="none"),
                align_items="center",
                spacing="3",
            ),
            rx.hstack(
                rx.link(
                    rx.image(src="/pixel_linkedin.png", width="38px", height="38px", image_rendering="pixelated", transition="transform 0.2s", _hover={"transform": "scale(1.2)"}),
                    href="https://www.linkedin.com/in/sena-öz-592151322/",
                    is_external=True
                ),
                rx.link(
                    rx.image(src="/pixel_github.png", width="38px", height="38px", image_rendering="pixelated", transition="transform 0.2s", _hover={"transform": "scale(1.2)"}),
                    href="https://github.com/SENA-o7/Computer-Vision-Internship",
                    is_external=True
                ),
                spacing="4"
            ),
            width="100%",
            justify_content="center",
            spacing="8",
            margin_bottom="24px"
        ),
        width="100%",
        padding_top="60px",
        padding_bottom="32px",
    )
