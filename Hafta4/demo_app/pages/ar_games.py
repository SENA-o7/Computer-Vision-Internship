import reflex as rx
from demo_app.components.navbar import navbar
from demo_app.components.footer import footer
from demo_app.style import pixel_box_style, icon_button
from demo_app.state import AppState

def game_card(title: str, description: str, script_name: str, icon_src: str) -> rx.Component:
    return rx.box(
        rx.heading(title, size="4", margin_bottom="10px"),
        rx.text(description, margin_bottom="15px", font_size="0.9rem"),
        icon_button("Projeyi Başlat", icon_src, on_click=AppState.launch_script("senanin", script_name)),
        **pixel_box_style,
        width="100%"
    )

def ar_games() -> rx.Component:
    return rx.vstack(
        navbar(active_url="/ar-games"),
        rx.box(
            rx.vstack(
                rx.heading("Sena'nın Minik Projeleri", size="8", margin_bottom="20px"),
                rx.text("Bu kısımda ise yapay zeka ve görüntü işleme eğitimim sırasında internette görüp denemek istediğim, pratik yapmak amacıyla geliştirdiğim minik projeler yer almaktadır.", margin_bottom="20px"),
                
                rx.grid(
                    game_card(
                        "Fruit Ninja Clone", 
                        "İşaret parmağınızı kılıç gibi kullanarak meyveleri kestiğiniz oyun.", 
                        "fruit_ninja.py",
                        "/pixel_sword.png"
                    ),
                    game_card(
                        "AR Araba Yarışı", 
                        "El hareketlerinizle arabayı sağa/sola yönlendirdiğiniz yarış oyunu.", 
                        "ar_car_game.py",
                        "/pixel_car.png"
                    ),
                    game_card(
                        "AR Balon Patlatma", 
                        "Ekranda beliren balonları parmaklarınızla patlatın.", 
                        "balloon_shooter.py",
                        "/pixel_star.png"
                    ),
                    game_card(
                        "Puzzle AR", 
                        "Havada el hareketleriyle parçaları birleştirdiğiniz yapboz oyunu.", 
                        "puzzle_ar.py",
                        "/pixel_brain.png"
                    ),
                    game_card(
                        "Görünmezlik Pelerini", 
                        "Harry Potter görünmezlik pelerini (renk filtreleme tabanlı).", 
                        "gorunmezlik_karesi.py",
                        "/pixel_camera.png"
                    ),
                    game_card(
                        "Çiçek AR", 
                        "Sanal objelerin elinizde veya çevrenizde gösterimi.", 
                        "cicek_ar.py",
                        "/pixel_star.png"
                    ),
                    columns="2",
                    spacing="4",
                    width="100%",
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
