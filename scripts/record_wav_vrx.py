import sys

from core.modem.voice import VoiceModem


def main(port: str, seconds: int, wav_out: str) -> int:
    vm = VoiceModem(port=port)
    vm.open()
    try:
        vm.record_to_wav(seconds=seconds, wav_path=wav_out)
        print(f"Enregistré: {wav_out}")
    finally:
        vm.close()
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python scripts/record_wav_vrx.py <PORT> <SECONDES> <OUT.WAV>")
        raise SystemExit(1)
    raise SystemExit(main(sys.argv[1], int(sys.argv[2]), sys.argv[3]))

