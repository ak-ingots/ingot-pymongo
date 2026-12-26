"""
The client against a real MongoDB: run by ``make integration``, which starts
the server of ``docker-compose.yml`` and sets ``INGOT_PYMONGO_TEST_PORT``;
skipped without it.
"""

import asyncio
import os
import pathlib
import re
import textwrap
import typing as t
import unittest

from ingots.testing import ProjectFixture, ProjectTestCase
from pymongo.errors import OperationFailure

from ingot_pymongo import MongoDbProject

PORT = os.environ.get("INGOT_PYMONGO_TEST_PORT", "")
CONFIGS: t.Final = {
    "MONGODB_DEFAULT_HOST": "127.0.0.1",
    "MONGODB_DEFAULT_PORT": PORT,
    "MONGODB_DEFAULT_USER": "ingot",
    "MONGODB_DEFAULT_PASSWORD": "p@ss:w/rd",
    "MONGODB_DEFAULT_SERVER_SELECTION_TIMEOUT": "5",
}
README = pathlib.Path(__file__).parent.parent / "README.md"


@unittest.skipUnless(PORT, "no MongoDB: run make integration")
class ServerTestCase(ProjectTestCase):
    project = ProjectFixture(MongoDbProject, configs=CONFIGS)

    async def test_the_start_connects(self) -> None:
        with self.assertLogs("ingot_pymongo", "INFO") as logs:
            async with asyncio.timeout(10):
                await self.project.mongodb.clients.default
        self.assertEqual(
            logs.records[0].getMessage(),
            f"<DefaultMongoDbClient 127.0.0.1:{PORT}>: connected as ingot",
        )

    async def test_the_example_of_the_readme_runs(self) -> None:
        example = re.search(
            r"^```python\n(mongodb = await .*?)^```$", README.read_text(), re.M | re.S
        )
        assert example is not None
        names: dict[str, t.Any] = {}
        body = textwrap.indent(example[1], "    ")
        exec(f"async def run(self):\n{body}    return info", names)
        async with asyncio.timeout(10):
            mongodb = await self.project.mongodb.clients.default
            await mongodb.client.drop_database("shop")
            self.addAsyncCleanup(mongodb.client.drop_database, "shop")
            info = await names["run"](self)
            orders = mongodb.get_database("shop").orders
            found = await orders.find({}, {"_id": 0}).to_list()
        self.assertEqual(found, [{"item": "ingot"}])
        self.assertRegex(info["version"], r"^\d+\.\d+\.\d+")

    async def test_a_wrong_password_fails_the_start(self) -> None:
        project = await ProjectFixture(
            MongoDbProject, configs={**CONFIGS, "MONGODB_DEFAULT_PASSWORD": "wr0ng"}
        ).create(self)
        with self.assertRaises(OperationFailure) as caught:
            async with asyncio.timeout(10):
                await project.mongodb.clients.default
        self.assertEqual(caught.exception.code, 18)  # AuthenticationFailed
        self.assertNotIn("wr0ng", str(caught.exception))
