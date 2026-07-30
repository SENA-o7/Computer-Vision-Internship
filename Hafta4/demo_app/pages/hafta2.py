import reflex as rx
from demo_app.components.navbar import navbar
from demo_app.components.footer import footer
from demo_app.style import pixel_box_style, icon_button
from demo_app.state import AppState

def hafta2() -> rx.Component:
    return rx.vstack(
        navbar(active_url="/hafta2"),
        rx.box(
            rx.vstack(
                rx.heading("Hafta 2 - Video İşleme ve Nesne Sayma", size="8", margin_bottom="20px"),
                rx.text(
                    "İkinci haftada klasik bilgisayarlı görü algoritmaları kullanılarak nesne tespitinin temel adımları gerçekleştirilmiştir. "
                    "Görüntüler üzerinde gürültü temizleme (ön işleme) yapıldıktan sonra, Canny algoritmasıyla nesne sınırları (kenar) ve "
                    "Shi-Tomasi yöntemiyle güçlü referans noktaları (köşe) bulunmuştur. Son aşamada ise kontur analizleri uygulanarak "
                    "nesnelerin dış sınırları başarıyla izole edilmiştir.",
                    margin_bottom="30px",
                    text_align="justify"
                ),
                
                rx.box(
                    rx.heading("Hafta 2 Adımları", size="4", margin_bottom="10px"),
                    rx.text("Bu uygulamada çalışabilmesi için Jupyter Notebook uygulamaları Python koduna çevrilmiştir. Sonuçları tıklayarak görebilirsiniz.", margin_bottom="15px"),
                    
                    rx.grid(
                        icon_button("Kenar/Köşe", "/pixel_bug.png", on_click=AppState.launch_script("Hafta 2/notebook_cells_py", "adim_02.py"), width="100%"),
                        icon_button("Template Match", "/pixel_mushroom.png", on_click=AppState.launch_script("Hafta 2/notebook_cells_py", "adim_03.py"), width="100%"),
                        icon_button("Watershed", "/pixel_bunny.png", on_click=AppState.launch_script("Hafta 2/notebook_cells_py", "adim_04.py"), width="100%"),
                        icon_button("Yüz & Gülümseme", "/pixel_bear.png", on_click=AppState.launch_script("Hafta 2/notebook_cells_py", "adim_05.py"), width="100%"),
                        icon_button("HOG İnsan", "/pixel_flower.png", on_click=AppState.launch_script("Hafta 2/notebook_cells_py", "adim_06.py"), width="100%"),
                        icon_button("Haar Yüz", "/pixel_bug.png", on_click=AppState.launch_script("Hafta 2/notebook_cells_py", "adim_07.py"), width="100%"),
                        icon_button("HOG & MIL Takip", "/pixel_mushroom.png", on_click=AppState.launch_script("Hafta 2/notebook_cells_py", "adim_08.py"), width="100%"),
                        icon_button("At Analizi", "/pixel_bunny.png", on_click=AppState.launch_script("Hafta 2/notebook_cells_py", "adim_09.py"), width="100%"),
                        icon_button("Geyik Analizi", "/pixel_bear.png", on_click=AppState.launch_script("Hafta 2/notebook_cells_py", "adim_10.py"), width="100%"),
                        icon_button("Pose Squat", "/pixel_flower.png", on_click=AppState.launch_script("Hafta 2/notebook_cells_py", "adim_11.py"), width="100%"),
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
