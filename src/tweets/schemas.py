from ctypes import Array
from typing import List, Optional

from pydantic import BaseModel
from src.users.schemas import UserOut


class Like(BaseModel):
    user_id: int
    name: str


class Image(BaseModel):
    link_1: str
    link_2: str


class Tweet(BaseModel):
    id: int
    content: str
    author: UserOut
    likes: List[Like]
    attachments: List[str]


class TweetOut(BaseModel):
    result: str
    tweets: List[Tweet]


class TweetCreate(BaseModel):
    tweet_data: str
    tweet_media_ids: Optional[List[int]] = None

