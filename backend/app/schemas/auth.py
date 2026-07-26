from pydantic import BaseModel
from pydantic import EmailStr


class RegisterUser(BaseModel):

    name: str

    email: EmailStr
