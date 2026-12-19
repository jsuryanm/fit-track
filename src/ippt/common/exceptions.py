"""Every error this package raises on purpose is an IpptError."""


class IpptError(Exception):
    """Base class for all ippt errors."""


class ConfigError(IpptError):
    """A config file is missing, malformed, or has an invalid value."""


class ModelError(IpptError):
    """A model file can't be loaded or returns output of the wrong shape."""


class DataError(IpptError):
    """A dataset file is missing or doesn't match the expected format."""


class AuthError(IpptError):
    """A request's token is missing, expired, or not for this app."""
