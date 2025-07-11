import os
import uuid

from fastapi import UploadFile
from sqlalchemy import select
from sqlalchemy.orm import joinedload
from fastapi import APIRouter, Header

from src.database import async_session_maker
from src.models import User, Like, Image

from src.tweets.schemas import TweetOut, TweetCreate
from src.models import Tweet

tweets = APIRouter(prefix="/api", tags=['Работа с твитами'])


@tweets.get('/tweets', summary="Получить все твиты", response_model=TweetOut)
async def get_tweets_by_user(api_key: str = Header(None)):
    """
    Получение всех твитов отсортированные по количеству лайков
    """
    async with async_session_maker() as session:
        tweets_result = []
        query_tweet = select(Tweet).options(
                joinedload(Tweet.user).subqueryload(User.tweets),
                joinedload(Tweet.likes),
                joinedload(Tweet.images))
        tweets_list = await session.scalars(query_tweet)
        tweets_list_result = tweets_list.unique().all()

        for tweet in tweets_list_result:
            likes = []
            for like in tweet.likes:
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


@tweets.post('/tweets', summary="Создать новый твит")
async def created_new_tweet(tweet_form: TweetCreate, api_key: str = Header(None)):
    """
    Создание нового твита текущим пользователем
    """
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


@tweets.post('/medias', summary="Добавить изображения к новому твиту")
async def load_file(file: UploadFile):
    """
    Добавление фотографий при создании нового твита.
    """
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


@tweets.delete('/tweets/{id}', summary="Удаление твита по ID")
async def delete_tweets_by_id(id: int, api_key: str = Header(None)):
    """
    Удалить твит может только пользователь создавший его
    При удалении твита удаляется и прикрепленные изображения
    Удаление изображения производится так же из папки-хранилища
    :param id: id удаляемого твита
    :param api_key: текущий пользователь удаляющий свой твит
    :return: в случае успешного удаление True
    """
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


@tweets.post('/tweets/{id}/likes', summary="Добавление лайка твиту")
async def add_like_by_tweet(id: int, api_key: str = Header(None)):
    """
    Добавление лайка твиту от текущего пользователя
    Самому себе лайк установить невозможно
    :param id: id лайка
    :param api_key: текущий пользователь
    """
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


@tweets.delete('/tweets/{id}/likes', summary="Удаление лайка у твита")
async def delete_likes_by_id(id:int, api_key: str = Header(None)):
    """
    Удаление лайка с твита текущим пользователем
    Можно удалить только свой лайк
    :param id: id лайка
    :param api_key: текущий пользователь
    """
    async with async_session_maker() as session:
        query_user = select(User).where(User.api_key == api_key)
        user = await session.scalar(query_user)
        query_like = select(Like).where(Like.user_id == user.id and Like.tweets_id == id)
        like = await session.scalar(query_like)
        print(like.id)
        await session.delete(like)
        await session.commit()
        return {
            "result": True
        }
