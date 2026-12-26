"""The clients without a server: their configs, their start and shutdown."""

import asyncio
import socket
import typing as t
from unittest import mock

from ingots.defaults.settings.configs import SecureStrConfig, StrConfig
from ingots.puer import Slot, UserError
from ingots.testing import ProjectFixture, ProjectTestCase
from pymongo import AsyncMongoClient
from pymongo.errors import (
    ConfigurationError,
    InvalidOperation,
    ServerSelectionTimeoutError,
)

from ingot_pymongo import MongoDbProject
from ingot_pymongo.mongodb import MongoDbUnit
from ingot_pymongo.mongodb.clients import (
    BaseMongoDbClient,
    DefaultMongoDbClient,
    MongoDbClientsUnit,
)
from ingot_pymongo.settings import MongoDbSettingsUnit
from ingot_pymongo.settings.configs import MongoDbConfigs

SECRET = "p@ss:w/rd"


class ReportsConfigs(MongoDbConfigs):
    MONGODB_REPORTS_HOST = StrConfig("reports.example")
    MONGODB_REPORTS_PASSWORD = SecureStrConfig(SECRET)


class ReportsMongoDbClient(BaseMongoDbClient):
    project: "ReportsProject"

    @t.override
    def _get_host(self) -> str:
        return self.project.settings.configs.MONGODB_REPORTS_HOST

    @t.override
    def _get_port(self) -> int:
        return 27018

    @t.override
    def _get_user(self) -> str:
        return "reader"

    @t.override
    def _get_password(self) -> str:
        return self.project.settings.configs.MONGODB_REPORTS_PASSWORD

    @t.override
    def _get_server_selection_timeout(self) -> float:
        return 0.5

    @t.override
    def _is_ping_on_start(self) -> bool:
        return False

    @t.override
    def _get_options(self) -> dict[str, t.Any]:
        return {"authSource": "reports", "tls": True}


class ReportsClientsUnit(MongoDbClientsUnit):
    reports = Slot(ReportsMongoDbClient)


class ReportsMongoDbUnit(MongoDbUnit):
    clients = Slot(ReportsClientsUnit)


class ReportsSettingsUnit(MongoDbSettingsUnit):
    configs = Slot(ReportsConfigs)


class ReportsProject(MongoDbProject):
    """An application with a client of its own next to the default one."""

    settings = Slot(ReportsSettingsUnit)
    mongodb = Slot(ReportsMongoDbUnit)


