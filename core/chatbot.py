import os
from dotenv import load_dotenv
from pydantic import ValidationError
import openai
from openai import (
    OpenAIError,
    APIError,
    APIStatusError,
    APIResponseValidationError,
    LengthFinishReasonError,
    APIConnectionError,
    AuthenticationError,
    RateLimitError,
    BadRequestError,
)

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
            
            # Verificar si existe un rechazo explícito en la respuesta (refusal)
            # Ahora accedemos al atributo del objeto de respuesta completo devuelto por el API client
            refusal = getattr(response, "refusal", None)
            if refusal:
                return {
                    "success": False,
                    "error_type": "MODEL_REFUSAL",
                    "message": f"El modelo rechazó la solicitud por motivos de seguridad o políticas de contenido: {refusal}"
                }
            
            # Obtener el objeto validado por Pydantic desde el objeto de respuesta de la API
            post = getattr(response, "output_parsed", None)
            
            # Realizar validación estándar utilizando excepciones nativas
            if not post or not isinstance(post, LinkedinPost):
                raise ValueError("La respuesta de la API no contiene una estructura válida de post de LinkedIn.")

            return {
                "success": True,
                "data": post,
                "message": "Publicación generada con éxito."
            }

        except LengthFinishReasonError as len_err:
            # Capturar error específico del nuevo SDK cuando la respuesta se corta debido al límite de tokens
            return {
                "success": False,
                "error_type": "LIMIT_EXCEEDED_ERROR",
                "message": f"La respuesta del modelo fue interrumpida porque excedió el límite de tokens.\nDetalles: {str(len_err)}"
            }

        except APIResponseValidationError as sdk_val_err:
            # Capturar error específico del nuevo SDK cuando la validación Structured Outputs falla en el cliente
            return {
                "success": False,
                "error_type": "RESPONSE_VALIDATION_ERROR",
                "message": f"La validación del esquema Structured Outputs falló en el SDK de OpenAI.\nDetalles: {str(sdk_val_err)}"
            }

        except ValidationError as pydantic_err:
            # Capturar errores de validación locales generales de Pydantic
            return {
                "success": False,
                "error_type": "VALIDATION_ERROR",
                "message": f"Error de validación local de Pydantic en los campos del post:\n{str(pydantic_err)}"
            }
            
        except AuthenticationError as auth_err:
            # Capturar errores de autenticación (API Key inválida o expirada)
            return {
                "success": False,
                "error_type": "AUTHENTICATION_ERROR",
                "message": f"Error de autenticación: La clave de la API de OpenAI es incorrecta o no tiene permisos.\nDetalles: {str(auth_err)}"
            }

        except RateLimitError as rate_err:
            # Capturar errores de límites de tokens o de cuota de API
            return {
                "success": False,
                "error_type": "RATE_LIMIT_ERROR",
                "message": f"Error de límites: Has excedido tu cuota o el límite de tasa de la API de OpenAI.\nDetalles: {str(rate_err)}"
            }

        except BadRequestError as bad_req:
            # Capturar solicitudes mal formadas (filtros de contenido o modelo incorrecto)
            return {
                "success": False,
                "error_type": "BAD_REQUEST",
                "message": f"Solicitud incorrecta a la API (Filtros de contenido u otro error).\nDetalles: {str(bad_req)}"
            }

        except APIConnectionError as conn_err:
            # Capturar errores de conexión de red
            return {
                "success": False,
                "error_type": "CONNECTION_ERROR",
                "message": f"Error de red: No se pudo conectar con los servidores de OpenAI. Verifique su conexión de internet.\nDetalles: {str(conn_err)}"
            }

        except APIStatusError as status_err:
            # Capturar errores de estado HTTP de respuesta en el nuevo SDK (HTTP 4xx o 5xx)
            return {
                "success": False,
                "error_type": "API_STATUS_ERROR",
                "message": f"Error de estado de respuesta HTTP devuelto por la API de OpenAI.\nDetalles: {str(status_err)}"
            }

        except APIError as api_err:
            # Capturar otros errores de la API de OpenAI
            return {
                "success": False,
                "error_type": "API_ERROR",
                "message": f"Error general de la API de OpenAI:\n{str(api_err)}"
            }

        except OpenAIError as sdk_err:
            # Capturar cualquier otro error que herede de la clase base de excepciones del nuevo SDK de OpenAI
            return {
                "success": False,
                "error_type": "OPENAI_SDK_ERROR",
                "message": f"Error en el SDK de OpenAI:\n{str(sdk_err)}"
            }

        except ValueError as val_err:
            # Capturar errores de valor locales
            return {
                "success": False,
                "error_type": "VALUE_ERROR",
                "message": str(val_err)
            }

        except Exception as e:
            # Cualquier otro tipo de excepción no contemplada
            return {
                "success": False,
                "error_type": "UNKNOWN_ERROR",
                "message": f"Ocurrió un error inesperado al procesar la idea:\n{str(e)}"
            }
