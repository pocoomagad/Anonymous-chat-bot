from pydantic import BaseModel, field_validator, Field

import validators
import phonenumbers

from datetime import datetime

from src.moderation.exceptions import ValidateMessageException

class MessageProcessing(BaseModel):
    message: str

    @field_validator("message")
    @classmethod
    def validate_message(cls, v) -> str:
        validates =["url", "domain", "ipv4", "ipv6", "email", "card_number"]
        
        for validate in validates:
            try:
                phone = phonenumbers.parse(v, None)

                if getattr(validators, validate)(v):
                    raise ValidateMessageException
                
                elif phonenumbers.is_valid_number(phone):
                    raise ValidateMessageException
                
            except Exception:
                continue

        else:
            return v
        
class BanSchema(BaseModel):
    id: int 
    exp: datetime