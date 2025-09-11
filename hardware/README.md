# Matériel – Modem 56K US Robotics 5637

Document adapté de la section matérielle de `emxsys/callattendant` et ciblé pour Windows (COM) et Linux (tty) avec le modem US Robotics 5637 (chipset Conexant).

Référence d'origine: https://github.com/emxsys/callattendant/tree/master/callattendant/hardware

## Exigences matérielles
- Raspberry Pi 3B+ ou mieux (ou PC x86_64 sous Windows/Linux)
- Modem USB 56K: US Robotics USR5637 (Conexant)
- Câblage vers la ligne téléphonique analogique (RJ-11)

## Détection du modem
- Windows: le modem apparaît comme un port série `COMx` (souvent `COM3`, `COM4`, ...)
- Linux: le modem apparaît souvent en `ttyACM0` ou `ttyUSB0` (ex: `/dev/ttyACM0`)

Utilisez le script d'exploration pour lister et tester les ports:
- Windows PowerShell: `conda activate intellireply`
- `python scripts/probe_modem.py`

Le script:
- Liste les ports série disponibles
- Envoie `AT` puis la séquence d'initialisation (désactivation echo, Caller ID, etc.)
- Tente `ATI` pour récupérer des infos modem

## Paramètres série recommandés
- Baudrate: `57600`
- Data bits: `8`
- Parité: `None`
- Stop bits: `1`
- Flow control: matériel (AT `&K3`)

## Commandes AT utiles (USR5637 / Conexant)
- `ATZ` – Reset
- `ATE0` – Echo OFF
- `AT+VCID=1` – Active l'identification de l'appelant (Caller ID)
- `ATM0` – Haut-parleur OFF
- `ATA` – Répondre
- `ATH` – Raccrocher
- `AT&F` – Valeurs d'usine
- `AT&K3` – Flow control matériel

Voir l'implémentation: `core/modem/at_commands.py`.

### Voix et DTMF
- `AT+FCLASS=8` – Mode voix
- `AT+VLS=1` – Sélection ligne (valeur selon modem)
- `AT+VSM=128,8000` – PCM 8-bit unsigned, 8 kHz (à ajuster selon firmware)
- `AT+VTX` – Transmission voix (émettre des octets PCM)
- `AT+VRX` – Réception voix
- `AT+VTS=<tone>` – Émettre DTMF (`0-9`, `*`, `#`, `A-D`)

Voir: `core/modem/voice.py`.

## Caller ID – Formats observés (Conexant)
En sonnerie, le modem émet:
- `RING`
- Puis des lignes d'identification, par exemple:
  - `DATE = 0910`
  - `TIME = 2201`
  - `NMBR = 0123456789`
  - `NAME = UNKNOWN`

Le détecteur (`core/modem/detector.py`) agrège ces lignes pour fournir un événement complet (ring + caller id).

## Procédure de test rapide
1. Brancher le USR5637 au PC/RPi et à la ligne analogique (RJ-11).
2. Windows PowerShell: `conda activate intellireply`
3. `pip install -r requirements.txt`
4. `python scripts/probe_modem.py`
5. Vérifier que `AT` retourne `OK` et que la séquence d'init passe sans erreur.
6. Déclencher un appel entrant et observer `RING` et les champs `NMBR/NAME`.

## Add-ons matériels pour RPi
- **LEDs statut** via GPIO (activité modem, enregistrement, blocage). Utiliser une résistance série (220–470 Ω) et pins GPIO en sortie.
- **Relais de coupure de ligne** (optionnel) pour isoler physiquement la ligne lors des blocages; piloter un relais 5V via transistor + diode de roue libre.
- **Protection ligne**: prévoir protection surtension/transitoires (ex: MOV, fusible télécom) si environnement bruité.

## Conseils
- Sous Linux, vérifier les permissions sur `/dev/tty*` (ajouter l'utilisateur au groupe `dialout`).
- Si l'identification ne remonte pas, revalider `AT+VCID=1` après `ATZ`.
- Certains opérateurs ne transmettent pas toujours le nom; s'appuyer sur le numéro (`NMBR`).

---
Inspiré de: https://github.com/emxsys/callattendant/