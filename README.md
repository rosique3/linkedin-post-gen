# Chatbot de Generación de Posts para LinkedIn (Structured Outputs + Pydantic)

Este proyecto es un chatbot interactivo por terminal desarrollado en Python. Permite generar publicaciones optimizadas y profesionales para **LinkedIn** a partir de una simple idea o tema sugerido por el usuario. 

La aplicación utiliza la API de OpenAI con la funcionalidad de **Structured Outputs** (Salidas Estructuradas) a través del método `client.responses.parse()` del SDK oficial, garantizando que el modelo devuelva siempre una respuesta que cumple estrictamente con el esquema definido mediante un modelo de validación de **Pydantic**.

---

## 📋 Características Clave

1. **Respuestas 100% Estructuradas:** Uso de `responses.parse` con un modelo Pydantic para garantizar que la respuesta contenga campos de título, contenido, hashtags y categoría perfectamente formateados.
2. **Validación Estricta:** El modelo Pydantic valida que la respuesta cumpla con restricciones (longitud del título, cuerpo no vacío, estructura de hashtags, etc.) antes de ser procesada por el chatbot.
3. **Manejo de Errores Robusto:** Control exhaustivo de excepciones para errores de red, autenticación de la API, límites de tasas (rate limits), filtros de contenido y rechazos explícitos del modelo de seguridad (`refusals`).
4. **Interfaz Visual en Consola:** Un bucle interactivo de terminal con un diseño moderno utilizando colores ANSI, cajas delimitadoras y una presentación legible y organizada.

---

## 📁 Estructura del Proyecto

El proyecto sigue una arquitectura modular y limpia dividida en capas de responsabilidad:

```text
├── main.py              # Punto de entrada de la aplicación y bucle del chatbot
├── models/
│   ├── __init__.py      # Exporta los modelos
│   └── linkedin_post.py # Modelo Pydantic para el post de LinkedIn
├── core/
│   ├── __init__.py      # Exporta los módulos centrales
│   ├── api_client.py    # Cliente de OpenAI con responses.parse()
│   └── chatbot.py       # Lógica de negocio y manejo de errores
├── requirements.txt     # Dependencias necesarias
├── .env                 # Variables de entorno (API Key) - Excluido de Git
└── README.md            # Documentación del proyecto
```

---

## 🚀 Requisitos de Instalación

### 1. Clonar o descargar el proyecto
Asegúrate de que los archivos estén ubicados en la estructura indicada en la carpeta del proyecto.

### 2. Crear y activar un entorno virtual (Recomendado)
```bash
# En Windows:
python -m venv venv
venv\Scripts\activate

# En macOS/Linux:
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar las dependencias
Instala los paquetes necesarios definidos en `requirements.txt`:
```bash
pip install -r requirements.txt
```

### 4. Configurar las Variables de Entorno
Crea o edita el archivo `.env` en la raíz del proyecto y agrega tu API Key de OpenAI:
```env
OPENAI_API_KEY=tu-clave-api-real-de-openai
```
> **Nota:** No subas el archivo `.env` a repositorios públicos por razones de seguridad.

---

## 💻 Modo de Uso

Ejecuta el chatbot desde la terminal ejecutando el archivo `main.py`:

```bash
python main.py
```

### Flujo de Interacción:
1. El programa comprobará e inicializará el cliente de OpenAI.
2. Si falta la clave de API, mostrará una alerta clara guiándote para configurarla sin provocar un cierre abrupto.
3. Ingresa tu idea cuando la terminal te lo solicite (por ejemplo: *"Las ventajas de usar Python en proyectos de Data Science"*).
4. El chatbot procesará tu solicitud en segundo plano con una animación de carga.
5. Verás el post generado de forma organizada dentro de un recuadro elegante, mostrando:
   - **Categoría:** Temática sugerida por la IA.
   - **Título:** Encabezado atractivo.
   - **Contenido del Post:** Texto con saltos de línea optimizados para una máxima tasa de lectura.
   - **Hashtags:** Etiquetas recomendadas que inician automáticamente con `#`.
6. Puedes continuar generando publicaciones con nuevas ideas.
7. Para salir de la aplicación, escribe `salir` o `exit` y presiona Enter.

---

## 🛠️ Gestión y Manejo de Errores

El chatbot cuenta con un sistema de control de fallos en `core/chatbot.py` que captura y clasifica los siguientes problemas:

*   **`MODEL_REFUSAL`**: Ocurre cuando el modelo de OpenAI se niega a generar la respuesta debido a políticas de seguridad corporativas o contenido inadecuado.
*   **`VALIDATION_ERROR`**: Ocurre si la estructura generada de alguna manera viola las restricciones definidas en el modelo `LinkedinPost` de Pydantic.
*   **`AUTHENTICATION_ERROR`**: Clave de API inválida, caducada o mal configurada.
*   **`RATE_LIMIT_ERROR`**: Límite de cuota excedido o exceso de solicitudes simultáneas en tu nivel de API.
*   **`CONNECTION_ERROR`**: Falta de conectividad a internet o fallos al conectar con el endpoint de OpenAI.
*   **`BAD_REQUEST`**: Solicitud incorrecta o modelo no disponible en tu cuenta de desarrollador.
