/* 
================================================================================
BU KODLAR NE İÇİN YAZILDI? (FİZİK VE ETKİLEŞİM MOTORU)
================================================================================
Bu dosya (physics.js), Reflex/Python tabanlı sitemizin ön yüzünde (tarayıcı tarafında) 
akıcı ve yüksek performanslı (60 FPS) animasyonlar sağlamak için özel olarak yazılmıştır.
Python (Reflex) arka planda sunucu tarafında çalıştığı için, sürükle-bırak (drag-drop) 
gibi anlık fare hareketleri Python ile yapılırsa site çok yavaşlar ve takılır. 
Bu yüzden animasyon, yerçekimi ve pencere sürükleme işlemlerini doğrudan 
kullanıcının tarayıcısında (Client-Side) Javascript ile çözdük!
================================================================================
*/

// Reflex sayfaları arasında gezerken (SPA routing) kodun bozulmaması için 
// Event Delegation (olay devretme) tekniği kullanıldı. Yani olayları doğrudan 
// elementlere değil, tüm dokümana (document) tanımladık.

// --- PENCERE (PIXEL WINDOW) DEĞİŞKENLERİ ---
let isDraggingWindow = false; // Pencere şu an sürükleniyor mu?
let dragOffsetX = 0;          // Fare ile pencere kenarı arasındaki boşluk (titremeyi önler)
let dragOffsetY = 0;
let windowEl = null;          // Pencerenin kendisi
let titlebarEl = null;        // Sadece başlık çubuğundan tutulabilmesi için

// --- HAREKETLİ KARAKTER (SPRITE) DEĞİŞKENLERİ ---
let isSpriteDragging = false; // Karakter fare ile tutuluyor mu?
let spriteOffsetX = 0;
let spriteOffsetY = 0;
let spriteEl = null;
let hasDragged = false;       // Karakter yerinden oynatıldı mı?
let currentX = 0;
let currentY = 0;
let velocityX = 0;            // Sağa/Sola fırlatma hızı
let velocityY = 0;            // Yukarı/Aşağı düşme hızı (Yerçekimi)
let lastMouseX = 0;           // Fare ivmesini hesaplamak için son konum
let lastMouseY = 0;
let rafId = null;             // Animasyon döngüsü (requestAnimationFrame) ID'si
let initialX = 0;             // Karakterin geri döneceği ilk X konumu
let initialY = 0;             // Karakterin geri döneceği ilk Y konumu

// --------------------------------------------------------------------------------
// 1. FAREYE TIKLANDIĞINDA VEYA DOKUNULDUĞUNDA ÇALIŞAN KISIM (POINTER DOWN)
// --------------------------------------------------------------------------------
document.addEventListener("pointerdown", (e) => {
    // --- Pencereyi Sürükleme Başlangıcı ---
    const titlebar = e.target.closest("#pixel-titlebar");
    if (titlebar && !e.target.closest('.pixel-control')) {
        windowEl = document.getElementById("pixel-window");
        titlebarEl = titlebar;
        if (windowEl) {
            isDraggingWindow = true;
            const rect = windowEl.getBoundingClientRect();
            // Farenin pencerenin neresinden tuttuğunu hesaplıyoruz ki pencere aniden farenin ucuna atlamasın.
            dragOffsetX = e.clientX - rect.left;
            dragOffsetY = e.clientY - rect.top;
            titlebar.setPointerCapture(e.pointerId);
        }
    }

    // --- Karakteri Havaya Kaldırma (Lift) ---
    const sprite = e.target.closest("#project-sprite");
    if (sprite) {
        spriteEl = sprite;
        isSpriteDragging = true;
        
        // Karakterin CSS sınıflarını ve resmini "havaya kaldırılmış" haline çeviriyoruz.
        spriteEl.classList.remove("falling");
        spriteEl.classList.add("lifted");
        spriteEl.src = "/sprite_lift.png";
        
        const rect = spriteEl.getBoundingClientRect();
        // Karakterin orijinal yerini sadece ilk tuttuğumuzda kaydediyoruz ki hep oraya düşsün.
        if (!hasDragged) {
            initialX = rect.left;
            initialY = rect.top;
        }
        hasDragged = true;

        spriteOffsetX = e.clientX - rect.left;
        spriteOffsetY = e.clientY - rect.top;

        // Varsa önceki düşme/fizik animasyonunu durduruyoruz (havadayken yerçekimi etki etmez).
        if (rafId) cancelAnimationFrame(rafId);

        currentX = rect.left;
        currentY = rect.top;
        
        spriteEl.style.left = currentX + "px";
        spriteEl.style.top = currentY + "px";

        lastMouseX = e.clientX;
        lastMouseY = e.clientY;
        velocityX = 0; // Tuttuğumuz anda hız sıfırlanır

        spriteEl.setPointerCapture(e.pointerId);
    }
});

