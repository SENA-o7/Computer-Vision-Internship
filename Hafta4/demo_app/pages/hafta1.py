import reflex as rx
from demo_app.components.navbar import navbar
from demo_app.components.footer import footer
from demo_app.style import pixel_box_style, icon_button
from demo_app.state import AppState

def hafta1() -> rx.Component:
    return rx.vstack(
        navbar(active_url="/hafta1"),
        rx.box(
            rx.vstack(
                rx.heading("Hafta 1 - Temel Görüntü İşleme (OpenCV)", size="8", margin_bottom="20px"),
                rx.text(
                    "İlk haftada OpenCV ile resim okuma, filtreleme (grayscale, blur), "
                    "ve piksel tabanlı temel operasyonlar öğrenildi.",
                    margin_bottom="20px"
                ),
                
                rx.box(
                    rx.heading("Hafta 1 Adımları", size="4", margin_bottom="10px"),
                    rx.text("Bu uygulamada çalışabilmesi için Jupyter Notebook uygulamaları Python koduna çevrilmiştir. İstediğinize tıklayarak sonuçları görebilirsiniz.", margin_bottom="15px"),
                    
                    rx.grid(
                        icon_button("Renk Uzayları", "/pixel_bear.png", on_click=AppState.launch_script("Hafta1/notebook_cells_py", "01_code.py"), width="100%"),
                        icon_button("Renk Analizi", "/pixel_flower.png", on_click=AppState.launch_script("Hafta1/notebook_cells_py", "02_code.py"), width="100%"),
                        icon_button("Eşikleme", "/pixel_bug.png", on_click=AppState.launch_script("Hafta1/notebook_cells_py", "03_code.py"), width="100%"),
                        icon_button("Kenar Bulma", "/pixel_mushroom.png", on_click=AppState.launch_script("Hafta1/notebook_cells_py", "04_code.py"), width="100%"),
                        icon_button("Kontur Çıkarma", "/pixel_bunny.png", on_click=AppState.launch_script("Hafta1/notebook_cells_py", "05_code.py"), width="100%"),
                        icon_button("Morfolojik İşlemler", "/pixel_bear.png", on_click=AppState.launch_script("Hafta1/notebook_cells_py", "06_code.py"), width="100%"),
                        icon_button("Temel Dönüşümler", "/pixel_flower.png", on_click=AppState.launch_script("Hafta1/notebook_cells_py", "07_code.py"), width="100%"),
                        columns="2",
                        spacing="4"
                    ),
                    **pixel_box_style,
                    width="100%"
                ),
                
                width="min(720px, calc(100% - 32px))",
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
