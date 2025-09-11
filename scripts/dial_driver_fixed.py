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
        # Composition
        md.dial(number)
        
        # Attente avec lecture série directe (comme le script manuel qui marche)
        print("[DEBUG] Attente connexion...")
        deadline = time.time() + 45
        buffer = ""
        connected = False
        while time.time() < deadline:
            # Accéder directement au port série du driver
            chunk = md.serial.read(md.serial.in_waiting or 1)
            if chunk:
                text = chunk.decode('ascii', 'ignore')
                buffer += text
                if text.strip():
                    print(f"[MODEM] {repr(text)}")
                if "CONNECT" in buffer or "VCON" in buffer or "OK" in buffer:
                    print("[SUCCESS] Connexion détectée!")
                    connected = True
                    break
                if "BUSY" in buffer or "NO DIALTONE" in buffer:
                    print("[FAIL] Occupé ou pas de tonalité")
                    return 2
            else:
                time.sleep(0.05)
        
        if not connected:
            print(f"[FAIL] Timeout. Buffer: {repr(buffer)}")
            return 2
            
        print(f"Connecté. Communication en cours ({hold_seconds}s)...")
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
        print("Usage: python scripts/dial_driver_fixed.py <PORT> <NUMERO> <SECONDES>")
        raise SystemExit(1)
    raise SystemExit(main(sys.argv[1], sys.argv[2], int(sys.argv[3])))