import sys
import os
import time

# Configuración de colores ANSI para la consola
class Color:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    UNDERLINE = "\033[4m"
    BLUE = "\033[94m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    GRAY = "\033[90m"

def clear_screen():
    """Limpia la terminal dependiendo del sistema operativo."""
    os.system("cls" if os.name == "nt" else "clear")

def print_banner():
    """Imprime el banner de bienvenida del generador."""
    banner = f"""
{Color.BLUE}========================================================================{Color.RESET}
{Color.BOLD}{Color.CYAN}       🚀 GENERADOR DE PUBLICACIONES DE LINKEDIN CON IA 🚀              {Color.RESET}
{Color.GRAY}          (Structured Outputs + Pydantic + OpenAI API)                  {Color.RESET}
{Color.BLUE}========================================================================{Color.RESET}
{Color.WHITE} Crea posts atractivos, profesionales y listos para publicar en LinkedIn.
 Escribe {Color.RED}'salir'{Color.WHITE} o {Color.RED}'exit'{Color.WHITE} en cualquier momento para terminar la aplicación.{Color.RESET}
{Color.BLUE}------------------------------------------------------------------------{Color.RESET}
"""
    print(banner)

def display_post(post):
    """Muestra el post estructurado de LinkedIn de forma elegante en la terminal."""
    print(f"\n{Color.GREEN}✨ ¡TU PUBLICACIÓN SE HA GENERADO CON ÉXITO! ✨{Color.RESET}\n")
    
    # Caja contenedora del post
    border = "─" * 70
    print(f"{Color.CYAN}┌{border}┐{Color.RESET}")
    
    # Categoría
    print(f"{Color.CYAN}│{Color.RESET} {Color.BOLD}{Color.YELLOW}Categoría: {Color.RESET}{post.category}")
    print(f"{Color.CYAN}├{border}┤{Color.RESET}")
    
    # Título
    print(f"{Color.CYAN}│{Color.RESET} {Color.BOLD}{Color.WHITE}Título: {Color.RESET}{post.title}")
    print(f"{Color.CYAN}├{border}┤{Color.RESET}")
    
    # Contenido (Con saltos de línea)
    print(f"{Color.CYAN}│{Color.RESET} {Color.BOLD}{Color.WHITE}Contenido del Post:{Color.RESET}")
    print(f"{Color.CYAN}│{Color.RESET}")
    for line in post.content.split("\n"):
        print(f"{Color.CYAN}│{Color.RESET}   {line}")
    print(f"{Color.CYAN}│{Color.RESET}")
    
    # Hashtags
    print(f"{Color.CYAN}├{border}┤{Color.RESET}")
    tags_formatted = "  ".join([f"{Color.BOLD}{Color.CYAN}{tag}{Color.RESET}" for tag in post.hashtags])
    print(f"{Color.CYAN}│{Color.RESET} {Color.BOLD}Hashtags recomendados:{Color.RESET} {tags_formatted}")
    
    print(f"{Color.CYAN}└{border}┘{Color.RESET}\n")

def main():
    # Asegurar el soporte de colores ANSI en Windows
    if os.name == "nt":
        os.system("")

    clear_screen()
    print_banner()

    # Importar e inicializar el chatbot de forma segura para dar aviso si falta la API Key
    print(f"{Color.GRAY}Inicializando cliente del servicio de inteligencia artificial...{Color.RESET}", end="\r")
    try:
        from core.chatbot import LinkedInChatbot
        chatbot = LinkedInChatbot()
        # Borrar el mensaje de inicialización
        print(" " * 80, end="\r")
    except ValueError as val_err:
        print(f"\n{Color.BOLD}{Color.RED}[ERROR CRÍTICO DE CONFIGURACIÓN]{Color.RESET}")
        print(f"{Color.YELLOW}{str(val_err)}{Color.RESET}")
        print(f"\n{Color.WHITE}Sugerencia:{Color.RESET}")
        print(f"1. Abre el archivo {Color.BOLD}.env{Color.RESET} en la carpeta raíz del proyecto.")
        print(f"2. Reemplaza {Color.BOLD}your_openai_api_key_here{Color.RESET} por tu clave real de OpenAI.")
        print(f"3. Guarda el archivo e inicia la aplicación nuevamente.")
        print(f"\nPresiona Enter para salir...")
        input()
        sys.exit(1)
    except Exception as e:
        print(f"\n{Color.BOLD}{Color.RED}[ERROR INESPERADO AL INICIAR]{Color.RESET}")
        print(f"{Color.YELLOW}{str(e)}{Color.RESET}")
        print(f"\nPresiona Enter para salir...")
        input()
        sys.exit(1)

    # Bucle principal de la interacción
    while True:
        try:
            print(f"{Color.BOLD}{Color.WHITE}✍️  Describe la idea, tema o contenido para tu post de LinkedIn:{Color.RESET}")
            idea = input(f"{Color.CYAN}> {Color.RESET}").strip()

            # Comprobar si el usuario quiere salir
            if idea.lower() in ["salir", "exit"]:
                print(f"\n{Color.BOLD}{Color.GREEN}¡Gracias por usar el Generador de Posts de LinkedIn! ¡Hasta pronto! 👋{Color.RESET}\n")
                break

            if not idea:
                print(f"{Color.YELLOW}⚠️  La idea no puede estar vacía. Describe brevemente el tema.{Color.RESET}\n")
                continue

            # Indicador de procesamiento / carga animada simple
            print(f"\n{Color.YELLOW}🧠 Procesando tu idea y estructurando el post...{Color.RESET}", end="\r")
            
            # Realizar llamada
            start_time = time.time()
            result = chatbot.process_idea(idea)
            end_time = time.time()

            # Borrar la línea de carga
            print(" " * 80, end="\r")

            if result["success"]:
                post_data = result["data"]
                display_post(post_data)
                elapsed = end_time - start_time
                print(f"{Color.GRAY}Post generado en {elapsed:.2f} segundos.{Color.RESET}\n")
                print(f"{Color.BLUE}{'-'*72}{Color.RESET}\n")
            else:
                # Mostrar los diferentes errores de forma amigable
                print(f"\n{Color.BOLD}{Color.RED}❌ Error al generar la publicación ({result['error_type']}){Color.RESET}")
                print(f"{Color.YELLOW}{result['message']}{Color.RESET}\n")
                print(f"{Color.BLUE}{'-'*72}{Color.RESET}\n")

        except KeyboardInterrupt:
            # Capturar Ctrl+C para salir limpiamente
            print(f"\n\n{Color.BOLD}{Color.GREEN}Aplicación interrumpida por el usuario. ¡Hasta pronto! 👋{Color.RESET}\n")
            break
        except Exception as e:
            print(f"\n{Color.BOLD}{Color.RED}❌ Ocurrió un error inesperado en la interfaz:{Color.RESET}")
            print(f"{Color.YELLOW}{str(e)}{Color.RESET}\n")
            print(f"{Color.BLUE}{'-'*72}{Color.RESET}\n")

if __name__ == "__main__":
    main()
