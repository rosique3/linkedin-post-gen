import os
from openai import OpenAI
from models.linkedin_post import LinkedinPost

class OpenAIClient:
    """
    Cliente de OpenAI encargado de realizar solicitudes estructuradas para la generación de publicaciones.
    """
    def __init__(self):
        # La API Key debe estar en el entorno
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key or self.api_key.strip() == "" or self.api_key == "your_openai_api_key_here":
            raise ValueError(
                "La clave OPENAI_API_KEY no se encuentra configurada en el entorno o en el archivo .env.\n"
                "Por favor, configure una clave válida antes de continuar."
            )
        
        # Inicializar el cliente SDK
        self.client = OpenAI(api_key=self.api_key)
        # Modelo recomendado compatible con Structured Outputs
        self.model = "gpt-4o-2024-08-06"

    def generate_linkedin_post(self, prompt: str) -> LinkedinPost:
        """
        Genera una publicación de LinkedIn a partir de un prompt o idea del usuario.
        Utiliza client.responses.parse() con text_format.
        """
        system_instruction = (
            "Eres un copywriter profesional de LinkedIn altamente creativo y experto en marketing digital.\n"
            "Tu tarea es tomar la idea del usuario y transformarla en un post estructurado premium de LinkedIn.\n"
            "Reglas clave:\n"
            "1. Crea un 'title' magnético que enganche al lector de inmediato.\n"
            "2. Estructura el 'content' con párrafos cortos, viñetas (cuando sea adecuado) y saltos de línea abundantes. "
            "El tono debe ser profesional, empático y persuasivo, promoviendo el debate.\n"
            "3. Proporciona una lista 'hashtags' con un mínimo de 3 y un máximo de 5 etiquetas súper relevantes y bien orientadas.\n"
            "4. Asigna una 'category' (por ejemplo: Liderazgo, Innovación, Tecnología, Productividad, Emprendimiento, Desarrollo Profesional)."
        )

        try:
            # Uso del método client.responses.parse requerido por la consigna
            response = self.client.responses.parse(
                model=self.model,
                input=[
                    {"role": "system", "content": system_instruction},
                    {"role": "user", "content": f"Idea del usuario: {prompt}"}
                ],
                text_format=LinkedinPost
            )
            
            # Obtener el objeto validado por Pydantic
            post = response.output_parsed
            
            if post is None:
                raise ValueError("El modelo no generó una respuesta estructurada válida.")
                
            return post

        except Exception as e:
            # Propagar el error para que sea capturado en la capa superior
            raise e
