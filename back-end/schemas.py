from pydantic import BaseModel, Field
from datetime import date
from decimal import Decimal
from typing import Literal

class ModeloRegistro(BaseModel):
    name: str
    value: Decimal = Field(gt=0)

class ModeloLot(BaseModel):
    name: str
    value: Decimal = Field(gt=0)
    expiration_date: date

class UserRegister(BaseModel):
    username: str 
    password: str = Field(min_length=8)

class UserLogin(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserResponse(BaseModel):
    username: str
    role: str

class UserRoleUpdate(BaseModel):
    role: Literal["operator", "storage", "admin"]