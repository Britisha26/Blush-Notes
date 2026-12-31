import pytest
from conftest import PASSWORD

from website import create_app
from website.models import Note, User


def test_sign_up_logs_in_and_hashes_the_password(app, join):
    assert 'Asha&#39;s notes' in join().get('/').text
    with app.app_context():
        assert PASSWORD not in User.query.one().password


def test_email_is_unique_ignoring_case(app, join):
    join()
    join('ASHA@example.com')
    with app.app_context():
        assert User.query.count() == 1


@pytest.mark.parametrize('change', [{'email': 'nope'}, {'first_name': ' '}, {'password': 'short', 'confirmation': 'short'}, {'confirmation': 'different1'}])
def test_bad_sign_up_is_rejected(app, change):
    form = {'email': 'a@example.com', 'first_name': 'A', 'password': PASSWORD, 'confirmation': PASSWORD}
    app.test_client().post('/sign-up', data=form | change)
    with app.app_context():
        assert User.query.count() == 0


def test_login_and_logout(app, join):
    join()
    client = app.test_client()
    wrong = client.post('/login', data={'email': 'asha@example.com', 'password': 'wrong'})
    unknown = client.post('/login', data={'email': 'who@example.com', 'password': 'wrong'})
    assert 'match an account' in wrong.text and 'match an account' in unknown.text
    client.post('/login', data={'email': 'asha@example.com', 'password': PASSWORD})
    assert client.get('/account').status_code == 200
    client.post('/logout')
    assert client.get('/account').status_code == 302


@pytest.mark.parametrize(('target', 'expected'), [('/archive', '/archive'), ('//evil.example', '/'), ('https://evil.example', '/'), ('/\\evil.example', '/')])
def test_login_only_redirects_within_the_site(app, join, target, expected):
    join()
    response = app.test_client().post('/login', query_string={'next': target}, data={'email': 'asha@example.com', 'password': PASSWORD})
    assert response.location == expected


def test_change_password(app, join):
    client = join()
    new = {'password': 'new-password', 'confirmation': 'new-password'}
    client.post('/account/password', data={'current': 'wrong'} | new)
    client.post('/account/password', data={'current': PASSWORD} | new)
    login = app.test_client().post('/login', data={'email': 'asha@example.com', 'password': 'new-password'})
    assert login.status_code == 302


def test_deleting_an_account_removes_its_notes(app, join):
    client = join()
    client.post('/notes/new', data={'note': 'hello'})
    client.post('/account/delete', data={'current': 'wrong'})
    with app.app_context():
        assert User.query.count() == 1
    client.post('/account/delete', data={'current': PASSWORD})
    with app.app_context():
        assert (User.query.count(), Note.query.count()) == (0, 0)


def test_forms_need_a_csrf_token(tmp_path):
    app = create_app({'SECRET_KEY': 'test', 'SQLALCHEMY_DATABASE_URI': f'sqlite:///{tmp_path / "csrf.db"}'})
    app.test_client().post('/sign-up', data={'email': 'a@example.com', 'first_name': 'A', 'password': PASSWORD, 'confirmation': PASSWORD})
    with app.app_context():
        assert User.query.count() == 0
