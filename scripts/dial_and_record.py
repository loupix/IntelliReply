import sys
from pathlib import Path
from datetime import datetime

# Support exécution directe depuis scripts/ en ajoutant la racine au sys.path
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.modem.driver import ModemDriver
from core.modem.voice import VoiceModem


def main(port: str, number: str, seconds: int) -> int:
    md = ModemDriver(port=port)
    md.open()
    try:
        md.dial(number)
        if not md.wait_for_connect(timeout_s=45):
            print("Echec connexion (occupé ou pas de tonalité)")
            return 2
        # Connexion établie: seulement maintenant activer le mode voix et enregistrer
        vm = VoiceModem(port=port)
        vm.open()
        try:
            out = f"messages/out_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.wav"
            vm.record_to_wav(seconds=seconds, wav_path=out)
            print(f"Appel sortant enregistré: {out}")
        finally:
            vm.close()
    finally:
        md.hangup()
        md.close()
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python scripts/dial_and_record.py <PORT> <NUMERO> <SECONDES>")
        raise SystemExit(1)
    raise SystemExit(main(sys.argv[1], sys.argv[2], int(sys.argv[3])))

