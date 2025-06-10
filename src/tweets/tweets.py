from fastapi import APIRouter

from src.users.schemas import UsersMe

tweets = APIRouter(prefix="/api")


@tweets.get('/users/me', response_model=UsersMe)
async def get_users_me():
    return {
        'result': 'true',
        'user': {
            'id': 1,
            'name': 'Пётр Иванов',
            'followers': [{'id': 2, 'name': 'Мария Мванова'}],
            'following': [{'id': 3, 'name': 'Антон Иванов'}]
        }
    }
