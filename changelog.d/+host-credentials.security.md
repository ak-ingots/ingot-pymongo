**Breaking:** a `MONGODB_DEFAULT_HOST` with a user and a password in it,
`mongodb://app:secret@db.example`, fails the start: the logs told it whole. Give
them in `MONGODB_DEFAULT_USER` and `MONGODB_DEFAULT_PASSWORD`; a URI without
them is taken as before.
