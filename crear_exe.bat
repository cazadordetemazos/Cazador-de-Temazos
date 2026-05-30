@echo off
chcp 65001 > nul
cls

echo ====================================================
echo      FABRICANTE DEL EJECUTABLE VISUAL (SYNTHWAVE)
echo ====================================================
echo.

echo ⚙️ [1/2] Instalando librerias graficas y compilador...
python -m pip install -q customtkinter pyinstaller yt-dlp shazamio pydub asyncio pillow
echo - Dependencias listas.

echo.
echo ⚙️ [2/2] Empaquetando la aplicacion en un .exe...
echo Esto va a tardar un par de minutos, dejalo pensar...
python -m PyInstaller --onefile --windowed --clean --noconfirm --add-data "Banner.png;." --name "Cazador_Temazos" app_cazador.py

echo.
echo ====================================================
echo ✅ ¡PROCESO TERMINADO!
echo ====================================================
echo Se ha creado una carpeta llamada "dist".
echo Entra en ella y haz doble clic en "Cazador_Temazos.exe".
pause