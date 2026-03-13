from enum import Enum

class Status(Enum):
    IN_CHAT = "in_chat"
    IN_SEARCH = "in_search"
    NOT_ACTIVE = "not_active"

class Gender(Enum):
    MALE = "👱 М"
    FEMALE = "👩 Д"

class AuthorizationEnum(Enum):
    AUTHORIZED = "authorized"
    NOT_AUTHORIZED = "not authorized"