import sys
import time
from pathlib import Path

# Support exécution directe depuis scripts/
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.modem.driver import ModemDriver


def main(port: str, number: str, hold_seconds: int) -> int:
    md = ModemDriver(port=port)
    md.open()
    try:
        md.dial(number)
        if not md.wait_for_connect(timeout_s=45):
            print("Echec connexion (occupé ou pas de tonalité)")
            return 2
        print("Connecté. Communication en cours...")
        end = time.time() + hold_seconds
        while time.time() < end:
            time.sleep(0.5)
        print("Fin de l'appel (raccrochage).")
    finally:
        md.hangup()
        md.close()
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python scripts/dial_simple.py <PORT> <NUMERO> <SECONDES>")
        raise SystemExit(1)
    raise SystemExit(main(sys.argv[1], sys.argv[2], int(sys.argv[3])))

