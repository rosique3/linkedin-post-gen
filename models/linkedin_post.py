from pydantic import BaseModel, Field, field_validator

class LinkedinPost(BaseModel):
    title: str = Field(
        ...,
        description="Un título llamativo y atractivo para la publicación de LinkedIn. Debe captar la atención.",
        min_length=5,
        max_length=150
    )
    content: str = Field(
        ...,
        description="El cuerpo principal de la publicación. Debe ser estructurado, legible, profesional, interactivo y con saltos de línea adecuados.",
        min_length=20
    )
    hashtags: list[str] = Field(
        ...,
        description="Una lista de 3 a 5 hashtags relevantes para la publicación. Cada uno debe iniciar con '#' o se le agregará automáticamente."
    )
    category: str = Field(
        ...,
        description="La categoría temática de la publicación (por ejemplo: Tecnología, Desarrollo Profesional, Liderazgo, Productividad)."
    )

    @field_validator("hashtags")
    @classmethod
    def validate_hashtags(cls, v: list[str]) -> list[str]:
        if not v:
            raise ValueError("La lista de hashtags no puede estar vacía.")
        cleaned = []
        for tag in v:
            tag_str = tag.strip()
            if not tag_str:
                continue
            # Asegurar que comience con '#'
            if not tag_str.startswith("#"):
                tag_str = f"#{tag_str}"
            cleaned.append(tag_str)
        return cleaned
