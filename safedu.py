import customtkinter as ctk
from tkinter import filedialog, messagebox
import psutil
import threading
import os

class RufusClone(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Safedu - Sécurité & Performance")
        self.geometry("450x400")
        ctk.set_appearance_mode("dark")

        # --- SELECTION PERIPHERIQUE ---
        self.label_device = ctk.CTkLabel(self, text="Périphérique :")
        self.label_device.pack(pady=(20, 0))
        
        self.combo_devices = ctk.CTkComboBox(self, values=self.get_usb_drives(), width=300)
        self.combo_devices.pack(pady=10)

        # --- SELECTION ISO ---
        self.btn_select_iso = ctk.CTkButton(self, text="SÉLECTIONNER ISO", command=self.browse_iso, fg_color="#2c3e50")
        self.btn_select_iso.pack(pady=20)
        
        self.label_iso_path = ctk.CTkLabel(self, text="Aucun fichier choisi", font=("Arial", 10))
        self.label_iso_path.pack()

        # --- BARRE DE PROGRESSION ---
        self.progress = ctk.CTkProgressBar(self, width=350)
        self.progress.set(0)
        self.progress.pack(pady=30)

        # --- BOUTON FLASH ---
        self.btn_start = ctk.CTkButton(self, text="DÉMARRER", fg_color="green", hover_color="darkgreen", command=self.start_flash_thread)
        self.btn_start.pack(pady=20)

        self.iso_path = ""

    def get_usb_drives(self):
        drives = [f"{p.device} ({p.mountpoint})" for p in psutil.disk_partitions() if 'removable' in p.opts]
        return drives if drives else ["Aucune clé détectée"]

    def browse_iso(self):
        self.iso_path = filedialog.askopenfilename(filetypes=[("Image Disque", "*.iso *.img")])
        if self.iso_path:
            self.label_iso_path.configure(text=os.path.basename(self.iso_path))

    def start_flash_thread(self):
        if not self.iso_path or "Aucune" in self.combo_devices.get():
            messagebox.showerror("Erreur", "Veuillez choisir un ISO et une clé USB !")
            return
        
        if messagebox.askyesno("Attention", "Toutes les données seront effacées. Continuer ?"):
            threading.Thread(target=self.flash_logic, daemon=True).start()

    def flash_logic(self):
        try:
            device_letter = self.combo_devices.get().split(" ")[0].replace(":", "")
            target = f"\\\\.\\{device_letter}:"
            
            file_size = os.path.getsize(self.iso_path)
            written = 0
            
            with open(self.iso_path, 'rb') as src, open(target, 'wb') as dst:
                while True:
                    chunk = src.read(1024 * 1024) # 1 Mo
                    if not chunk: break
                    dst.write(chunk)
                    written += len(chunk)
                    self.progress.set(written / file_size)
            
            messagebox.showinfo("Succès", "Gravure terminée !")
        except Exception as e:
            messagebox.showerror("Erreur", f"Lance VS Code en ADMIN !\n{e}")

if __name__ == "__main__":
    app = RufusClone()
    app.mainloop()