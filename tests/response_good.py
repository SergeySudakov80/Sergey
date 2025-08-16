

user_get = {'result': True,
            'user': {
                'id': 1,
                'name': 'User1',
                'followers': [{'id': 2, 'name': 'User2'}],
                'following': [{'id': 2, 'name': 'User2'}]
            }}

tweets_get = {
    'result': 'true',
    'tweets': [
        {'id': 2,
         'content': 'Test tweet 2',
         'author': {'id': 2, 'name': 'User2'},
         'likes': [{'user_id': 1, 'name': 'User1'}],
         'attachments': []},
        {'id': 1,
         'content': 'Test tweet 1',
         'author': {'id': 1, 'name': 'User1'},
         'likes': [{'user_id': 2, 'name': 'User2'}],
         'attachments': ['images/test_image.jpg']},
    ]
}
