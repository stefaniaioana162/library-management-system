import logging
from logging import Logger


logging.basicConfig(
    filename="library_app.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger: Logger = logging.getLogger("library_app")
