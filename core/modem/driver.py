import time
from typing import Optional

import serial

from core.modem import at_commands as AT
from app.config import (
    get_modem_port,
    get_modem_baud,
    get_dial_append_semicolon,
    get_dial_prefix,
    get_result_code_profile,
)


class ModemDriver:
    def __init__(self, port: Optional[str] = None, baudrate: Optional[int] = None, timeout_s: float = 1.0) -> None:
        self.port_name = port or get_modem_port()
        self.baudrate = baudrate or get_modem_baud()
        self.timeout_s = timeout_s
        self.serial: Optional[serial.Serial] = None

    def open(self) -> None:
        self.serial = serial.Serial(self.port_name, self.baudrate, timeout=self.timeout_s)
        time.sleep(0.2)
        self._initialize_modem()

    def close(self) -> None:
        if self.serial and self.serial.is_open:
            self.serial.close()

    def _send(self, command: str) -> str:
        if not self.serial or not self.serial.is_open:
            raise RuntimeError("Modem non ouvert")
        data = (command + "\r").encode("ascii")
        self.serial.write(data)
        self.serial.flush()
        return self._read_response()

    def _read_response(self) -> str:
        if not self.serial:
            return ""
        chunks = []
        start = time.time()
        while time.time() - start < 1.0:
            raw = self.serial.read(self.serial.in_waiting or 1)
            if raw:
                chunks.append(raw)
                start = time.time()  # prolonge tant qu'on reçoit
            else:
                time.sleep(0.05)
        return b"".join(chunks).decode("ascii", errors="ignore")

    def _initialize_modem(self) -> None:
        for cmd in AT.INIT_SEQUENCE:
            self._send(cmd)

    def answer(self) -> None:
        self._send(AT.ANSWER)

    def hangup(self) -> None:
        self._send(AT.HANGUP)

    def dial(self, number: str) -> None:
        # Préparer l'établissement: profil résultat (ATX4 par défaut)
        self._send(get_result_code_profile())
        # Optionnel: activer le speaker (souvent inaudible sur USR5637)
        # self._send(AT.SPEAKER_ON_MEDIUM)
        prefix = get_dial_prefix()
        append_sc = get_dial_append_semicolon()
        # N'envoyer QU'UNE seule commande de numérotation (comportement stable)
        # Assainir l'entrée avant numérotation
        if self.serial:
            self.serial.reset_input_buffer()
            self.serial.reset_output_buffer()
        self._send(f"{prefix}{number}{';' if append_sc else ''}")

    def wait_for_connect(self, timeout_s: float = 30.0) -> bool:
        # Attend les chaînes de connexion voix en lisant le flux brut
        if not self.serial:
            return False
        deadline = time.time() + timeout_s
        buffer = ""
        print("[DEBUG] Attente connexion...")
        while time.time() < deadline:
            # Lire exactement comme dans le script manuel qui marche
            chunk = self.serial.read(self.serial.in_waiting or 1)
            if chunk:
                text = chunk.decode("ascii", errors="ignore")
                buffer += text
                # Debug: afficher tout ce qui arrive
                if text.strip():
                    print(f"[MODEM] {repr(text)}")
                if "VCON" in buffer or "CONNECT VOICE" in buffer or "CONNECT" in buffer or "OK" in buffer:
                    print("[DEBUG] Connexion détectée!")
                    return True
                if "BUSY" in buffer or "NO DIALTONE" in buffer:
                    print("[DEBUG] Ligne occupée ou pas de tonalité")
                    return False
            else:
                time.sleep(0.05)
        print(f"[DEBUG] Timeout après {timeout_s}s. Buffer final: {repr(buffer)}")
        return False

