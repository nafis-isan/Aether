from typing import Literal

from app.config import settings

ModelRole = Literal["general", "coding", "glm", "vision", "fast", "gemma", "omni"]


def resolve_model(role: ModelRole) -> str:
    if role == "general":
        return settings.primary_model
    if role == "coding":
        return settings.coding_model
    if role == "glm":
        return settings.glm_model
    if role == "vision":
        return settings.vision_model
    if role == "fast":
        return settings.fast_model
    if role == "gemma":
        return settings.gemma_model
    if role == "omni":
        return settings.omni_model
    raise ValueError(f"Unsupported model role: {role}")