// --------------------------------------------------------------------------------
// 2. FARE HAREKET ETTİRİLDİĞİNDE ÇALIŞAN KISIM (POINTER MOVE)
// --------------------------------------------------------------------------------
document.addEventListener("pointermove", (e) => {
    // --- Pencere Sürüklenirken ---
    if (isDraggingWindow && windowEl) {
        let nextLeft = e.clientX - dragOffsetX;
        let nextTop = e.clientY - dragOffsetY;
        
        // Pencerenin ekran dışına çıkmasını engellemek için sınır (boundary) koyuyoruz.
        nextLeft = Math.max(12, Math.min(nextLeft, window.innerWidth - 188 - 12));
        nextTop = Math.max(12, Math.min(nextTop, window.innerHeight - 80));
        
        windowEl.style.left = nextLeft + "px";
        windowEl.style.top = nextTop + "px";
    }

    // --- Karakter Sürüklenirken ---
    if (isSpriteDragging && spriteEl) {
        currentX = e.clientX - spriteOffsetX;
        currentY = e.clientY - spriteOffsetY;
        spriteEl.style.left = currentX + "px";
        spriteEl.style.top = currentY + "px";
        
        // Farenin anlık hareket hızını hesaplıyoruz (Karakteri fırlatabilmek için farenin ivmesini ölçüyoruz)
        velocityX = (e.clientX - lastMouseX) * 0.6;
        velocityY = (e.clientY - lastMouseY) * 0.6;
        
        lastMouseX = e.clientX;
        lastMouseY = e.clientY;
    }
});

