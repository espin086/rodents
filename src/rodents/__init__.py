"""rodents keeps a computer awake with human-looking mouse moves and tab switches.

The package root is the public Python API. Everything in ``__all__`` is supported;
the CLI, HTTP, MCP and terminal UI adapters call these names and nothing deeper.

    import rodents
    rodents.configure(delay_mean=10, working_hours_only=False)
    rodents.start()
    print(rodents.status().summary)
    rodents.stop()
"""

from rodents.__about__ import __version__
from rodents.core.config import Config
from rodents.core.schedule import Status
from rodents.data.desktop import DesktopError
from rodents.service import configure, start, status, stop, toggle

__all__ = [
    "Config",
    "DesktopError",
    "Status",
    "__version__",
    "configure",
    "start",
    "status",
    "stop",
    "toggle",
]
