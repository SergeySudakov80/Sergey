import datetime

from sqlalchemy import insert

from src.models import User, Tweet, Like, Image, followers

users_data = [
    {"name": "User1", "api_key": "user1"},
    {"name": "User2", "api_key": "user2"},
    {"name": "User3", "api_key": "user3"}
]

tweets_data = [
    {'content': 'Test tweet 1',
     'user_id': 1,
     },
    {'content': 'Test tweet 2',
     'user_id': 2,
     },
]


likes_data = [
    {'user_id': 1, 'tweets_id': 2},
    {'user_id': 2, 'tweets_id': 1},
]


followed_data = [
    {'follower_id': 1, 'followed_id': 2},
    {'follower_id': 2, 'followed_id': 1},
]


images_data = [
    {'tweets_id': 1, 'media_path': 'images/test_image.jpg'},
]


async def insert_data(conn):
    await conn.execute(insert(User), users_data)
    await conn.execute(insert(Tweet), tweets_data)
    await conn.execute(insert(Like), likes_data)
    await conn.execute(insert(Image), images_data)
    await conn.execute(insert(followers), followed_data)