// --------------------------------------------------------------------------------
// 3. FARE BIRAKILDIĞINDA ÇALIŞAN KISIM (POINTER UP)
// --------------------------------------------------------------------------------
document.addEventListener("pointerup", (e) => {
    // Pencere bırakıldığında
    if (isDraggingWindow && titlebarEl) {
        isDraggingWindow = false;
        titlebarEl.releasePointerCapture(e.pointerId);
        titlebarEl = null;
    }

    // --- Karakter Bırakıldığında (FİZİK MOTORU BURADA BAŞLAR) ---
    if (isSpriteDragging && spriteEl) {
        isSpriteDragging = false;
        spriteEl.releasePointerCapture(e.pointerId);
        
        // Karakteri "düşüyor" durumuna ve resmine getiriyoruz.
        spriteEl.classList.remove("lifted");
        spriteEl.classList.add("falling");
        spriteEl.src = "/sprite_fall.png";

        let phase = 1; 
        const targetSprite = spriteEl;

        // FİZİK DÖNGÜSÜ (Yerçekimi, Zıplama, Ekran Dışına Çıkma)
        function updatePhysics() {
            // Her karede aşağı doğru hızı artır (Yerçekimi ivmesi)
            velocityY += 0.8; 
            currentX += velocityX;
            currentY += velocityY;
            
            const spriteWidth = 120;
            const maxX = window.innerWidth - spriteWidth;
            
            // Eğer karakter sağ veya sol duvara çarparsa sekme efekti ver (hızı tersine çevir)
            if (currentX > maxX) {
                currentX = maxX;
                velocityX *= -0.8;
            } else if (currentX < 0) {
                currentX = 0;
                velocityX *= -0.8;
            }
            
            // Faz 1: Ekranın en altına düşüp gözden kaybolması
            if (phase === 1) {
                if (currentY > window.innerHeight + 100) {
                    phase = 2; // Artık ekranın üstünden geri düşecek
                    currentY = -100; // Yukarı ışınla
                    currentX = initialX; // Orijinal X konumuna hizala
                    velocityY = 2; // Hafif bir başlangıç hızı ver
                    velocityX = 0; // Sağa sola gitmesin, dümdüz aşağı düşsün
                }
            } 
            // Faz 2: Yukarıdan aşağı, kendi asıl yerine düşmesi
            else if (phase === 2) {
                if (currentY > initialY) {
                    currentY = initialY;
                    velocityY *= -0.5; // Yere çarptığında hızını sönümleyerek (zıplatarak) tersine çevir
                    velocityX *= 0.85;
                    
                    // Eğer zıplama hızı çok düştüyse (artık durduysa) motoru durdur
                    if (Math.abs(velocityY) < 2) {
                        velocityY = 0;
                        velocityX = 0;
                        targetSprite.classList.remove("falling");
                        targetSprite.src = "/sprite.png"; // İniş resmine (sabit duruş) geri dön
                        
                        // Konumunu CSS'in doğal akışına bırakmak için fixed pozisyonu temizliyoruz
                        targetSprite.style.left = "";
                        targetSprite.style.top = "";
                        hasDragged = false;
                        return; // Döngü biter
                    }
                }
            }
            
            targetSprite.style.left = currentX + "px";
            targetSprite.style.top = currentY + "px";
            
            // Ekranın yenilenme hızına (60 FPS) senkronize olarak bu fonksiyonu tekrar çağır (Sonsuz döngü)
            rafId = requestAnimationFrame(updatePhysics);
        }
        
        // Bıraktığımız anda fizik döngüsünü başlat
        rafId = requestAnimationFrame(updatePhysics);
        spriteEl = null;
    }
});

// --------------------------------------------------------------------------------
// 4. BUTONLARA TIKLANMA OLAYLARI (CLICK DELEGATION)
// --------------------------------------------------------------------------------
document.addEventListener("click", (e) => {
    // "Hakkımda" penceresindeki [X] kapatma butonu
    const closeBtn = e.target.closest("#pixel-close");
    if (closeBtn) {
        const w = document.getElementById("pixel-window");
        const r = document.getElementById("about-reopen");
        if (w) w.classList.add("is-hidden"); // Pencereyi gizle
        if (r) r.classList.add("is-visible"); // Geri açma butonunu göster
    }

    // Sol üstte çıkan "HAKKIMDA" yeniden açma butonu
    const reopenBtn = e.target.closest("#about-reopen");
    if (reopenBtn) {
        const w = document.getElementById("pixel-window");
        if (w) w.classList.remove("is-hidden"); // Pencereyi geri getir
        reopenBtn.classList.remove("is-visible"); // Kendini gizle
    }

    // Biyografiyi genişleten "Detayları Gör" butonu
    const toggleBtn = e.target.closest("#about-toggle");
    if (toggleBtn) {
        const details = document.getElementById("about-details");
        const textSpan = document.getElementById("about-toggle-text");
        if (details) {
            // Metin gizliyse aç, açıksa gizle (Toggle mantığı)
            if (details.style.display === "none") {
                details.style.display = "block";
                if(textSpan) textSpan.innerText = "Detayları Gizle";
            } else {
                details.style.display = "none";
                if(textSpan) textSpan.innerText = "Detayları Gör";
            }
        }
    }
});
