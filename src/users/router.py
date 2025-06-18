import random
from typing import Annotated

from fastapi import APIRouter, Header, Request, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import joinedload, selectinload

from src.database import async_session_maker
from src.models import User, followers
from src.users.schemas import UsersMe, UserGet

router = APIRouter(prefix='/api', tags=['Работа с пользователями'])


@router.get('/users/me', summary='Получение информации о пользователе', response_model=UsersMe)
async def get_users_me_by_api_key(request: Request, api_key: str = Header(None)):
    if api_key != 'test':
        api_key = request.headers.get('api-key')

    async with async_session_maker() as session:
        query = select(User).where(User.api_key == api_key) \
            .options(selectinload(User.followers)) \
            .options(selectinload(User.following))
        user = await session.scalar(query)

        if not user:
            # Генерируем тестовые данные, если пользователь не найден
            fake_user_id = random.randint(100, 999)


            return {
                'result': True,
                'user': {
                    'id': fake_user_id,
                    'name': "test",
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

@router.get('/users/{users_id}', summary='Получение информации о пользователе', response_model=UsersMe)
async def get_user_by_id(users_id: int):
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
