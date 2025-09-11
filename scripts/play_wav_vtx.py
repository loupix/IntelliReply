import sys
import wave

from core.modem.voice import VoiceModem


def main(port: str, wav_path: str) -> int:
    with wave.open(wav_path, "rb") as wf:
        if wf.getnchannels() != 1 or wf.getsampwidth() != 1 or wf.getframerate() != 8000:
            print("WAV attendu: mono, 8-bit, 8kHz")
            return 2
        data = wf.readframes(wf.getnframes())

    vm = VoiceModem(port=port)
    vm.open()
    try:
        vm.play_pcm_u8(data)
    finally:
        vm.close()
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python scripts/play_wav_vtx.py <PORT> <FICHIER.WAV>")
        raise SystemExit(1)
    raise SystemExit(main(sys.argv[1], sys.argv[2]))

