#!/usr/bin/env python3
"""
Servidor local para probar la PWA de Mus en tu PC y en tu móvil por WiFi.
"""

import os
import sys
import socket
import http.server
import socketserver
import webbrowser
from colorama import init, Fore, Style

init(autoreset=True)

PORT = 8000
DIRECTORY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pwa")


def get_local_ip():
    """Obtiene la dirección IP local del ordenador en la red WiFi/Ethernet."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # No envía paquetes reales, solo resuelve la ruta de salida
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


class CustomHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def log_message(self, format, *args):
        # Silenciar logs ruidosos para mantener la consola limpia
        pass


def start_server():
    local_ip = get_local_ip()
    local_url = f"http://localhost:{PORT}"
    mobile_url = f"http://{local_ip}:{PORT}"

    print(f"""{Fore.YELLOW}{Style.BRIGHT}
  +===============================================================+
  |              SERVIDOR PWA - MUS 8 REYES Y 8 ASES              |
  +===============================================================+{Style.RESET_ALL}

  {Fore.GREEN}{Style.BRIGHT}✔ Servidor PWA iniciado correctamente.{Style.RESET_ALL}

  {Fore.CYAN}{Style.BRIGHT}📱 PARA ABRIR EN TU MÓVIL (Misma red WiFi):{Style.RESET_ALL}
     {Fore.YELLOW}{Style.BRIGHT}👉 {mobile_url}{Style.RESET_ALL}
     {Fore.LIGHTBLACK_EX}(Abre Safari o Chrome en tu móvil e introduce esa dirección){Style.RESET_ALL}

  {Fore.CYAN}{Style.BRIGHT}💻 PARA ABRIR EN TU ORDENADOR:{Style.RESET_ALL}
     {Fore.WHITE}{local_url}{Style.RESET_ALL}

  {Fore.LIGHTMAGENTA_EX}📲 CÓMO INSTALARLA EN EL MÓVIL:{Style.RESET_ALL}
     • {Fore.WHITE}En iPhone (Safari):{Style.RESET_ALL} Toca el botón Compartir (cuadrado con flecha) y selecciona {Fore.GREEN}'Añadir a pantalla de inicio'{Style.RESET_ALL}.
     • {Fore.WHITE}En Android (Chrome):{Style.RESET_ALL} Toca el menú de 3 puntos y selecciona {Fore.GREEN}'Instalar aplicación'{Style.RESET_ALL} o 'Añadir a pantalla de inicio'.

  {Fore.LIGHTBLACK_EX}Presiona Ctrl+C para detener el servidor.{Style.RESET_ALL}
  -----------------------------------------------------------------
    """)

    # Abrir automáticamente en el navegador del PC
    try:
        webbrowser.open(local_url)
    except Exception:
        pass

    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("", PORT), CustomHTTPRequestHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}Servidor detenido. ¡Hasta pronto! 👋{Style.RESET_ALL}\n")
            sys.exit(0)


if __name__ == "__main__":
    start_server()
