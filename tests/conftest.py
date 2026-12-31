import pytest

from website import create_app

PASSWORD = 'correct-horse'


@pytest.fixture
def app(tmp_path):
    return create_app({
        'TESTING': True,
        'SECRET_KEY': 'test',
        'WTF_CSRF_ENABLED': False,
        'SQLALCHEMY_DATABASE_URI': f'sqlite:///{tmp_path / "test.db"}',
    })


@pytest.fixture
def join(app):
    """Sign up a new person and return their logged-in browser."""
    def _join(email='asha@example.com', name='Asha'):
        client = app.test_client()
        client.post('/sign-up', data={
            'email': email, 'first_name': name, 'password': PASSWORD, 'confirmation': PASSWORD,
        })
        return client
    return _join
