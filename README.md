# Thee Ashshaph

A gamepad-first 16-bit adventure built on BloomStudio2D. The current prototype opens to a three-slot title screen and has a surface clearing linked to a side-scrolling cavern. The rooms serve as a test for the two camera modes before the story and levels are authored.

## Run locally

Use Python 3.10 or later and your local BloomStudio2D **build 121** HTML bundle.

```powershell
python build.py "C:\path\to\BloomStudio (121).html"
```

Open `dist/Thee-Ashshaph.html` in a browser. The build uses the supplied BloomStudio bundle as input. The original file is left in place and generated HTML is ignored by Git. To load a game authored in BloomStudio, pass `--project path/to/game.bloom.json`.

## Prototype controls

- Choose a save slot with the D-pad and **A**, keyboard arrows and **Enter**, or tap it.
- Use the stick, keyboard movement keys, or the touch controls supplied by BloomStudio.
- Walk onto the marker at the north end of the clearing to enter the cavern. The paired cavern marker returns to the surface when you step off and back onto it.
- **Start**, **Esc/P**, or the **HUD** button opens and closes the expanded HUD. It pauses play and shows the current room map, equipment, and menu. **B** also closes it.
- **Fullscreen** on the title screen or expanded HUD requests browser fullscreen. In browsers that require a mouse click or tap to authorize fullscreen, select the button that way. The playfield already fills the browser viewport with the compact HUD.

The test rooms use the 15 × 10 tile framing and Ashshaph’s 16 × 16 sprite art. This prototype has a current-room map. Named map pins, the Story Library, Monster Library, and the authored opening cutscene are pending.
