import contextlib
import io
import os
import typing as t
import unittest
from unittest import mock

from ingots.defaults.cli import CommandRunner

import ingot_pymongo
from ingot_pymongo.__main__ import main


class ProjectTestCase(unittest.TestCase):
    @t.override
    def setUp(self) -> None:
        self.enterContext(mock.patch.dict(os.environ, clear=True))
        # the logging is not under test: keep the handlers of the test run
        self.enterContext(mock.patch("logging.config.dictConfig"))

    def run_project(self, *argv: str) -> str:
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = CommandRunner(
                ingot_pymongo.MongoDbProject,
                ["--config", "IS_PRINT_CONFIGS=off", *argv],
            ).run()
        self.assertEqual(code, 0)
        return out.getvalue()

    def test_the_configs_of_the_addon_are_read(self) -> None:
        os.environ["INGOT_MONGODB_LOGGING_LEVEL"] = "debug"
        os.environ["INGOT_MONGODB_DEFAULT_PASSWORD"] = "s3cret"
        out = self.run_project("settings", "list")
        self.assertIn("MONGODB_LOGGING_LEVEL = DEBUG\n", out)
        self.assertIn("MONGODB_DEFAULT_PASSWORD = ***\n", out)

    def test_the_logging_has_the_logger_of_the_addon(self) -> None:
        out = self.run_project(
            "--config", "MONGODB_LOGGING_LEVEL=warning", "logging", "info"
        )
        self.assertIn(
            "        ingot_pymongo:\n"
            "            level: 30\n"
            "            handlers: ['default']\n"
            "            propagate: False\n",
            out,
        )
        # beside the loggers of the defaults
        self.assertIn("        ingots:\n            level: 20\n", out)

    def test_the_client_is_a_component_shut_down_after_the_servers(self) -> None:
        self.assertIn(
            "mongodb.clients.default: DefaultMongoDbClient, shutdown order 8\n",
            self.run_project("components", "list"),
        )

    def test_the_addon_runs_on_its_own(self) -> None:
        os.environ["INGOT_IS_PRINT_CONFIGS"] = "off"
        with (
            mock.patch("sys.argv", ["ingot_pymongo", "logging", "info"]),
            contextlib.redirect_stdout(io.StringIO()) as out,
            self.assertRaises(SystemExit) as exit,
        ):
            main()
        self.assertEqual(exit.exception.code, 0)
        self.assertIn("ingot_pymongo:", out.getvalue())
