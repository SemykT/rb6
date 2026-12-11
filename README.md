# RobRun ESP — external overlay build

This version removes all EAC/bypass, process-hiding, priority spoofing and trace-cleaning code. It retains the original external process-memory ESP concept and adds a transparent, click-through overlay attached to the visible RobRun window.

## Controls
- `M`: show/hide menu
- `W` / `S` or arrows: select menu item
- `E` / Enter: toggle selected item
- `Q`: exit

## Build
Windows 10/11, Python 3.10 x64:

```bat
build.bat
```

Output: `dist\\RobRun-ESP.exe`. GitHub Actions builds the same artifact.

## Important target-build limitation
The offsets in `src/offsets.py` were copied unchanged from the supplied project and are labelled `RobRun 1.1.0.5`; they have **not** been validated against a RobRun executable in this environment. The supplied archive contains source files only, not the game executable or a memory dump. Therefore a successful build does not prove that the player-list layout or camera matrix matches the running game. If those values are stale, the overlay will show zero players or invalid data. No guessed offsets are substituted.

The original source did not provide a local-player position offset or verified player-height field. Consequently, distance is disabled, and the renderer uses compact screen markers rather than pretending its guessed dimensions are accurate boxes. A verified game build/memory layout is required to make world-space boxes and real player distances accurate.

This program does not attempt to bypass or interfere with EAC or any anti-cheat component. It requires the game process to permit ordinary read access.
