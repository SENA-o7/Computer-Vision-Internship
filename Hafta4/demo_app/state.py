
import reflex as rx
import subprocess
import os
import threading

class AppState(rx.State):
    """The app state."""
    
    is_running: bool = False
    current_game: str = ""

    def launch_script(self, folder: str, game_script: str):
        """Launches a script from a specific folder."""
        # Get the absolute path to the root directory (.Negentra_staj)
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        script_path = os.path.join(base_dir, folder, game_script)
        
        if not os.path.exists(script_path):
            print(f"Error: Could not find {script_path}")
            return
            
        self.is_running = True
        self.current_game = game_script
        
        # Run in a separate thread so it doesn't block the Reflex backend
        def run_script():
            try:
                # Use the same python executable that's running reflex
                import sys
                subprocess.run([sys.executable, script_path], cwd=os.path.join(base_dir, folder))
            except Exception as e:
                print(f"Error launching {game_script}: {e}")
        
        threading.Thread(target=run_script, daemon=True).start()
