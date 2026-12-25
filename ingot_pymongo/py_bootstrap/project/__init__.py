"""A project that runs MongoDB: the settings, the logging, the MongoDB unit
and the project of an application or a package, over `ingots/project`."""

__all__ = ("DESCRIPTION", "INCLUDES", "NEXT_STEPS", "Params")

from py_bootstrap import params

DESCRIPTION = (
    "A project that works with MongoDB over PyMongo: its settings, logging and "
    "MongoDB units, the project, an entry point and a test; with no name, a "
    "flat application"
)

INCLUDES = ["ingots/project"]

NEXT_STEPS = """
The project reaches MongoDB by its default client, the component
`mongodb.clients.default`, on the configs `MONGODB_DEFAULT_HOST` (localhost),
`MONGODB_DEFAULT_PORT` (27017), `MONGODB_DEFAULT_USER` and
`MONGODB_DEFAULT_PASSWORD` (empty: no authentication) of the environment,
with the prefix of the project (`APP_` of a flat application, `INGOT_` of a
package), and pings the server on start (`MONGODB_DEFAULT_IS_PING_ON_START`).
`settings list` shows them all. The extras of PyMongo (`ingot-pymongo[aws]`,
`[zstd]` and the like) are yours to install.

The client is a component: the commands below start the project, and
`components run-forever --component mongodb.clients.default` keeps it
connected. Another client is a subclass of `BaseMongoDbClient` with configs of
its own, in a slot of `@CLASS_NAME@MongoDbClientsUnit`.
"""


class Params(params.Params):
    """Everything comes from `ingots/project`."""
