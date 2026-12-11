"""RobRun 1.1.0.5 offsets supplied with the original project.

IMPORTANT: These values have not been verified against the actual game binary.
The project deliberately keeps all build-specific values in this file.
"""
GAME_BUILD = "RobRun 1.1.0.5"
PROCESS_NAME = "ROB RUN.exe"
POINTER_SIZE = 4  # Original offsets/pointer reads are 32-bit; verify against target build.

PLAYER_BASE = 0x00B2A4E8
PLAYER_COUNT = 0x00B2A4EC
PLAYER_STRUCT_SIZE = 0x54
CAMERA_MATRIX = 0x00B2A4F0

PLAYER_NAME = 0x28
PLAYER_POS_X = 0x14
PLAYER_POS_Y = 0x18
PLAYER_POS_Z = 0x1C
PLAYER_HEALTH = 0x30
PLAYER_TEAM = 0x34
PLAYER_IS_ALIVE = 0x38
PLAYER_WEAPON = 0x3C
PLAYER_SCORE = 0x40

MAX_PLAYERS = 128
MAX_NAME_LENGTH = 32
