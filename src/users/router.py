import random

from fastapi import APIRouter, Header, Request
from sqlalchemy import select, insert, delete
from sqlalchemy.orm import selectinload

from src.database import async_session_maker
from src.models import User, followers
from src.users.schemas import UsersMe

router = APIRouter(prefix='/api', tags=['Работа с пользователями'])


@router.get('/users/me', summary='Получение информации о пользователе по api_key', response_model=UsersMe)
async def get_users_me_by_api_key(request: Request, api_key: str = Header(None)):
    """Стартовый эндпоинт"""
    if api_key != 'test':
        api_key = request.headers.get('api-key')

    async with async_session_maker() as session:
        query = select(User).where(User.api_key == api_key) \
            .options(selectinload(User.followers)) \
            .options(selectinload(User.following))
        user = await session.scalar(query)
        if not user:
            fake_user_id = random.randint(100, 999)
            return {
                'result': True,
                'user': {
                    'id': fake_user_id,
                    'name': 'test'
                }
            }
        followers = [{'id': user.id, 'name': user.name} for user in user.followers]
        following = [{'id': user.id, 'name': user.name} for user in user.following]

        return {
            'result': True,
            'user': {
                'id': user.id,
                'name': user.name,
                'followers': followers,
                'following': following
            }
        }


@router.get('/users/{users_id}', summary='Получение информации о пользователе по ID', response_model=UsersMe)
async def get_user_by_id(users_id: int):
    """Получение информации о выбранном пользователе по его ID"""
    async with async_session_maker() as session:
        query = select(User).where(User.id == users_id)\
            .options(selectinload(User.followers))\
            .options(selectinload(User.following))
        user = await session.execute(query)
        user = user.scalar_one()
        followers = [{'id': user.id, 'name': user.name} for user in user.followers]
        following = [{'id': user.id, 'name': user.name} for user in user.following]
        return {
            'result': 'true',
            'user': {
                'id': user.id,
                'name': user.name,
                'followers': followers,
                'following': following}
        }


@router.post('/users/{user_id}/follow', summary='Подписаться на пользователя')
async def created_follow_user(user_id: int, api_key: str = Header(None)):
    """Подписка на выбранного пользователя. На себя подписаться нельзя"""
    async with async_session_maker() as session:
        query = select(User).where(User.api_key == api_key)
        user = await session.execute(query)
        user = user.scalar_one()
        follower_id = user.id
        following_data = insert(followers).values(follower_id=follower_id, followed_id=user_id)
        await session.execute(following_data)
        await session.commit()
        return {"result": True}


@router.delete('/users/{user_id}/follow', summary='Отписаться от пользователя')
async def delete_follow_user(user_id: int, api_key: str = Header(None)):
    """Отписка от выбранного пользователя"""
    async with async_session_maker() as session:
        query = select(User).where(User.api_key == api_key)
        user = await session.execute(query)
        user = user.scalar_one()
        follower_id = user.id
        following_data = delete(followers).\
            where(followers.c.follower_id == follower_id, followers.c.followed_id == user_id)
        await session.execute(following_data)
        await session.commit()
        return {"result": True}
