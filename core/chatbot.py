import os
from dotenv import load_dotenv
from pydantic import ValidationError
import openai

from core.api_client import OpenAIClient
from models.linkedin_post import LinkedinPost

class LinkedInChatbot:
    """
    Clase principal que gestiona el flujo del chatbot y el manejo de errores robusto.
    """
    def __init__(self):
        # Cargar las variables de entorno desde el archivo .env
        load_dotenv()
        try:
            self.api_client = OpenAIClient()
        except ValueError as e:
            # Re-lanzar error de inicialización
            raise e

    def process_idea(self, idea: str) -> dict:
        """
        Procesa la idea proporcionada por el usuario llamando al cliente API,
        manejando rechazos (refusals), errores de validación y excepciones de red/API.
        
        Retorna un diccionario con el siguiente formato:
        {
            "success": True/False,
            "data": LinkedinPost (si success es True),
            "error_type": str (si success es False),
            "message": str (detalles del error o rechazo)
        }
        """
        if not idea.strip():
            return {
                "success": False,
                "error_type": "INPUT_VACIO",
                "message": "La idea proporcionada está vacía. Por favor, describe qué quieres publicar."
            }

        try:
            # Llamar al cliente de API para generar el post estructurado
            response = self.api_client.generate_linkedin_post(idea)
            
            # Verificar si existe un rechazo explícito en la respuesta
            # En la API de respuestas de OpenAI, se puede verificar si hay un rechazo (refusal)
            refusal = getattr(response, "refusal", None)
            if refusal:
                return {
                    "success": False,
                    "error_type": "MODEL_REFUSAL",
                    "message": f"El modelo rechazó la solicitud por motivos de seguridad o políticas de contenido: {refusal}"
                }
            
            # En base a la respuesta, puede retornar directamente el objeto Pydantic
            # de la propiedad output_parsed del cliente.
            # En nuestro api_client, devolvemos directamente el objeto LinkedinPost ya parseado
            post = response
            
            # Realizar una validación adicional opcional
            if not isinstance(post, LinkedinPost):
                raise ValidationError("La respuesta de la API no coincide con el tipo esperado de LinkedinPost.")

            return {
                "success": True,
                "data": post,
                "message": "Publicación generada con éxito."
            }

        except ValidationError as val_err:
            # Capturar errores de validación de Pydantic
            return {
                "success": False,
                "error_type": "VALIDATION_ERROR",
                "message": f"Error de validación en la estructura generada por el modelo:\n{str(val_err)}"
            }
            
        except openai.APIConnectionError as conn_err:
            # Capturar errores de conexión a la API
            return {
                "success": False,
                "error_type": "CONNECTION_ERROR",
                "message": f"Error de red: No se pudo conectar con los servidores de OpenAI. Verifique su conexión de internet.\nDetalles: {str(conn_err)}"
            }
            
        except openai.AuthenticationError as auth_err:
            # Capturar errores de autenticación
            return {
                "success": False,
                "error_type": "AUTHENTICATION_ERROR",
                "message": f"Error de autenticación: La clave de la API de OpenAI es incorrecta o no tiene permisos.\nDetalles: {str(auth_err)}"
            }

        except openai.RateLimitError as rate_err:
            # Capturar errores de límites de tokens o de cuota de API
            return {
                "success": False,
                "error_type": "RATE_LIMIT_ERROR",
                "message": f"Error de límites: Has excedido tu cuota o el límite de tasa de la API de OpenAI.\nDetalles: {str(rate_err)}"
            }

        except openai.BadRequestError as bad_req:
            # Capturar solicitudes mal formadas (por ejemplo, filtros de contenido o modelo inexistente)
            return {
                "success": False,
                "error_type": "BAD_REQUEST",
                "message": f"Solicitud incorrecta a la API (Filtros de contenido u otro error).\nDetalles: {str(bad_req)}"
            }

        except openai.APIError as api_err:
            # Capturar otros errores generales de la API de OpenAI
            return {
                "success": False,
                "error_type": "API_ERROR",
                "message": f"Error general de la API de OpenAI:\n{str(api_err)}"
            }

        except Exception as e:
            # Cualquier otro tipo de excepción no contemplada
            return {
                "success": False,
                "error_type": "UNKNOWN_ERROR",
                "message": f"Ocurrió un error inesperado al procesar la idea:\n{str(e)}"
            }
