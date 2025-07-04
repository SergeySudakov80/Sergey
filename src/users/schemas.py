from typing import List

from pydantic import BaseModel


class Follow(BaseModel):
    id: int
    name: str


class User(BaseModel):
    id: int = 1
    name: str = 'Пушкин'
    followers: List[Follow] = []
    following: List[Follow] = []


class UserOut(BaseModel):
    id: int
    name: str


class UsersMe(BaseModel):
    result: bool = 'true'
    user: User





class UserGet(BaseModel):
    id: int
    name: str
    api_key: str


