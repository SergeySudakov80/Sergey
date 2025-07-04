import os
import uuid

from fastapi import UploadFile
from sqlalchemy import select, func, desc
from sqlalchemy.orm import joinedload, selectinload
from fastapi import APIRouter, Header

from src.database import async_session_maker
from src.models import User, Like, Image

from src.tweets.schemas import TweetOut, TweetCreate
from src.models import Tweet

tweets = APIRouter(prefix="/api", tags=['Работа с твитами'])


@tweets.get('/tweets', response_model=TweetOut)
async def get_tweets_by_user(api_key: str = Header(None)):
    async with async_session_maker() as session:
        tweets_result = []
        query_user = select(User).where(User.api_key == api_key).options(selectinload(User.following))
        user = await session.scalar(query_user)
        tweets_id_list = [user.id]
        for i in user.following:
            tweets_id_list.append(i.id)
        if api_key == 'test':
            query_tweet = select(Tweet).options(
                joinedload(Tweet.user).subqueryload(User.tweets),
                joinedload(Tweet.likes),
                joinedload(Tweet.images))
        else:
            query_tweet = select(Tweet).where(Tweet.user_id.in_(tweets_id_list))\
                .options(
                joinedload(Tweet.user).subqueryload(User.tweets),
                joinedload(Tweet.likes),
                joinedload(Tweet.images),
            )
        tweets_list = await session.scalars(query_tweet)
        tweets_list_result = tweets_list.unique().all()

        for tweet in tweets_list_result:
            likes = []
            for like in tweet.likes:
                print()
                user_name = await session.scalar(select(User.name).where(User.id == like.user_id))
                likes.append(
                    {"user_id": like.user_id,
                     "name": user_name}
                )
            attachments = [image.media_path for image in tweet.images]
            data = {
                "id": tweet.id,
                "content": tweet.content,
                "attachments": attachments,
                "author": {
                    "id": tweet.user.id,
                    "name": tweet.user.name
                },
                "likes": likes
            }
            tweets_result.append(data)
        tweets_result.sort(key=lambda x: len(x['likes']), reverse=True)
    return {
        'result': 'true',
        'tweets': tweets_result
    }


@tweets.post('/tweets')
async def created_new_tweet(tweet_form: TweetCreate, api_key: str = Header(None)):
    async with async_session_maker() as session:
        query = select(User).where(User.api_key == api_key)
        user = await session.scalar(query)
        tweet_data = tweet_form.tweet_data
        tweet = Tweet(content=tweet_data, user_id=user.id)
        session.add(tweet)
        query = select(Image).where(Image.id.in_(tweet_form.tweet_media_ids))
        images = await session.scalars(query)
        for image in images.all():
            image.tweets_id = tweet.id
        await session.commit()
    return {
        'result': True,
        'tweet_id': tweet.id
    }


@tweets.post('/medias')
async def load_file(file: UploadFile):
    basename, extension = os.path.splitext(file.filename)
    file.filename = str(uuid.uuid4()) + extension
    path_to_file = f'images/{file.filename}'
    with open(path_to_file, 'wb') as f:
        f.write(file.file.read())
    async with async_session_maker() as session:
        path_to_file = f'images/{file.filename}'
        image_obj = Image(media_path=path_to_file)
        session.add(image_obj)
        await session.commit()
    return {'result': True, 'media_id': image_obj.id}


@tweets.delete('/tweets/{id}')
async def delete_tweets_by_id(id: int, api_key: str = Header(None)):
    async with async_session_maker() as session:
        query_tweet = select(Tweet).where(Tweet.id == id)\
            .options(
            joinedload(Tweet.images)
        )
        tweet = await session.scalar(query_tweet)
        query_user = select(User).where(User.api_key == api_key)
        user = await session.scalar(query_user)
        if tweet.user_id == user.id:
            for file in tweet.images:
                os.remove(file.media_path)
            await session.delete(tweet)
            await session.commit()
            return {
                    "result": True
                }
        return 404


@tweets.post('/tweets/{id}/likes')
async def add_like_by_tweet(id: int, api_key: str = Header(None)):
    async with async_session_maker() as session:
        query_tweet = select(Tweet).where(Tweet.id == id).options(joinedload(Tweet.likes))
        tweet = await session.scalar(query_tweet)
        query_user = select(User).where(User.api_key == api_key)
        user = await session.scalar(query_user)
        if tweet.user_id != user.id:
            like = Like(user_id=user.id, tweets_id=tweet.id)
            session.add(like)
            await session.commit()
            return {
                "result": True
            }


@tweets.delete('/tweets/{id}/likes')
async def delete_likes_by_id(id:int, api_key: str = Header(None)):
    async with async_session_maker() as session:
        query_user = select(User).where(User.api_key == api_key)
        user = await session.scalar(query_user)
        query_like = select(Like).where(Like.user_id==user.id and Like.tweets_id==id)
        like = await session.scalar(query_like)
        print(like.id)
        await session.delete(like)
        await session.commit()
        return {
            "result": True
        }
