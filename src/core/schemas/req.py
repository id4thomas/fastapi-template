from pydantic import BaseModel, Field


class InferenceRequest[T](BaseModel):
    data: T | None = Field(None, description="Body to send for processing")
