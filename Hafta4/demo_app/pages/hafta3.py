import reflex as rx
from demo_app.components.navbar import navbar
from demo_app.components.footer import footer
from demo_app.style import pixel_box_style, icon_button
from demo_app.state import AppState

def hafta3() -> rx.Component:
    return rx.vstack(
        navbar(active_url="/hafta3"),
        rx.box(
            rx.vstack(
                rx.heading("Hafta 3 - YOLO ile Nesne Tespiti", size="8", margin_bottom="20px"),
                rx.text(
                    "Üçüncü haftada Ultralytics YOLOv11 modelleriyle (Nano/Medium/X) gerçek zamanlı nesne tespiti "
                    "(Object Detection) gerçekleştirildi. Yapılan analizler sonucunda, donanımı gereksiz yere yormadan "
                    "optimum işlem performansı ve yüksek tespit doğruluğu sunduğu için projelerde YOLOv11m (Medium) modeli standart olarak belirlenmiştir.",
                    margin_bottom="20px",
                    text_align="justify"
                ),
                
                rx.box(
                    rx.heading("YOLO Tespit Adımları", size="4", margin_bottom="10px"),
                    rx.text("Python dosyalarının çalışma sonuçlarını aşağıdan tıklayarak görebilirsiniz:", margin_bottom="15px"),
                    
                    rx.grid(
                        icon_button("Araç Tespiti", "/pixel_mushroom.png", on_click=AppState.launch_script("Hafta 3/car", "arac_tespit.py"), width="100%"),
                        icon_button("Günlük Nesne Tespiti", "/pixel_bunny.png", on_click=AppState.launch_script("Hafta 3/nesne", "nesne_tespiti.py"), width="100%"),
                        icon_button("İnsan Sayma (Video)", "/pixel_bear.png", on_click=AppState.launch_script("Hafta 3/people", "Yolo_ile_insan_sayma.py"), width="100%"),
                        icon_button("İnsan Sayma (Foto)", "/pixel_flower.png", on_click=AppState.launch_script("Hafta 3/people", "Yolo_ile_insan_sayma_foto.py"), width="100%"),
                        icon_button("Kalabalık İnsan Sayma", "/pixel_bug.png", on_click=AppState.launch_script("Hafta 3/people", "yolo_ile_insan_sayma_kalabalik.py"), width="100%"),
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
