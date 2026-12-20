import os
import unittest
from unittest.mock import patch

from httpx import ASGITransport, AsyncClient, ConnectError, Request, Response

from main import DATA_SOURCE_URL, app


class SearchTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.enterContext(patch.dict(os.environ, MESSAGE_DEMO="1"))
        self.source = self.enterContext(patch("main.httpx.AsyncClient"))
        self.fetch = self.source.return_value.__aenter__.return_value.get
        self.client = await self.enterAsyncContext(
            AsyncClient(transport=ASGITransport(app=app), base_url="http://test")
        )

    async def start(self):
        await self.enterAsyncContext(app.router.lifespan_context(app))

    async def start_remote(self, payload):
        os.environ["MESSAGE_DEMO"] = "0"
        self.fetch.return_value = Response(
            200, json=payload, request=Request("GET", DATA_SOURCE_URL)
        )
        await self.start()
        self.fetch.assert_awaited_once_with(DATA_SOURCE_URL, params={"limit": 10000})

    async def test_offline_pagination(self):
        await self.start()
        self.source.assert_not_called()
        for page, ids in [(1, ["m1", "m3"]), (2, ["m5"]), (3, [])]:
            response = await self.client.get(f"/search?q=TICKET&limit=2&page={page}")
            self.assertEqual(response.status_code, 200)
            body = response.json()
            self.assertEqual((body["total"], body["page"], body["limit"]), (3, page, 2))
            self.assertEqual([m["id"] for m in body["items"]], ids)

    async def test_sender_substring(self):
        await self.start()
        response = await self.client.get("/search?q=MiR")
        self.assertEqual([m["id"] for m in response.json()["items"]], ["m1", "m4"])

    async def test_no_query_and_no_matches(self):
        await self.start()
        self.assertEqual((await self.client.get("/search")).json()["total"], 5)
        response = await self.client.get("/search?q=unicorn")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"total": 0, "page": 1, "limit": 10, "items": []})

    async def test_query_validation(self):
        await self.start()
        for query in ("page=0", "limit=0", "limit=101", "q="):
            with self.subTest(query=query):
                response = await self.client.get("/search?" + query)
                self.assertEqual(response.status_code, 422)

    async def test_empty_source_is_valid(self):
        await self.start_remote({"items": []})
        response = await self.client.get("/search")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total"], 0)

    async def test_default_remote_mode(self):
        del os.environ["MESSAGE_DEMO"]
        self.fetch.return_value = Response(
            200, json={"items": [{"message": "From upstream"}]},
            request=Request("GET", DATA_SOURCE_URL),
        )
        await self.start()
        response = await self.client.get("/search?q=upstream")
        self.assertEqual(response.json()["items"], [{"message": "From upstream"}])

    async def test_failed_fetch_is_unavailable(self):
        os.environ["MESSAGE_DEMO"] = "0"
        self.fetch.side_effect = ConnectError("Simulated outage")
        with self.assertLogs("main", level="ERROR"):
            await self.start()
        response = await self.client.get("/search")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json(), {"detail": "Message data unavailable"})

    async def test_invalid_source_is_unavailable(self):
        with self.assertLogs("main", level="ERROR"):
            await self.start_remote({"items": [{"message": None}]})
        self.assertEqual((await self.client.get("/search")).status_code, 503)
