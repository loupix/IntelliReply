import re
import time
from dataclasses import dataclass
from typing import Optional

import serial


R_DATE = re.compile(r"^DATE *= *(?P<date>\d{4})$")
R_TIME = re.compile(r"^TIME *= *(?P<time>\d{4})$")
R_NUM = re.compile(r"^(NMBR|CID) *= *(?P<number>[0-9*#]+)$")
R_NAME = re.compile(r"^NAME *= *(?P<name>.*)$")


@dataclass
class CallerId:
    date: Optional[str] = None
    time: Optional[str] = None
    number: Optional[str] = None
    name: Optional[str] = None


class ModemEventDetector:
    def __init__(self, port: str, baudrate: int = 57600, timeout_s: float = 1.0) -> None:
        self.port = port
        self.baudrate = baudrate
        self.timeout_s = timeout_s
        self._ser: Optional[serial.Serial] = None

    def __enter__(self):
        self._ser = serial.Serial(self.port, self.baudrate, timeout=self.timeout_s)
        return self

    def __exit__(self, exc_type, exc, tb):
        if self._ser and self._ser.is_open:
            self._ser.close()

    def listen(self):
        caller = CallerId()
        while True:
            raw = self._ser.readline() if self._ser else b""
            if not raw:
                time.sleep(0.05)
                continue
            line = raw.decode("ascii", errors="ignore").strip()
            if not line:
                continue

            if line == "RING":
                caller = CallerId()
                yield {"type": "ring", "caller": caller}
                continue

            if line == "VCON":
                yield {"type": "line_connected"}
                continue
            if line == "NO CARRIER":
                yield {"type": "line_disconnected"}
                continue
            if line == "BUSY":
                yield {"type": "busy"}
                continue
            if line == "NO DIALTONE":
                yield {"type": "no_dialtone"}
                continue

            if m := R_DATE.match(line):
                caller.date = m.group("date")
            elif m := R_TIME.match(line):
                caller.time = m.group("time")
            elif m := R_NUM.match(line):
                caller.number = m.group("number")
            elif m := R_NAME.match(line):
                caller.name = m.group("name")
            else:
                # Autres lignes AT/OK/infos
                pass

            # Dès que l'on a au moins le numéro, on peut notifier un CID partiel
            if caller.number:
                yield {"type": "cid", "caller": caller}

