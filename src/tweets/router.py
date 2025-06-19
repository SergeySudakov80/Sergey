from fastapi import APIRouter

#from src.tweets.schemas import Tweet

tweets = APIRouter(prefix="/api")


@tweets.get('/tweets')
async def get_tweets_by_user():
    return {
        'result': 'true',
        'tweets': [
            {
                'id': 1,
                'content': 'Привет всем!',
                'attachments': ['link_1', 'link_2'],
                'author': {'id': 3, 'name': 'Антон Иванов'},
                'likes': [{'user_id': 2, 'name': 'Пушкин'}]
            },
        ],
    }
