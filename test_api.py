from fastapi.testclient import TestClient
from unittest.mock import patch
from server import app
import httpx
with TestClient(app) as c:
    assert 'Random' in c.get('/').text or 'FOREST' in c.get('/').text
    data = dict(context='Тест',question='Как начать?')
    with patch('server.httpx.post') as post:
        post.return_value.json.return_value={'message':{'content':'Совет'}}
        assert c.post('/mentor',json=data).json()=={'answer':'Совет'}
        post.side_effect=httpx.ConnectError('offline')
        assert c.post('/mentor',json=data).status_code==503
    assert c.post('/mentor',json={}).status_code==422
print('API OK (mock)')
