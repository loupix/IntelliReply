import os
import sys
import time
from pathlib import Path
from typing import Optional

import serial
from serial.tools import list_ports

# Support exécution directe depuis scripts/ en ajoutant la racine au sys.path
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.modem import at_commands as AT


def _read_until_silent(ser: serial.Serial, max_wait_s: float = 2.0) -> str:
    start = time.time()
    buf = []
    while time.time() - start < max_wait_s:
        chunk = ser.read(ser.in_waiting or 1)
        if chunk:
            buf.append(chunk)
            start = time.time()
        else:
            time.sleep(0.05)
    return b"".join(buf).decode("ascii", errors="ignore")


def try_port(port: str, baudrate: int = 57600, timeout_s: float = 1.0) -> bool:
    try:
        with serial.Serial(port, baudrate, timeout=timeout_s) as ser:
            print(f"[TEST] Port {port} @ {baudrate}...")
            def send(cmd: str) -> str:
                ser.reset_input_buffer()
                ser.reset_output_buffer()
                ser.write((cmd + "\r").encode("ascii"))
                ser.flush()
                time.sleep(0.2)
                return _read_until_silent(ser, max_wait_s=2.0)

            out = send("AT")
            print(f"[AT] Réponse: {out.strip()!r}")
            for cmd in AT.INIT_SEQUENCE:
                send(cmd)
            info = send("ATI")
            print(f"[OK] {port} – ATI: {info.strip()[:200]}")
            return True
    except Exception as exc:
        print(f"[KO] {port}: {exc}")
        return False


def main(target: Optional[str] = None) -> int:
    ports = [p.device for p in list_ports.comports()]
    env_target = os.environ.get("MODEM_PORT")
    if env_target and not target:
        target = env_target
    if target:
        ports = [target]
    print(f"Ports détectés: {ports if ports else 'aucun'}")
    if not ports:
        print("Aucun port série détecté. Branchez le modem et réessayez.")
        return 1
    ok_any = False
    for p in ports:
        if try_port(p):
            ok_any = True
    return 0 if ok_any else 2


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else None
    raise SystemExit(main(target))

