import sys
import time
from pathlib import Path

# Support exécution directe depuis scripts/
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import serial


def main(port: str, number: str) -> int:
    s = serial.Serial(port, 57600, timeout=1)
    try:
        print(f"[TEST] Ouverture {port}...")
        time.sleep(0.2)
        
        print("[TEST] ATX4...")
        s.write(b'ATX4\r')
        time.sleep(0.2)
        resp = s.read_all().decode('ascii', 'ignore')
        print(f"[RESP] {repr(resp)}")
        
        print(f"[TEST] ATDT{number};...")
        s.write(f'ATDT{number};\r'.encode('ascii'))
        
        print("[TEST] Attente réponse (30s)...")
        deadline = time.time() + 30
        buffer = ""
        while time.time() < deadline:
            chunk = s.read(s.in_waiting or 1)
            if chunk:
                text = chunk.decode('ascii', 'ignore')
                buffer += text
                if text.strip():
                    print(f"[MODEM] {repr(text)}")
                if "CONNECT" in buffer or "VCON" in buffer or "OK" in buffer:
                    print("[SUCCESS] Connexion détectée!")
                    break
                if "BUSY" in buffer or "NO DIALTONE" in buffer:
                    print("[FAIL] Occupé ou pas de tonalité")
                    break
            else:
                time.sleep(0.05)
        
        print(f"[FINAL] Buffer complet: {repr(buffer)}")
        
    finally:
        s.close()
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python scripts/test_dial_debug.py <PORT> <NUMERO>")
        raise SystemExit(1)
    raise SystemExit(main(sys.argv[1], sys.argv[2]))