import reflex as rx
from demo_app.components.navbar import navbar
from demo_app.components.footer import footer

def sunum() -> rx.Component:
    return rx.vstack(
        navbar(active_url="/sunum"),
        rx.box(
            rx.vstack(
                rx.heading("Sunum", size="8", margin_bottom="20px"),
                rx.text(
                    "Aşağıda staj sürecim boyunca geliştirdiğim projelerin ve elde ettiğim sonuçların detaylı sunum videosunu izleyebilirsiniz.",
                    margin_bottom="20px",
                    text_align="center"
                ),
                rx.video(
                    url="/Staj Sunum.mp4",
                    width="100%",
                    controls=True,
                    margin_bottom="20px",
                    border_radius="10px",
                    box_shadow="0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1)"
                ),
                width="min(1200px, calc(100% - 32px))",
                margin="0 auto",
                padding="40px 0",
            ),
            width="100%",
            flex="1",
        ),
        footer(),
        spacing="0",
        min_height="100vh",
        justify_content="space-between"
    )
