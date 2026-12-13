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

The test rooms use the 15 × 10 tile framing and Ashshaph’s 16 × 16 sprite art. This prototype has a current-room map and a Card Library. Named map pins, the Story Library, Monster Library, and the authored opening cutscene are pending.

## Character Sheets

Open `tools/Character-Sheets.html` in a browser. It runs locally without a server or dependencies. Use Characters, Weapons, or Items to create records with card art, descriptions, histories, and separate top-down and side-view sprite sheets. Character records also support dialogue by scene and speaker.

- **Save** adds or updates a record in the current browser’s roster. **Export JSON** saves a portable character file, including attached PNGs. **Open JSON** loads it as a draft.
- **Load sprite sheet PNG** previews an existing sheet against the chosen cell grid. **Pack frame PNGs** builds a sheet from individual files in numeric filename order, centered horizontally and aligned to the bottom of each cell. **Export PNG** saves the sheet without grid lines.
- **Copy Markdown for Word** copies profile text and dialogue blocks. Paste it as text in the story document and insert portraits or sprite PNGs separately. **Save .md** provides the same text as a file.

This is a standalone authoring tool. Its PNG exports can go through the usual BloomStudio sprite workflow. The character JSON is for reopening records in this tool.

## Character Sheets in BloomStudio

Build the Ashshaph editor copy beside the local player:

```powershell
python build.py "C:\path\to\BloomStudio (121).html" --editor
```

Open `dist/Ashshaph-Editor.html` and choose **Actor → Character Sheets & Cards**. The inspector keeps the original Player, NPC, enemy, and boss controls. The sheet workspace opens in the center, with its Characters, Weapons, and Items pages.

**Use selected actor** starts a sheet from the selected actor's name, role, and available art. NPCs can bring across the lines from their assigned BloomStudio dialogue. With Player selected, **Use equipped weapon** starts a weapon record. Once you save a linked sheet, using the same actor or weapon opens that sheet again. Sheet edits and exports are independent of the original actor fields. Use **Export JSON** and **Open JSON** to move records between the editor and standalone tool when their browser rosters differ.

The editor copy has its own BloomStudio project save and takes `--project` to seed a different project on its first load. You can also open a project with the editor's existing BloomStudio JSON import. The game launcher still opens the player build.

## Collectible cards

Give the record a name and a short front caption. The portrait or card art goes on the front. The description, use or effect, and brief history go on the scrollable back. Choose **Export card JSON** to export the card for the game.

The built-in test rooms have two pickup cards. Walk one tile north from the surface spawn for **Violet Sword**. In the cavern, look to the right of the entrance for **Ningishzida’s Gauntlet**. Open the expanded HUD and choose **Card Library**. Use the D-pad or arrow keys to select a card, **A** or **Enter** to flip, and **B** or **Esc** to go back. Hold up or down while reading to scroll. Touch and mouse players can use the buttons and scroll the card directly. The collection is saved as each card is picked up, separately for each save slot. Cards record discoveries and do not equip gear.

For an authored build, create a placements JSON array. Copy the ID from the card export. Room and tile coordinates start at zero.

```json
[{"id":"copy-the-exported-card-id","room":0,"x":7,"y":4}]
```

```powershell
python build.py "C:\path\to\BloomStudio (121).html" --project chapter.bloom.json --card sword.card.json --card-placements placements.json
```

Repeat `--card` for each additional card file. Put pickups on walkable tiles in top-down or side-view rooms.
