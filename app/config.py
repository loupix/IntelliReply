import os


DEFAULT_MODEM_PORT = "/dev/ttyACM0"
DEFAULT_MODEM_BAUD = 57600
DEFAULT_DIAL_APPEND_SEMICOLON = False
DEFAULT_DIAL_PREFIX = "ATDT"
DEFAULT_RESULT_CODE_PROFILE = "ATX4"


def get_modem_port() -> str:
    return os.getenv("MODEM_PORT", DEFAULT_MODEM_PORT)


def get_modem_baud() -> int:
    try:
        return int(os.getenv("MODEM_BAUD", str(DEFAULT_MODEM_BAUD)))
    except ValueError:
        return DEFAULT_MODEM_BAUD


def get_dial_append_semicolon() -> bool:
    val = os.getenv("DIAL_APPEND_SEMICOLON", str(int(DEFAULT_DIAL_APPEND_SEMICOLON)))
    return val in {"1", "true", "True"}


def get_dial_prefix() -> str:
    return os.getenv("DIAL_PREFIX", DEFAULT_DIAL_PREFIX)


def get_result_code_profile() -> str:
    return os.getenv("RESULT_CODE_PROFILE", DEFAULT_RESULT_CODE_PROFILE)

