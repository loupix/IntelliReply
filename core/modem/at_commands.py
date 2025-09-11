# Constantes AT pour modem US Robotics 5637 (Conexant)

RESET = "ATZ"
ECHO_OFF = "ATE0"
CALLER_ID_ON = "AT+VCID=1"
SPEAKER_OFF = "ATM0"
ANSWER = "ATA"
HANGUP = "ATH"
FACTORY_DEFAULTS = "AT&F"
FLOW_CONTROL_HARDWARE = "AT&K3"
INIT_SEQUENCE = [FACTORY_DEFAULTS, ECHO_OFF, SPEAKER_OFF, CALLER_ID_ON, FLOW_CONTROL_HARDWARE]

# Mode voix (fax/voice class)
VOICE_CLASS = "AT+FCLASS=8"
# Sélection de la source/ligne (0: téléphone, 1: ligne, 2: speakerphone selon modem)
VOICE_LINE_SELECT_LINE = "AT+VLS=1"
# Format audio: 8kHz, 8-bit, unsigned PCM (ex: 128,0 sur certains Conexant)
# La valeur exacte dépend du firmware; ajuster si nécessaire
VOICE_CODEC_PCM8K = "AT+VSM=128,8000"
# Transmission voix (TX) / Réception (RX)
VOICE_TX_START = "AT+VTX"
VOICE_RX_START = "AT+VRX"
VOICE_STOP = "<DLE>!"  # séquence d'arrêt pendant TX/RX (DLE 0x10)
# DTMF: émission
VOICE_SEND_DTMF = "AT+VTS="  # suivre d'un chiffre 0-9,*,#,A-D

# Volumes / gains (peuvent varier selon firmware)
VOICE_GAIN_RX = "AT+VGR="  # 0-255 sur certains, 0-15 sur d'autres
VOICE_GAIN_TX = "AT+VGT="  # idem

# Établissement d'appel (outgoing)
RESULT_CODES_X3 = "ATX3"  # ignorer tonalité d'invitation (NO DIALTONE), détecter BUSY
SPEAKER_ON_MEDIUM = "ATM1L3"  # haut-parleur ON, volume moyen pour debug
TONE_DIAL_PREFIX = "ATDT"  # composition DTMF

