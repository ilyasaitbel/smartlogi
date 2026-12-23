from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
Phone = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20)]
Address = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)]
PositiveId = Annotated[int, Field(gt=0)]
Email = Annotated[EmailStr, Field(max_length=255)]


class RequestModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class PersonInput(RequestModel):
    nom: Name
    prenom: Name
    email: Email
    telephone: Phone
    adresse: Address
