import requests
Base_URL='http://127.0.0.1:8000'

def test_login_success():
    r=requests.post(f'{Base_URL}/api/auth/login',
                    json={"username": "alice", "password": "alice123"},
                    )
    assert 200==r.status_code
    assert 'access_token' in r.json()

