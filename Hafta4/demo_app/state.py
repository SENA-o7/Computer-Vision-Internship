
import reflex as rx
import subprocess
import os
import threading

class AppState(rx.State):
    """
    Uygulamanın Hafızası (State):
    Kullanıcının web sitesinde tıkladığı butonları veya tetiklediği olayları
    takip etmek için kullanılır.
    """
    
    # Arka planda bir uygulamanın/oyunun çalışıp çalışmadığını tutar.
    is_running: bool = False
    
    # Hangi oyunun/kodun aktif olarak çalıştığının ismini tutar.
    current_game: str = ""

    def launch_script(self, folder: str, game_script: str):
        """
        Belirtilen klasördeki Python script'ini çalıştırır.
        """
        # Projenin en dış klasörünün (.Negentra_staj) yolunu dinamik olarak bulur.
        # Böylece dosya nerede olursa olsun projeyi hatasız çalıştırır.
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        script_path = os.path.join(base_dir, folder, game_script)
        
        # Eğer belirtilen dosya yoksa, konsola hata yazdırıp işlemi durdurur.
        if not os.path.exists(script_path):
            print(f"Hata: {script_path} bulunamadı!")
            return
            
        self.is_running = True
        self.current_game = game_script
        
        # Web sitesinin kilitlenmemesi (donmaması) için, çalıştırılan Python
        # kodunu ayrı bir işlemci parçacığında (Thread) arka planda başlatıyoruz.
        def run_script():
            try:
                # Reflex uygulamasını çalıştıran aynı Python sürümünü kullanıyoruz (sys.executable)
                import sys
                subprocess.run([sys.executable, script_path], cwd=os.path.join(base_dir, folder))
            except Exception as e:
                print(f"{game_script} başlatılırken hata oluştu: {e}")
        
        # Arka plan görevini başlatır
        threading.Thread(target=run_script, daemon=True).start()
