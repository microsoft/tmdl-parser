import logging
import sys


class ColorFormatter(logging.Formatter):
    COLOR_CODES = {
        logging.INFO: "\033[94m",      # Blue
        logging.ERROR: "\033[91m",     # Red
        logging.WARNING: "\033[93m",   # Yellow
        logging.DEBUG: "\033[92m",     # Green
        logging.CRITICAL: "\033[95m",  # Magenta
    }
    RESET = "\033[0m"

    def format(self, record):
        color = self.COLOR_CODES.get(record.levelno, self.RESET)
        message = super().format(record)
        return f"{color}{message}{self.RESET}"


def setup_logging():
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(ColorFormatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(funcName)s | %(message)s"
    ))

    file_handler = logging.FileHandler("app.log")
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(funcName)s | %(message)s"
    ))

    logging.basicConfig(
        level=logging.INFO,
        handlers=[console_handler, file_handler],
    )