
from pydantic import BaseModel, Field


class IncidentAcknowledge(BaseModel):
    changed_by: str = Field(
        default="operator",
        min_length=1,
        max_length=100
    )

    description: str = Field(
        default="Incident acknowledged by operator.",
        max_length=1000
    )
