import asyncio
import json
from pathlib import Path
import unittest
from unittest.mock import MagicMock,AsyncMock
from aiohttp import ClientConnectionError
from tests.loader import api,models

class ClientTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.payload=json.loads((Path(__file__).parent/"fixtures/products.json").read_text())
        self.response=MagicMock(status=200)
        self.response.json=AsyncMock(return_value=self.payload)
        self.context=MagicMock()
        self.context.__aenter__=AsyncMock(return_value=self.response)
        self.context.__aexit__=AsyncMock(return_value=False)
        self.session=MagicMock();self.session.get.return_value=self.context
        self.client=api.RaiffeisenClient(self.session,"1196")
    async def test_exact_get_and_headers(self):
        self.assertEqual(len(await self.client.async_get_rates()),12)
        args,kw=self.session.get.call_args
        self.assertEqual(args,("https://api.raiffeisen.ch/loan-product-service/v1/products",))
        self.assertEqual(kw["headers"],{"Accept":"application/json","Content-Type":"application/json","x-rai-bankcode":"1196","x-rai-channel":"INFORMATION"})
        self.assertFalse(kw["allow_redirects"]);self.assertEqual(kw["timeout"].total,30)
    async def test_http_errors(self):
        for status in (301,404,500):
            self.response.status=status
            with self.subTest(status=status),self.assertRaises(api.ApiError):await self.client.async_get_rates()
    async def test_access_errors(self):
        for status in (401,403):
            self.response.status=status
            with self.subTest(status=status),self.assertRaises(api.ApiAccessError):await self.client.async_get_rates()
    async def test_rate_limit(self):
        self.response.status=429
        with self.assertRaises(api.ApiRateLimitError):await self.client.async_get_rates()
    async def test_invalid_json(self):
        self.response.json.side_effect=ValueError("invalid")
        with self.assertRaises(models.ApiDataError):await self.client.async_get_rates()
    async def test_invalid_schema(self):
        self.response.json.return_value={"error":"not products"}
        with self.assertRaises(models.ApiDataError):await self.client.async_get_rates()
    async def test_network_and_timeout(self):
        for error in (ClientConnectionError("offline"),asyncio.TimeoutError()):
            self.context.__aenter__.side_effect=error
            with self.subTest(error=error),self.assertRaises(api.ApiError):await self.client.async_get_rates()
    def test_invalid_bank_codes(self):
        for bad in ("119","11960","abcd","1196\r\n",1196):
            with self.subTest(bad=bad),self.assertRaises(ValueError):api.RaiffeisenClient(self.session,bad)
