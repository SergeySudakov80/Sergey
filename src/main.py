from contextlib import asynccontextmanager
from fastapi import FastAPI
from src.users_me import users_me
from src.users.router import router as router_user
from src.database import engine, async_session_maker


@asynccontextmanager
async def lifespan(app: FastAPI):
    engine.connect()

    yield
    await engine.dispose()

app = FastAPI(lifespan=lifespan)
app.include_router(users_me)
app.include_router(router_user)





# @app.get('/api/tweets')
# async def get_all_tweets():
#     return {
#         'result': 'true',
#         'tweets':[
#             {
#                 'id': 1,
#                 'content': 'ghdhdd',
#                 'attachments': [
#                     'link_1',
#                     'link_2',
#                 ],
#                 'author': {
#                     'id': 1,
#                     'name': 'Gmjgkjg'
#                 },
#                 'likes': [
#                     {
#                         'user_id': 2,
#                         'name': 'Jjgkf'
#                     }
#                 ]
#             }
#         ]
#     }
