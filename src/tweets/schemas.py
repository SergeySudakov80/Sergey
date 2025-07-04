from ctypes import Array
from typing import List

from pydantic import BaseModel, ConfigDict


class Tweet(BaseModel):
    id: int = 1
    content: str
    tweet_media_ids: Array[int]
