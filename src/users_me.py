from fastapi import APIRouter
from sqlalchemy import select

from src.database import async_session_maker
from src.users.models import User
from src.users.schemas import UsersMe

users_me = APIRouter(prefix="/api")


@users_me.get('/users/me', response_model=UsersMe)
async def get_users_me():
    return {
        'result': 'true',
        'user': {
            'id': 1,
            'name': 'Пётр Иванов',
            'followers': [{'id': 2, 'name': 'Мария Иванова'}],
            'following': [{'id': 3, 'name': 'Антон Иванов'}]
        }
    }
