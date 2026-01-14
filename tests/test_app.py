from app import app


def test_index_sets_session_and_redirects():
	app.config['TESTING'] = True
	client = app.test_client()

	resp = client.get('/', follow_redirects=False)
	assert resp.status_code == 200
	assert b'Gothon from Planet Percal #25' in resp.data

	with client.session_transaction() as sess:
		assert sess['room_name'] == 'central_corridor'
		assert sess['map_name'] == 'default'


def test_game_requires_session_redirects_to_index():
	app.config['TESTING'] = True
	client = app.test_client()

	resp = client.get('/game', follow_redirects=False)
	assert resp.status_code == 302
	assert resp.headers['Location'].endswith('/')


def test_game_get_renders_room():
	app.config['TESTING'] = True
	client = app.test_client()

	with client.session_transaction() as sess:
		sess['room_name'] = 'central_corridor'
		sess['map_name'] = 'default'

	resp = client.get('/game')
	assert resp.status_code == 200
	assert b'Central Corridor' in resp.data
	assert b'shoot!' in resp.data


def test_game_post_moves_rooms():
	app.config['TESTING'] = True
	client = app.test_client()

	with client.session_transaction() as sess:
		sess['room_name'] = 'central_corridor'
		sess['map_name'] = 'default'

	resp = client.post('/game', data={'action': 'tell a joke'}, follow_redirects=False)
	assert resp.status_code == 302
	assert resp.headers['Location'].endswith('/game')

	with client.session_transaction() as sess:
		assert sess['room_name'] == 'laser_weapon_armory'