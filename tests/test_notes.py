import pytest

from website.models import MAX_BODY


def add(client, note='Buy lemons', **extra):
    return client.post('/notes/new', data={'note': note, **extra})


def test_visitors_see_the_landing_page_only(app):
    client = app.test_client()
    assert 'Start writing' in client.get('/').text
    for path in ('/archive', '/notes/new', '/export', '/account'):
        assert client.get(path).status_code == 302


def test_add_edit_and_delete(join):
    client = join()
    add(client, title='Shop')
    assert 'Buy lemons' in client.get('/').text
    client.post('/notes/1', data={'title': 'Shop', 'note': 'Buy limes', 'colour': 'mint'})
    page = client.get('/').text
    assert 'Buy limes' in page and 'Buy lemons' not in page
    client.post('/notes/1/delete')
    assert client.get('/notes/1').status_code == 404


@pytest.mark.parametrize('note', ['', '   ', 'x' * (MAX_BODY + 1)])
def test_invalid_notes_are_not_saved(join, note):
    client = join()
    add(client, note)
    assert client.get('/export').get_json() == []


def test_rejected_edit_keeps_the_saved_note(join):
    client = join()
    add(client)
    assert client.post('/notes/1', data={'title': 'New', 'note': ' '}).status_code == 200
    saved = client.get('/export').get_json()[0]
    assert (saved['title'], saved['note']) == ('', 'Buy lemons')


def test_nobody_can_touch_another_persons_note(join):
    owner, other = join(), join('ben@example.com', 'Ben')
    add(owner)
    assert other.get('/notes/1').status_code == 404
    assert other.post('/notes/1', data={'note': 'changed'}).status_code == 404
    for action in ('pin', 'archive', 'delete'):
        assert other.post(f'/notes/1/{action}').status_code == 404
    assert other.get('/export').get_json() == []
    assert owner.get('/export').get_json()[0]['note'] == 'Buy lemons'


def test_search_and_colour_filter(join):
    client = join()
    add(client, 'Buy lemons', colour='butter')
    add(client, '100% done', colour='mint')
    assert 'Buy lemons' in client.get('/?q=LEMON').text
    percent = client.get('/?q=%25').text
    assert '100% done' in percent and 'Buy lemons' not in percent
    mint = client.get('/?colour=mint').text
    assert '100% done' in mint and 'Buy lemons' not in mint


def test_pinned_notes_come_first(join):
    client = join()
    add(client, 'older')
    add(client, 'newer')
    client.post('/notes/1/pin')
    page = client.get('/').text
    assert page.index('older') < page.index('newer')


def test_archive_and_restore(join):
    client = join()
    add(client)
    client.post('/notes/1/archive')
    assert 'Buy lemons' not in client.get('/').text
    assert 'Buy lemons' in client.get('/archive').text
    client.post('/notes/1/archive')
    assert 'Buy lemons' in client.get('/').text


def test_note_text_is_escaped(join):
    client = join()
    add(client, '<script>alert(1)</script>')
    assert '<script>alert' not in client.get('/').text


def test_unknown_action(join):
    client = join()
    add(client)
    assert client.post('/notes/1/explode').status_code == 404
