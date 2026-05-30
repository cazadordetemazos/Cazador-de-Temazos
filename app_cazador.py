import customtkinter as ctk
import threading
import asyncio
import os
import sys
import webbrowser
import subprocess
import yt_dlp
import urllib.parse
import re
from PIL import Image
from shazamio import Shazam

def ruta_recurso(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

ctk.set_appearance_mode("dark")

class CazadorApp(ctk.CTk):
    def __init__(self):
        super().__init__(fg_color="#090514")
        self.title("Cazador de Temazos")
        self.geometry("700x750") 

        fuente_texto = ("Segoe UI", 13)

        # 1. EL BANNER 
        try:
            ruta_img = ruta_recurso("Banner.png")
            img_banner = ctk.CTkImage(light_image=Image.open(ruta_img), size=(660, 150))
            self.lbl_banner = ctk.CTkLabel(self, text="", image=img_banner)
            self.lbl_banner.pack(pady=(20, 10))
        except Exception as e:
            self.lbl_banner = ctk.CTkLabel(self, text="🎧 CAZADOR DE TEMAZOS", font=("Segoe UI", 20, "bold"), text_color="#00FFFF")
            self.lbl_banner.pack(pady=(20, 10))

        # 2. CONTENEDOR URL
        self.frame_url = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_url.pack(fill="x", padx=20, pady=5)
        
        self.url_entry = ctk.CTkEntry(self.frame_url, placeholder_text="Pega aquí la URL de Twitch o YouTube...", font=fuente_texto, border_color="#FF007F")
        self.url_entry.pack(side="left", padx=(0, 10), expand=True, fill="x")
        
        self.boton = ctk.CTkButton(self.frame_url, text="🚀 Cazar", width=100, font=("Segoe UI", 13, "bold"), fg_color="#FF007F", hover_color="#CC0066", text_color="white", command=self.iniciar_proceso)
        self.boton.pack(side="right")

        # 3. CONTENEDOR PROGRESO
        self.frame_progreso = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_progreso.pack(fill="x", padx=20, pady=10)

        self.lbl_estado = ctk.CTkLabel(self.frame_progreso, text="Esperando URL...", font=fuente_texto, text_color="#00FFFF")
        self.lbl_estado.pack(pady=(5, 5))

        self.barra_progreso = ctk.CTkProgressBar(self.frame_progreso, progress_color="#00FFFF", fg_color="#2b2b2b")
        self.barra_progreso.pack(pady=(0, 10), fill="x")
        self.barra_progreso.set(0)

        self.lbl_contador = ctk.CTkLabel(self, text="Canciones encontradas: 0", font=("Segoe UI", 14, "bold"), text_color="#FF007F")
        self.lbl_contador.pack(pady=5)

        # 4. LISTA DE CANCIONES 
        self.frame_resultados = ctk.CTkScrollableFrame(self, label_text="🎵 Playlist Cazada", label_text_color="#00FFFF", fg_color="#120B24")
        self.frame_resultados.pack(fill="both", expand=True, padx=20, pady=(5, 10))

        # 5. BOTÓN DE DONACIONES (Actualizado con tu enlace de Ko-fi)
        self.boton_donar = ctk.CTkButton(
            self, 
            text="☕ Invítame a un café", 
            font=("Segoe UI", 12, "bold"),
            fg_color="#00FFFF", 
            hover_color="#00BFFF", 
            text_color="black",
            command=lambda: webbrowser.open("https://ko-fi.com/cazadortemazos")
        )
        self.boton_donar.pack(pady=(5, 10))

        # 6. PIE DE PÁGINA (Firma y Contacto actualizado a tu cuenta escudo)
        self.frame_footer = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_footer.pack(fill="x", side="bottom", padx=20, pady=(0, 10))

        self.lbl_autor = ctk.CTkLabel(self.frame_footer, text="© 2026 @ADDJ69", font=("Segoe UI", 11, "bold"), text_color="#FF007F")
        self.lbl_autor.pack(side="left")

        self.btn_contacto = ctk.CTkButton(
            self.frame_footer, 
            text="✉️ Contacto", 
            font=("Segoe UI", 11, "bold"), 
            width=60, 
            height=24, 
            fg_color="transparent", 
            hover_color="#120B24", 
            text_color="#00FFFF", 
            command=lambda: webbrowser.open("mailto:cazadordetemazos@gmail.com")
        )
        self.btn_contacto.pack(side="right")

        self.canciones_encontradas = set()
        self.contador = 0
        self.titulo_video_limpio = "Playlist_Cazada"

    # ---- LÓGICA DE INTERFAZ ----

    def actualizar_estado(self, texto):
        self.after(0, lambda: self.lbl_estado.configure(text=texto))

    def actualizar_progreso(self, valor):
        self.after(0, lambda: self.barra_progreso.set(valor))

    def activar_barra_rebotando(self):
        self.after(0, self._empezar_rebote)

    def _empezar_rebote(self):
        self.barra_progreso.configure(mode="indeterminate")
        self.barra_progreso.start()

    def desactivar_barra_rebotando(self):
        self.after(0, self._parar_rebote)

    def _parar_rebote(self):
        self.barra_progreso.stop()
        self.barra_progreso.configure(mode="determinate")
        self.barra_progreso.set(0)

    def actualizar_contador(self):
        texto = f"Canciones encontradas: {self.contador}"
        self.after(0, lambda: self.lbl_contador.configure(text=texto))

    def agregar_cancion_ui(self, temazo):
        self.after(0, lambda: self._dibujar_fila_cancion(temazo))

    def _dibujar_fila_cancion(self, temazo):
        fila = ctk.CTkFrame(self.frame_resultados, fg_color="#090514", corner_radius=5)
        fila.pack(fill="x", pady=2, padx=5)

        lbl_nombre = ctk.CTkLabel(fila, text=temazo, font=("Segoe UI", 13, "bold"), text_color="white", anchor="w")
        lbl_nombre.pack(side="left", padx=10, pady=5, expand=True, fill="x")

        query = urllib.parse.quote(temazo)
        url_spoty = f"https://open.spotify.com/search/{query}"
        url_yt = f"https://www.youtube.com/results?search_query={query}"
        url_apple = f"https://music.apple.com/es/search?term={query}"

        btn_apple = ctk.CTkButton(fila, text="🍎 Apple", width=60, fg_color="#FA243C", hover_color="#d61e31", command=lambda: webbrowser.open(url_apple))
        btn_apple.pack(side="right", padx=2)

        btn_yt = ctk.CTkButton(fila, text="🔴 YouTube", width=60, fg_color="#FF0000", hover_color="#cc0000", command=lambda: webbrowser.open(url_yt))
        btn_yt.pack(side="right", padx=2)
        
        btn_spoty = ctk.CTkButton(fila, text="🟢 Spotify", width=60, fg_color="#1DB954", hover_color="#1aa34a", text_color="black", command=lambda: webbrowser.open(url_spoty))
        btn_spoty.pack(side="right", padx=2)

    def habilitar_interfaz(self):
        self.after(0, lambda: self.boton.configure(state="normal"))

    # ---- LÓGICA DE DESCARGA Y PROCESO ----

    def iniciar_proceso(self):
        url = self.url_entry.get()
        if not url:
            self.actualizar_estado("❌ Escribe una URL válida")
            return

        self.boton.configure(state="disabled")
        self.desactivar_barra_rebotando()
        self.barra_progreso.set(0)
        self.canciones_encontradas.clear()
        self.contador = 0
        self.actualizar_contador()

        for widget in self.frame_resultados.winfo_children():
            widget.destroy()

        archivos_basura = ["directo.mp3", "directo.webm", "directo.m4a", "temp_sample.mp3"]
        for archivo in archivos_basura:
            if os.path.exists(archivo):
                try:
                    os.remove(archivo)
                except:
                    pass

        hilo = threading.Thread(target=self.proceso_pesado, args=(url,))
        hilo.start()

    def hook_descarga(self, d):
        if d['status'] == 'downloading':
            try:
                total = d.get('total_bytes') or d.get('total_bytes_estimate', 1)
                descargado = d.get('downloaded_bytes', 0)
                porcentaje = descargado / total
                
                self.actualizar_progreso(porcentaje)
                p_str = d.get('_percent_str', '0.0%').strip()
                self.actualizar_estado(f"⏬ Descargando VOD... {p_str}")
            except:
                pass
        elif d['status'] == 'finished':
            self.actualizar_estado("✅ Descarga completa. Preparando archivos...")

    def hook_postproceso(self, d):
        if d['status'] == 'started':
            self.actualizar_estado("⚙️ Convirtiendo a MP3... (Esto puede tardar un poco)")
            self.activar_barra_rebotando()
        elif d['status'] == 'finished':
            self.desactivar_barra_rebotando()

    def proceso_pesado(self, url):
        try:
            self.actualizar_estado("⏬ Obteniendo información del vídeo...")
            opciones = {
                'format': 'bestaudio/best',
                'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3'}],
                'outtmpl': 'directo.%(ext)s',
                'quiet': True,
                'overwrites': True,
                'progress_hooks': [self.hook_descarga],
                'postprocessor_hooks': [self.hook_postproceso] 
            }
            
            with yt_dlp.YoutubeDL(opciones) as ydl:
                info = ydl.extract_info(url, download=True)
                titulo_original = info.get('title', 'VOD_Desconocido')
                self.titulo_video_limpio = re.sub(r'[\\/*?:"<>|]', "", titulo_original).strip()

            self.desactivar_barra_rebotando()
            self.actualizar_estado("🧠 Audio listo. Arrancando el escáner...")
            self.actualizar_progreso(0) 
            asyncio.run(self.analizar_audio("directo.mp3"))

        except Exception as e:
            self.desactivar_barra_rebotando()
            self.actualizar_estado(f"❌ Error crítico: {str(e)}")
        finally:
            self.habilitar_interfaz()
            if os.path.exists("directo.mp3"):
                try:
                    os.remove("directo.mp3")
                except:
                    pass

    async def analizar_audio(self, archivo):
        shazam = Shazam()

        comando_duracion = f'ffprobe -i "{archivo}" -show_entries format=duration -v quiet -of csv="p=0"'
        try:
            resultado = subprocess.check_output(comando_duracion, shell=True, text=True)
            duracion_segundos = int(float(resultado.strip()))
        except Exception:
            self.actualizar_estado("❌ Error leyendo el audio. Falta FFmpeg.")
            return

        salto_segundos = 150
        total_pasos = duracion_segundos / salto_segundos
        paso_actual = 0

        self.actualizar_estado(f"⚡ Analizando huellas ({duracion_segundos // 60} min)...")

        for i in range(0, duracion_segundos, salto_segundos):
            paso_actual += 1
            self.actualizar_progreso(paso_actual / total_pasos)

            comando_corte = f'ffmpeg -y -ss {i} -t 10 -i "{archivo}" -c copy temp_sample.mp3 -v quiet'
            subprocess.call(comando_corte, shell=True)

            if not os.path.exists("temp_sample.mp3"):
                continue

            try:
                respuesta = await shazam.recognize('temp_sample.mp3')
                if 'track' in respuesta:
                    temazo = f"{respuesta['track']['subtitle']} - {respuesta['track']['title']}"
                    if temazo not in self.canciones_encontradas:
                        self.canciones_encontradas.add(temazo)
                        self.contador += 1
                        self.actualizar_contador()
                        self.agregar_cancion_ui(temazo) 
            except:
                pass

        if os.path.exists("temp_sample.mp3"):
            try:
                os.remove("temp_sample.mp3")
            except:
                pass

        self.actualizar_estado("✅ ¡Proceso completado!")
        self.actualizar_progreso(1)

        if self.canciones_encontradas:
            nombre_archivo = f"{self.titulo_video_limpio}.txt"
            with open(nombre_archivo, "w", encoding="utf-8") as f:
                f.write(f"=== PLAYLIST: {self.titulo_video_limpio} ===\n\n")
                for c in sorted(self.canciones_encontradas):
                    f.write(f"- {c}\n")

if __name__ == "__main__":
    app = CazadorApp()
    app.mainloop()