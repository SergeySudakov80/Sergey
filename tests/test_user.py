from http import HTTPStatus

from tests.response_good import user_get, tweets_get

result = {'result': True}


async def test_users_me(client) -> None:
    """
        Тест получения информации о себе
    """
    response = await client.get("/api/users/me", headers={"api-key": "user1"})
    user_data = response.json()
    assert response.status_code == HTTPStatus.OK
    assert user_data == user_get


async def test_get_user_by_id(client) -> None:
    """
        Тест получения информации о другом пользователе по ID
    """
    response = await client.get("/api/users/1")
    user_data = response.json()
    assert response.status_code == HTTPStatus.OK
    assert user_data == user_get


async def test_add_follow(client) -> None:
    """
        Тест подписки на пользователя
    """
    response = await client.post("/api/users/1/follow", headers={"api-key": "user3"})
    follow_data = response.json()
    assert response.status_code == HTTPStatus.OK
    assert follow_data == result


async def test_del_follow(client) -> None:
    """
        Тест отписки от пользователя
    """
    response = await client.delete("/api/users/1/follow", headers={"api-key": "user2"})
    follow_data = response.json()
    assert response.status_code == HTTPStatus.OK
    assert follow_data == result


async def test_get_all_tweets(client) -> None:
    """
        Тест получения всех твитов
    """
    response = await client.get("/api/tweets")
    tweets_data = response.json()
    assert response.status_code == HTTPStatus.OK
    assert tweets_data == tweets_get


async def test_add_tweet_without_image(client) -> None:
    """
        Тест публикации твита без изображения
    """
    response = await client.post("/api/tweets",
                                 headers={"api-key": "user1"},
                                 json={"tweet_data": "Hello!", "tweet_media_ids": [0]})
    tweets_data = response.json()
    assert response.status_code == HTTPStatus.OK
    assert tweets_data == {"result": True, "tweet_id": 3}


async def test_add_image(client) -> None:
    """
        Тест добавления изображения
    """
    response = await client.post("/api/medias",
                                 files={"file": ("filename", open('tests/images/cat.jpg', "rb"), "image/jpeg")})
    image_data = response.json()
    assert response.status_code == HTTPStatus.OK
    assert image_data == {"result": True, "media_id": 2}


async def test_add_tweet_with_image(client) -> None:
    """
        Тест публикации твита с изображением
    """
    response = await client.post("/api/tweets",
                                 headers={"api-key": "user1"},
                                 json={"tweet_data": "Hello!", "tweet_media_ids": [2]})
    tweets_data = response.json()
    print(tweets_data)
    assert response.status_code == HTTPStatus.OK
    assert tweets_data == {"result": True, "tweet_id": 4}


async def test_del_tweet(client) -> None:
    """
        Тест удаления твита
    """
    response = await client.delete("/api/tweets/4", headers={"api-key": "user1"})
    tweets_data = response.json()
    assert response.status_code == HTTPStatus.OK
    assert tweets_data == {"result": True}


async def test_add_like_my_tweet(client) -> None:
    """
        Тест ошибки добавления лайка своему твиту
    """
    response = await client.post("/api/tweets/1/likes", headers={"api-key": "user1"})
    like_data = response.json()
    assert response.status_code == HTTPStatus.OK
    assert not like_data == {"result": True}


async def test_add_like_other_tweet(client) -> None:
    """
        Тест добавления лайка чужому твиту
    """
    response = await client.post("/api/tweets/1/likes", headers={"api-key": "user2"})
    like_data = response.json()
    assert response.status_code == HTTPStatus.OK
    assert like_data == {"result": True}


async def test_del_like_tweet(client) -> None:
    """
        Тест удаления своего лайка
    """
    response = await client.delete("/api/tweets/1/likes", headers={"api-key": "user2"})
    like_data = response.json()
    assert response.status_code == HTTPStatus.OK
    assert like_data == {"result": True}
