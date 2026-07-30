import reflex as rx
from demo_app.components.navbar import navbar
from demo_app.components.footer import footer
from demo_app.style import PIXEL_LINE, MUTED_COLOR

def pixel_window() -> rx.Component:
    return rx.box(
        rx.box(
            rx.text("Hakkımda", margin_right="auto", padding_left="8px"),
            rx.box(
                rx.button("X", id="pixel-close", class_name="pixel-control", title="Kapat"),
                class_name="pixel-window-controls"
            ),
            id="pixel-titlebar",
            class_name="pixel-titlebar"
        ),
        rx.box(
            rx.image(src="/hero.png", class_name="pixel-portrait", margin_bottom="10px"),
            rx.button(
                rx.text("Detayları Gör", id="about-toggle-text"),
                id="about-toggle",
                class_name="about-toggle"
            ),
            rx.box(
                rx.text("Ben Sena Öz, Karabük Üniversitesi Bilgisayar Mühendisliği 4. sınıf öğrencisiyim. Yapay zekâ, bilgisayarlı görü (görüntü işleme) ve makine öğrenmesi alanlarında kendimi geliştirmeye odaklanıyorum. Bu doğrultuda Python programlama dili başta olmak üzere OpenCV, NumPy, Pandas ve Ultralytics YOLO gibi teknolojiler üzerinde çalışmalar yapıyor, teorik bilgilerimi uygulamalı projelerle pekiştiriyorum.", margin_bottom="10px"),
                rx.text("Bu staj sürecinde görüntü işleme alanındaki uygulamaları öğrenme fırsatı buldum. Gerçek görüntü ve video verileri üzerinde nesne tespiti, nesne takibi ve çeşitli görüntü işleme teknikleri üzerine çalışmalar gerçekleştirdim. Ayrıca yapay zekâ tabanlı analizler yaparak öğrendiğim konuları küçük ölçekli projeler geliştirerek uygulamaya çalıştım. Bu sayede hem teknik bilgi birikimimi artırdım hem de gerçek problemlere çözüm üretme konusunda deneyim kazandım.", margin_bottom="10px"),
                rx.text("Kendimi sürekli geliştirmeye, yeni teknolojileri öğrenmeye ve bunları uygulamaya önem veriyorum. Uzun vadeli hedefim ise bilgisayar mühendisi olarak robotik sistemler ile görüntü işleme teknolojilerini bir araya getiren projelerde görev almak, bu alanda uzmanlaşarak yenilikçi çözümler geliştirmek ve kariyerimde başarılı bir konuma ulaşmaktır."),
                id="about-details",
                class_name="about-panel",
                style={"display": "none"}
            ),
            class_name="pixel-window-body"
        ),
        id="pixel-window",
        class_name="pixel-window"
    )

