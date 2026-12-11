from __future__ import annotations

from offsets import (
    PLAYER_BASE, PLAYER_COUNT, PLAYER_STRUCT_SIZE, CAMERA_MATRIX,
    PLAYER_NAME, PLAYER_POS_X, PLAYER_POS_Y, PLAYER_POS_Z,
    PLAYER_HEALTH, PLAYER_TEAM, PLAYER_IS_ALIVE, PLAYER_WEAPON,
    MAX_PLAYERS, MAX_NAME_LENGTH,
)


FIELD_OFFSETS = {
    "name": PLAYER_NAME,
    "x": PLAYER_POS_X,
    "y": PLAYER_POS_Y,
    "z": PLAYER_POS_Z,
    "health": PLAYER_HEALTH,
    "team": PLAYER_TEAM,
    "alive": PLAYER_IS_ALIVE,
    "weapon": PLAYER_WEAPON,
}


class ESP:
    def __init__(self, memory):
        self.mem = memory
        self.enabled = True
        self.show_boxes = True
        self.show_names = True
        self.show_hp = True
        self.show_distance = False  # No local-player position offset was supplied.
        self.show_weapons = True
        self.show_teammates = True
        self.max_distance = 100
        self.box_color = (30, 230, 80)
        self.name_color = (245, 245, 245)
        self.hp_color = (40, 220, 80)
        self.last_error = ""

    def get_players(self):
        try:
            self.last_error = ""
            players = self.mem.read_players_raw(
                PLAYER_BASE, PLAYER_COUNT, PLAYER_STRUCT_SIZE,
                FIELD_OFFSETS, MAX_PLAYERS, MAX_NAME_LENGTH,
            )
            matrix = self.mem.read_matrix(CAMERA_MATRIX)
            if len(matrix) != 16 or not all(abs(v) < 1e8 for v in matrix):
                raise ValueError("Матрица камеры содержит некорректные значения")
            return players, matrix
        except Exception as exc:
            self.last_error = str(exc)
            return [], None

    @staticmethod
    def world_to_screen(pos, matrix, width, height):
        x, y, z = pos
        clip_x = matrix[0]*x + matrix[4]*y + matrix[8]*z + matrix[12]
        clip_y = matrix[1]*x + matrix[5]*y + matrix[9]*z + matrix[13]
        clip_w = matrix[3]*x + matrix[7]*y + matrix[11]*z + matrix[15]
        if clip_w <= 0.001:
            return None
        ndc_x, ndc_y = clip_x / clip_w, clip_y / clip_w
        if abs(ndc_x) > 1.5 or abs(ndc_y) > 1.5:
            return None
        return (width * (ndc_x + 1.0) / 2.0,
                height * (1.0 - ndc_y) / 2.0)

    def projected_players(self, width, height):
        players, matrix = self.get_players()
        if matrix is None:
            return []
        output = []
        for player in players:
            point = self.world_to_screen(
                (player["x"], player["y"], player["z"]), matrix, width, height
            )
            if point is None:
                continue
            # The supplied data has no verified player-height or local-player offsets.
            # Use a compact marker, not fabricated world-space box dimensions.
            output.append({**player, "screen_x": point[0], "screen_y": point[1]})
        return output
