from ctypes import Array
from typing import List

from pydantic import BaseModel, ConfigDict


class User(BaseModel):
    id: int = 1
    tweet_data: str
    tweet_media_ids: Array[int]


class UsersMe(BaseModel):
    result: bool = 'true'
    user: User