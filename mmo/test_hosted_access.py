import unittest
from unittest.mock import patch
from aiohttp.test_utils import TestClient, TestServer
import server

class HostedAccess(unittest.IsolatedAsyncioTestCase):
    async def test_hosted_cookie_is_secure_behind_tls_proxy(self):
        with patch.multiple(server, HOSTED=True, CODE='test-only', SECURE_PREVIEW_COOKIE=True):
            async with TestClient(TestServer(server.create_app())) as client:
                denied = await client.get('/xash/hive_sector_07_art.bsp')
                self.assertEqual(denied.status, 401)
                bad = await client.post('/xash/auth', json={'code':'incorrect'})
                self.assertEqual(bad.status, 401)
                ok = await client.post('/xash/auth', json={'code':'test-only'})
                self.assertEqual(ok.status, 200)
                cookie = ok.cookies[server.HIVE_COOKIE]
                self.assertTrue(cookie['secure'])
                self.assertTrue(cookie['httponly'])
                self.assertEqual(cookie['samesite'], 'Strict')
                self.assertEqual(cookie['path'], '/xash/')

    async def test_local_http_preview_cookie_still_works(self):
        with patch.multiple(server, HOSTED=True, CODE='test-only', SECURE_PREVIEW_COOKIE=False):
            async with TestClient(TestServer(server.create_app())) as client:
                ok = await client.post('/xash/auth', json={'code':'test-only'})
                self.assertEqual(ok.status, 200)
                self.assertFalse(ok.cookies[server.HIVE_COOKIE]['secure'])
                # Valid cookie passes the auth gate; this checkout need not contain a compiled map.
                response = await client.get('/xash/hive_sector_07_art.bsp')
                self.assertIn(response.status, (200, 404))
