import time
from typing import Optional

import serial

from core.modem import at_commands as AT
from app.config import get_modem_port, get_modem_baud


class VoiceModem:
    def __init__(self, port: Optional[str] = None, baudrate: Optional[int] = None, timeout_s: float = 1.0) -> None:
        self.port = port or get_modem_port()
        self.baudrate = baudrate or get_modem_baud()
        self.timeout_s = timeout_s
        self.ser: Optional[serial.Serial] = None

    def open(self) -> None:
        self.ser = serial.Serial(self.port, self.baudrate, timeout=self.timeout_s)
        time.sleep(0.2)
        self._send("AT")
        for cmd in AT.INIT_SEQUENCE:
            self._send(cmd)
        # Passer en mode voix et sélectionner la ligne
        self._send(AT.VOICE_CLASS)
        self._send(AT.VOICE_LINE_SELECT_LINE)
        self._send(AT.VOICE_CODEC_PCM8K)

    def close(self) -> None:
        if self.ser and self.ser.is_open:
            self.ser.close()

    def _send(self, command: str) -> str:
        if not self.ser:
            raise RuntimeError("Modem non ouvert")
        self.ser.reset_input_buffer()
        self.ser.reset_output_buffer()
        self.ser.write((command + "\r").encode("ascii"))
        self.ser.flush()
        time.sleep(0.15)
        return self._read_all()

    def _read_all(self) -> str:
        if not self.ser:
            return ""
        time.sleep(0.2)
        data = self.ser.read_all().decode("ascii", errors="ignore")
        return data

    def start_tx(self) -> None:
        # Entrer en mode transmission voix
        self._send(AT.VOICE_TX_START)

    def stop_tx(self) -> None:
        # Envoyer la séquence d'arrêt DLE !
        if not self.ser:
            return
        self.ser.write(bytes([0x10]))  # DLE
        self.ser.write(b"!")
        self.ser.flush()

    def start_rx(self) -> None:
        self._send(AT.VOICE_RX_START)

    def play_pcm_u8(self, data: bytes, chunk_size: int = 512) -> None:
        if not self.ser:
            raise RuntimeError("Modem non ouvert")
        self.start_tx()
        try:
            for i in range(0, len(data), chunk_size):
                self.ser.write(data[i:i+chunk_size])
                self.ser.flush()
                # petite pause pour éviter les overflows
                time.sleep(0.01)
        finally:
            self.stop_tx()

    def send_dtmf(self, tone: str) -> None:
        # tone: '0'-'9', '*', '#', 'A'-'D'
        self._send(AT.VOICE_SEND_DTMF + tone)

    def set_rx_gain(self, value: int) -> None:
        self._send(f"{AT.VOICE_GAIN_RX}{value}")

    def set_tx_gain(self, value: int) -> None:
        self._send(f"{AT.VOICE_GAIN_TX}{value}")

    def record_to_wav(self, seconds: int, wav_path: str) -> None:
        import wave

        if not self.ser:
            raise RuntimeError("Modem non ouvert")
        self.start_rx()
        # Lire des octets pendant 'seconds' (~8kHz 8-bit u-law/pcm)
        frames: list[bytes] = []
        start = time.time()
        try:
            while time.time() - start < seconds:
                chunk = self.ser.read(512)
                if chunk:
                    frames.append(chunk)
        finally:
            # Tenter d'arrêter la RX (certains firmwares quittent à la fermeture du port)
            try:
                self.stop_tx()
            except Exception:
                pass

        data = b"".join(frames)
        with wave.open(wav_path, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(1)  # 8-bit unsigned PCM
            wf.setframerate(8000)
            wf.writeframesraw(data)

