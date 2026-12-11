from __future__ import annotations

import os
import pymem
import pymem.process

from offsets import PROCESS_NAME, POINTER_SIZE


class MemoryErrorBase(RuntimeError):
    pass


class Memory:
    def __init__(self, process_name: str = PROCESS_NAME):
        self.process_name = process_name
        self.pm = None
        self.module = None
        self.base = 0

    @property
    def connected(self) -> bool:
        return self.pm is not None and bool(self.base)

    def _find_main_module(self):
        """Find the executable module even when Windows/Pymem reports casing differently."""
        handle = self.pm.process_handle
        modules = list(pymem.process.list_process_modules(handle) or [])

        if not modules:
            raise MemoryErrorBase(
                "Процесс открыт, но список его модулей пуст. "
                "Проверьте разрядность ESP и игры, а также права запуска."
            )

        wanted = os.path.basename(self.process_name).casefold()

        for module in modules:
            module_name = str(getattr(module, "name", "") or "")

            if module_name and os.path.basename(module_name).casefold() == wanted:
                return module

        # First module is used as a fallback.
        first = modules[0]
        first_name = str(getattr(first, "name", "") or "")

        if first_name:
            return first

        raise MemoryErrorBase(
            f"Не удалось определить главный модуль процесса {self.process_name}."
        )

    def connect(self) -> None:
        self.close()

        try:
            self.pm = pymem.Pymem(self.process_name)
            self.module = self._find_main_module()
            self.base = int(self.module.lpBaseOfDll)

            if not self.base:
                raise MemoryErrorBase(
                    "Windows вернула нулевой базовый адрес модуля"
                )

        except Exception as exc:
            self.close()

            if isinstance(exc, MemoryErrorBase):
                raise

            raise MemoryErrorBase(
                f"Не удалось подключиться к {self.process_name}: {exc}"
            ) from exc

    def close(self) -> None:
        if self.pm is not None:
            try:
                self.pm.close_process()
            except Exception:
                pass

        self.pm = None
        self.module = None
        self.base = 0

    def _require(self):
        if not self.connected:
            raise MemoryErrorBase("Нет подключения к процессу игры")

        return self.pm

    def _address(self, offset: int) -> int:
        return self.base + int(offset)

    def read_u32(self, address: int) -> int:
        return int(self._require().read_uint(address))

    def read_i32(self, address: int) -> int:
        return int(self._require().read_int(address))

    def read_float(self, address: int) -> float:
        return float(self._require().read_float(address))

    def read_pointer(self, address: int) -> int:
        pm = self._require()

        if POINTER_SIZE == 4:
            return int(pm.read_uint(address))

        if POINTER_SIZE == 8:
            return int(pm.read_ulonglong(address))

        raise MemoryErrorBase(
            f"Недопустимый POINTER_SIZE={POINTER_SIZE}"
        )

    def read_at_u32(self, module_offset: int) -> int:
        return self.read_u32(self._address(module_offset))

    def read_at_i32(self, module_offset: int) -> int:
        return self.read_i32(self._address(module_offset))

    def read_at_float(self, module_offset: int) -> float:
        return self.read_float(self._address(module_offset))

    def read_at_string(self, address: int, size: int = 32) -> str:
        raw = self._require().read_bytes(address, size)

        return (
            raw.split(b"\0", 1)[0]
            .decode("utf-8", errors="replace")
            .strip()
        )

    def read_matrix(self, module_offset: int, count: int = 16) -> list[float]:
        start = self._address(module_offset)
        return [
            self.read_float(start + i * 4)
            for i in range(count)
        ]

    def read_players_raw(
        self,
        player_base_offset: int,
        count_offset: int,
        struct_size: int,
        field_offsets: dict,
        max_players: int,
        name_length: int
    ) -> list[dict]:

        base_ptr = self.read_pointer(
            self._address(player_base_offset)
        )

        count = self.read_u32(
            self._address(count_offset)
        )

        if not base_ptr or count < 1 or count > max_players:
            return []

        result = []

        for index in range(count):
            try:
                player_ptr = self.read_pointer(
                    base_ptr + index * struct_size
                )

                if not player_ptr:
                    continue

                name = self.read_at_string(
                    player_ptr + field_offsets["name"],
                    name_length
                )

                x = self.read_float(
                    player_ptr + field_offsets["x"]
                )

                y = self.read_float(
                    player_ptr + field_offsets["y"]
                )

                z = self.read_float(
                    player_ptr + field_offsets["z"]
                )

                hp = self.read_i32(
                    player_ptr + field_offsets["health"]
                )

                team = self.read_i32(
                    player_ptr + field_offsets["team"]
                )

                alive = self.read_i32(
                    player_ptr + field_offsets["alive"]
                )

                weapon = self.read_i32(
                    player_ptr + field_offsets["weapon"]
                )

                if not name or not all(
                    abs(v) < 1e7 for v in (x, y, z)
                ):
                    continue

                if hp < 0 or hp > 10000:
                    continue

                if alive and hp > 0:
                    result.append({
                        "name": name,
                        "x": x,
                        "y": y,
                        "z": z,
                        "health": hp,
                        "team": team,
                        "weapon": weapon,
                    })

            except Exception:
                continue

        return result