def index() -> rx.Component:
    return rx.box(
        rx.script(src="/physics.js"),
        # Reopen button (when window is closed)
        rx.button(
            rx.text("Hakkımda"),
            id="about-reopen", 
            class_name="about-reopen"
        ),
        pixel_window(),
        
        rx.vstack(
            navbar(active_url="/"),
            rx.box(
                rx.vstack(
                    rx.box(
                        rx.image(
                            src="/sprite.png", 
                            id="project-sprite", 
                            class_name="project-sprite", 
                            alt="Interactive Sprite"
                        ),
                        class_name="project-banner",
                        position="relative",
                        height="128px",
                        margin="0 auto 20px",
                        display="flex",
                        align_items="flex-end",
                        justify_content="center"
                    ),
                    rx.heading(
                        "★ SENA OZ ★", 
                        font_size=["1.8rem", "2.3rem", "3.15rem"], 
                        font_style="italic", 
                        color=PIXEL_LINE,
                        margin_bottom="10px"
                    ),
                    rx.text(
                        "Staj Süreci", 
                        font_style="italic", 
                        color=MUTED_COLOR,
                        margin_bottom="40px"
                    ),
                    rx.box(
                        rx.text(
                            "Negentra staj sürecimde geliştirdiğim tüm bilgisayarlı görü projelerini bu portfolyoda bir araya getirdim. Yaklaşık dört haftalık staj sürecim boyunca Python tabanlı görüntü işleme, video analizi ve gerçek zamanlı yapay zekâ uygulamaları geliştirerek OpenCV, MediaPipe ve Ultralytics YOLO teknolojileri üzerinde kapsamlı çalışmalar gerçekleştirdim.",
                            margin_bottom="20px"
                        ),
                        rx.text(
                            "İlk hafta OpenCV ile görüntü işleme temellerine odaklandım. Görüntü okuma ve kaydetme, piksel işlemleri, renk uzayı dönüşümleri (BGR, RGB, HSV, Gray), yeniden boyutlandırma, kırpma, döndürme, bulanıklaştırma, histogram inceleme, eşikleme (Threshold), Canny kenar algılama, kontur (Contour) tespiti ve morfolojik işlemler gibi temel görüntü işleme tekniklerini farklı görüntüler üzerinde uygulayarak her yöntemin çalışma mantığını deneyimledim.",
                            margin_bottom="20px"
                        ),
                        rx.text(
                            "İkinci hafta video işleme ve insan hareket analizi üzerine çalıştım. OpenCV kullanarak video dosyaları üzerinde arka plan çıkarma (Background Subtraction), hareketli nesne tespiti ve kontur tabanlı nesne sayımı uygulamaları geliştirdim. MediaPipe Pose modeli ile gerçek zamanlı insan iskeleti (landmark) tespiti gerçekleştirerek squat hareketi analiz sistemi oluşturdum. Eklem açılarını hesaplayarak tekrar sayımı yapan bu uygulamada insan hareketlerini takip etmeyi ve poz tahmini algoritmalarını kullanmayı öğrendim.",
                            margin_bottom="20px"
                        ),
                        rx.text(
                            "Üçüncü hafta ise Ultralytics YOLO11 modelleriyle nesne tespiti projeleri geliştirdim. Görüntü, video ve gerçek zamanlı kamera görüntüsü üzerinde insan, araç ve günlük nesneleri başarıyla tespit eden uygulamalar oluşturdum. Farklı YOLO11 modellerini kullanarak kişi tespiti, araç tespiti, kişi sayımı, çoklu video analizi, aynı anda dört farklı videonun tek ekranda analiz edilmesi, gerçek zamanlı kamera üzerinden nesne algılama ve belirli sınıflara ait nesnelerin filtrelenmesi gibi projeler geliştirdim. Ayrıca tespit edilen nesnelerin güven skorlarını gösteren, çıktı videoları oluşturan ve farklı senaryolarda çalışan uygulamalar geliştirerek gerçek zamanlı bilgisayarlı görü sistemleri konusunda önemli deneyim kazandım.",
                            margin_bottom="20px"
                        ),
                        rx.text(
                            "Dördüncü haftada ise geliştirdiğim tüm projeleri gözden geçirerek kod düzenlemeleri yaptım, dosya yapısını yeniden organize ettim ve gereksiz dosyaları temizledim. Kodlarda tespit ettiğim eksiklikleri gidererek performans ve okunabilirlik iyileştirmeleri gerçekleştirdim. Projeleri son hâline getirip testlerini tamamladıktan sonra demo videolarını, teknik dokümantasyonlarını ve GitHub üzerinde paylaşılacak portfolyo içeriklerini hazırlayarak staj çalışmalarımı profesyonel bir şekilde tamamladım.",
                            margin_bottom="20px"
                        ),
                        rx.text(
                            "Bu portfolyoda yer alan projelerin kaynak kodları yerine, her projenin doğrudan çalıştırılabilir Python Script Demo videolarını inceleyebilirsiniz. Kaynak kodlarına erişmek için ise aşağıda bulunan GitHub simgesine tıklayabilirsiniz.",
                            margin_bottom="80px"
                        ),
                        text_align="justify",
                        line_height="1.7",
                        width="100%"
                    ),
                    align_items="center",
                    text_align="center",
                    width="100%",
                    padding_top="140px"
                ),
                width="min(720px, calc(100% - 32px))",
                margin="0 auto",
                flex="1",
            ),
            footer(),
            width="100%",
            min_height="100vh",
            spacing="0",
            justify_content="space-between"
        ),
        width="100%",
        min_height="100vh",
        position="relative"
    )
