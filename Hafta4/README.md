# Hafta 4 - Reflex ile Web Arayüzü (Frontend) Geliştirme

Son hafta, arka planda çalışan yapay zeka ve görüntü işleme projelerimizi son kullanıcının rahatça etkileşime girebileceği, şık ve modern bir portfolyo sitesine dönüştürdük.

## Neden Reflex'i Seçtik?
Normalde bir web sitesi yapmak için HTML/CSS ve JavaScript (veya React gibi framework'ler) bilmek gerekir. Ancak bizim projemizin kalbi tamamen Python ile yazılmış OpenCV ve YOLO kodlarıydı. **Reflex**, bize sadece Python yazarak "Full-Stack" (hem ön yüz hem arka yüz) web uygulamaları geliştirme imkanı sundu. Farklı dillere geçiş yapıp zaman kaybetmek yerine, güçlü bir Frontend'i tamamen Python hakimiyetimizle inşa edebildiğimiz için Reflex bizim projemiz için biçilmiş kaftandı.

## Arayüz Nasıl Çalışıyor? (Mimari)
1. **Frontend (Ön Yüz):** Reflex ile oluşturduğumuz piksel-art temalı butonlar, ikonlar ve menüler tarayıcıda (`localhost:3000`) çalışır.
2. **State Management (Durum Yönetimi):** Reflex'in `State` yapısı sayesinde, web sitesindeki bir butona tıklandığında uygulamanın hafızası tetiklenir.
3. **Subprocess Entegrasyonu (Arka Yüz):** Butona tıklandığında, ana web sunucusunun (Frontend) kilitlenmemesi (donmaması) için Python'ın `threading` ve `subprocess` kütüphanelerini kullandık. Tıklanan butona ait olan OpenCV kodu, yalıtılmış sanal ortam (`negentra_env`) içerisinde arka planda, ayrı bir işlemci parçacığında çalıştırılır. Bu sayede web sitesi akıcılığını korurken, masaüstünde OpenCV kamerası veya video penceresi sorunsuzca açılıp işlem yapmaya başlar.
