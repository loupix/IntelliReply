import sys
from pathlib import Path
from datetime import datetime

# Support exécution directe depuis scripts/ en ajoutant la racine au sys.path
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.modem.voice import VoiceModem
from core.modem.driver import ModemDriver


def main(port: str, seconds: int) -> int:
    md = ModemDriver(port=port)
    md.open()
    vm = VoiceModem(port=port)
    vm.open()
    try:
        md.answer()
        out = f"messages/in_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.wav"
        vm.record_to_wav(seconds=seconds, wav_path=out)
        print(f"Message enregistré: {out}")
    finally:
        md.hangup()
        vm.close()
        md.close()
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python scripts/answer_and_record.py <PORT> <SECONDES>")
        raise SystemExit(1)
    raise SystemExit(main(sys.argv[1], int(sys.argv[2])))