class ClientTestCase(ProjectTestCase):
    project = ProjectFixture(
        ReportsProject, configs={"MONGODB_DEFAULT_IS_PING_ON_START": "off"}
    )

    @t.override
    async def asyncSetUp(self) -> None:
        await super().asyncSetUp()
        self.created: list[AsyncMongoClient[dict[str, t.Any]]] = []

        def create(**options: t.Any) -> AsyncMongoClient[dict[str, t.Any]]:
            # the shutdown waits for a start: a wait too long would hang the tests
            wait = min(options.pop("serverSelectionTimeoutMS"), 1000)
            client = AsyncMongoClient[dict[str, t.Any]](
                serverSelectionTimeoutMS=wait, **options
            )
            self.created.append(client)
            return client

        # the driver as it is, with what it is given
        self.driver = self.enterContext(
            mock.patch(
                "ingot_pymongo.mongodb.clients.base.AsyncMongoClient",
                side_effect=create,
            )
        )

    async def create_client(self, **configs: str) -> DefaultMongoDbClient:
        """The default client on a port nobody listens on, not started yet."""
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        project = await ProjectFixture(
            MongoDbProject,
            configs={
                "MONGODB_DEFAULT_HOST": "127.0.0.1",
                "MONGODB_DEFAULT_PORT": str(port),
                "MONGODB_DEFAULT_SERVER_SELECTION_TIMEOUT": "0.1",
                **configs,
            },
        ).create(self)
        return project.mongodb.clients.default

    async def test_the_driver_is_given_the_configs(self) -> None:
        mongodb = await self.create_client(
            MONGODB_DEFAULT_HOST="db.example",
            MONGODB_DEFAULT_PORT="27099",
            MONGODB_DEFAULT_USER="bee",
            MONGODB_DEFAULT_PASSWORD=SECRET,
            MONGODB_DEFAULT_IS_PING_ON_START="off",
        )
        with self.assertLogs("ingot_pymongo", "INFO") as logs:
            await mongodb
        self.driver.assert_called_once_with(
            host="db.example",
            port=27099,
            username="bee",
            password=SECRET,
            serverSelectionTimeoutMS=100.0,
        )
        self.assertEqual(
            logs.records[0].getMessage(),
            "<DefaultMongoDbClient db.example:27099>: "
            "to connect at the first query as bee",
        )

    async def test_without_a_user_there_is_no_authentication(self) -> None:
        mongodb = await self.create_client(
            MONGODB_DEFAULT_PASSWORD=SECRET, MONGODB_DEFAULT_IS_PING_ON_START="off"
        )
        with self.assertLogs("ingot_pymongo", "INFO") as logs:
            await mongodb
        given = self.driver.call_args.kwargs
        self.assertEqual((given["username"], given["password"]), (None, None))
        self.assertTrue(logs.output[0].endswith(": to connect at the first query"))

    async def test_another_client_stands_next_to_the_default_one(self) -> None:
        reports = await self.project.mongodb.clients.reports
        self.driver.assert_called_once_with(
            host="reports.example",
            port=27018,
            username="reader",
            password=SECRET,
            serverSelectionTimeoutMS=500.0,
            authSource="reports",
            tls=True,
        )
        default = await self.project.mongodb.clients.default
        self.assertIsNot(default.client, reports.client)

    async def test_an_unreachable_server_fails_the_start(self) -> None:
        mongodb = await self.create_client(
            MONGODB_DEFAULT_USER="bee", MONGODB_DEFAULT_PASSWORD=SECRET
        )
        with self.assertRaises(ServerSelectionTimeoutError) as caught:
            await mongodb
        self.assertNotIn(SECRET, str(caught.exception))
        # the client that failed is closed, not left to its monitor
        with self.assertRaises(InvalidOperation):
            await self.created[0].admin.command("ping")

    async def test_a_user_without_a_password_fails_the_start(self) -> None:
        mongodb = await self.create_client(MONGODB_DEFAULT_USER="app")
        with self.assertRaisesRegex(ConfigurationError, "A password is required"):
            await mongodb

    async def test_a_host_holding_credentials_is_refused_untold(self) -> None:
        for host in ("mongodb://app:s3cret@db.example/", "app:s3cret@db.example"):
            with self.subTest(host):
                mongodb = await self.create_client(MONGODB_DEFAULT_HOST=host)
                with self.assertRaises(UserError) as caught:
                    await mongodb
                self.assertIn("mongodb.clients.default: ", str(caught.exception))
                self.assertNotIn("s3cret", f"{caught.exception} {mongodb!r}")
        self.assertEqual(self.created, [])

    async def test_a_start_cancelled_closes_the_client(self) -> None:
        mongodb = await self.create_client(MONGODB_DEFAULT_SERVER_SELECTION_TIMEOUT="5")
        # the task of the start, as the end of the event loop cancels it
        start = asyncio.create_task(mongodb._configure())
        await asyncio.sleep(0.1)
        start.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await asyncio.wait_for(start, 5)
        with self.assertRaises(InvalidOperation):
            await self.created[0].admin.command("ping")

    async def test_without_the_ping_the_first_query_fails(self) -> None:
        mongodb = await (
            await self.create_client(MONGODB_DEFAULT_IS_PING_ON_START="off")
        )
        with self.assertRaises(ServerSelectionTimeoutError):
            await mongodb.get_database("shop").orders.find_one()

    async def test_the_shutdown_closes_the_client(self) -> None:
        mongodb = await self.project.mongodb.clients.default
        with self.assertLogs("ingot_pymongo", "INFO") as logs:
            await self.project._do_shut_down()
        with self.assertRaises(InvalidOperation):
            await mongodb.client.admin.command("ping")
        self.assertEqual(
            logs.records[0].getMessage(),
            "<DefaultMongoDbClient localhost:27017>: closed",
        )
