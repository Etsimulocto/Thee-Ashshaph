"""Build Thee Ashshaph with a local BloomStudio2D build 121 HTML bundle."""
import argparse
import json
from pathlib import Path
import re

from actor_sheets import patch_editor
from cards import card_manifest, install_cards

BUNDLE_TEMPLATE = re.compile(r'(<script type="__bundler/template">\s*)([\s\S]*?)(\s*</script>)')

PALETTE = """#160f1d #b8adc0 #f7eee0 #62536e #922cca #f581ff #f6ce71 #c78b41 #7b482f #5f1834 #9e2344 #d53c50 #e7c9ff""".split()
HERO_FRAMES = """0000000000000000000001111100000000001233321000000000123143100000000015666510000000011232111000000017811187910000001978987991000000178181889100000018197919910000001a17871ab1000001ba11811caa100001c191118ab10000001118119811000000001810181000000000000000000000
0000000000000000000001111100000000001233321000000000123143100000000015666510000000011232111000000017811187910000001978987991000000178181889100000018197919910000001a17871ab1000001ba11811caa100001c1000098110000001100001810000000001811000000000000181000000000
0000000000000000000001111100000000001233321000000000123143100000000015666510000000011232111000000017811187910000001978987991000000178181889100000018197919910000001a17871ab1000001ba11811caa100001c1181100000000001118100000000000000000981100000000000018100000
000000000000000000000111110000000000123332100000000012332410000000001422241000000001112411100000001981b18771000000191abca1710000001abccba1810000001bcacbaba1000001ababcabcaa100001bc1abac1bc100001c119aa81a10000001118a18811000000001810181000000000000000000000
000000000000000000000111110000000000123332100000000012332410000000001422241000000001112411100000001981b18771000000191abca1710000001abccba1810000001bcacbaba1000001ababcabcaa100001bc1abac1bc100001c10000881100000011000018100000000018a1000000000000181000000000
000000000000000000000111110000000000123332100000000012332410000000001422241000000001112411100000001981b18771000000191abca1710000001abccba1810000001bcacbaba1000001ababcabcaa100001bc1abac1bc100001c118a100000000001118100000000000000000881100000000000018100000
000000000000000000000111110000000000122332100000000012433210000000001425661100000001114232100000001ba1977811000001aca1781891000001ba19889771000001ca1b181781000001abca1819100000001bab1988100000001c118819810000000111919781000000000181018810000000000000000000
000000000000000000000111110000000000122332100000000012433210000000001425661100000001114232100000001ba1977811000001aca1781891000001ba19889771000001ca1b181781000001abca1819100000001bab1988100000001c000000781000000119190018810000001810000000000000000000000000
000000000000000000000111110000000000122332100000000012433210000000001425661100000001114232100000001ba1977811000001aca1781891000001ba19889771000001ca1b181781000001abca1819100000001bab1988100000001c000078100000000100191881000000000018100000000000000000000000
0000000000000000000000111100000000000122331000000000014232110000000001415661000000000114232100000001ab1978110000001bca178881100001baa1881778100001cab1988798100001aba1978111000001bc1a1881000000001c1a1988100000000110181981000000000018811881000000000000000000
0000000000000000000000111100000000000122331000000000014232110000000001415661000000000114232100000001ab1978110000001bca178881100001baa1881778100001cab1988798100001aba1978111000001bc1a1881000000001c000000981000000101810011880000000188000000000000000000000000
0000000000000000000000111100000000000122331000000000014232110000000001415661000000000114232100000001ab1978110000001bca178881100001baa1881778100001cab1988798100001aba1978111000001bc1a1881000000001c000098100000000100011188000000000001880000000000000000000000""".split()
TILE_COLORS = [
    "#1e151d", "#465235", "#263d50", "#483844", "#a78565",
    "#a14136", "#76518b", "#6b5b4d", "#6b5b4d", "#6b5b4d", "#6b5b4d",
]

STYLE = """
<style id="ashshaph-ui">
  [data-ash-title], [data-ash-stage], .ash-hud {
    font-family: 'Silkscreen', 'Courier New', monospace !important;
    color: #f1d5a1;
  }
  [data-ash-title] {
    position: fixed !important; inset: 0 !important; z-index: 200;
    width: auto !important; max-width: none !important; min-width: 0 !important;
    justify-content: center; background: #17111b !important;
    border: 0 !important; box-shadow: none !important;
    padding: 20px !important; overflow: auto;
  }
  [data-ash-title] > div { width: min(100%, 440px) !important; }
  [data-ash-title] > div:first-child {
    color: #f1d5a1 !important; text-shadow: 3px 3px #563448 !important;
    font-size: clamp(20px, 6vw, 42px) !important;
  }
  [data-ash-stage] { background: #120f17 !important; }
  [data-ash-stage] [data-hud-row] {
    justify-content: flex-start !important; padding-left: 12px !important;
    background: none !important;
  }
  [data-ash-stage][data-ash-hud-authoring="true"] .ash-hud-button { display: none; }
  [data-ash-stage] [data-hud-zone="topRight"] { margin-left: auto; }
  .ash-hud-button, .ash-hud button {
    font: inherit !important; line-height: 1.4 !important;
    color: #f1d5a1; background: #201925; border: 1px solid #957353;
    padding: 8px 12px; cursor: pointer; touch-action: manipulation;
  }
  .ash-hud-button {
    position: absolute; top: max(8px, env(safe-area-inset-top));
    right: max(10px, env(safe-area-inset-right)); z-index: 220;
    font-size: 11px !important;
  }
  .ash-overlay {
    position: absolute; inset: 0; z-index: 300;
    display: grid; place-items: center; overflow: auto;
    background: #100d16c9; padding: 12px; box-sizing: border-box;
  }
  .ash-hud {
    width: min(100%, 840px); display: grid; grid-template-columns: 1fr 1fr 1fr;
    align-items: start; gap: 10px; box-sizing: border-box;
    font-size: 13px; text-align: left;
  }
  .ash-panel { background: #181420; border: 2px solid #957353; padding: 12px; }
  .ash-panel h2 { margin: 0 0 10px; font-size: 15px; color: #f1d5a1; }
  .ash-panel p { margin: 8px 0 0; color: #dfbd90; line-height: 1.5; }
  .ash-hud button { width: 100%; margin: 2px 0; box-sizing: border-box; text-align: left; }
  .ash-hud button[data-selected="true"] { background: #513257; border-color: #e7a9ff; }
  .ash-map { width: 100%; image-rendering: pixelated; display: block; }
  @media (max-width: 620px) {
    .ash-hud { grid-template-columns: 1fr 1fr; }
    .ash-hud > :nth-child(2) { grid-column: 1 / -1; grid-row: 1; }
  }
</style>
"""

PAUSE = """
<div class="ash-overlay">
  <div class="ash-hud" aria-label="Expanded HUD">
    <section class="ash-panel"><h2>MAP</h2>{{ ashMap }}<p>{{ ashRoom }}</p></section>
    <section class="ash-panel">
      <h2>THEE ASHSHAPH</h2>
      <sc-for list="{{ menuItems }}" as="mi" hint-placeholder-count="3">
        <button onclick="{{ mi.onClick }}" data-selected="{{ mi.selected }}">{{ mi.label }}</button>
      </sc-for>
    </section>
    <section class="ash-panel"><h2>EQUIPMENT</h2><p>{{ ashWeapon }}</p><p>{{ ashHealth }}</p></section>
  </div>
</div>
"""

MAP_METHOD = """
  ashMap() {
    const { cols, rows, mapTiles } = this.state;
    if (!cols || !rows || !mapTiles) return null;
    const colors = this.TILE_COLORS;
    const player = this.player;
    const cx = player ? Math.floor((player.px + 16) / 32) : -1;
    const cy = player ? Math.floor((player.py + 16) / 32) : -1;
    return React.createElement('canvas', {
      className: 'ash-map', width: cols, height: rows,
      role: 'img', 'aria-label': 'Current room map with player position',
      ref: (canvas) => {
        if (!canvas) return;
        const ctx = canvas.getContext('2d');
        if (!ctx) return;
        for (let i = 0; i < cols * rows; i++) {
          ctx.fillStyle = colors[mapTiles[i]] || colors[0];
          ctx.fillRect(i % cols, Math.floor(i / cols), 1, 1);
        }
        ctx.fillStyle = '#eb94ff';
        if (player) ctx.fillRect(cx, cy, 1, 1);
      }
    });
  }
  ashFullscreen() {
    const doc = document;
    if (doc.fullscreenElement && doc.exitFullscreen) {
      doc.exitFullscreen().catch(() => {});
    } else if (doc.documentElement.requestFullscreen) {
      doc.documentElement.requestFullscreen().catch(() => {});
    }
  }
"""

def prototype_project():
    """Two test rooms with a paired BloomStudio teleporter at the cave entrance."""
    surface = [
        "333333333333333",
        "333333343333333",
        "333111444113333",
        "331111444111333",
        "311111444111233",
        "311111444112223",
        "311114444112223",
        "311144441111223",
        "311144441111113",
        "333333333333333",
    ]
    cavern = [
        "333333333333333",
        "300000000000003",
        "300000000000003",
        "300000000000003",
        "300000000000003",
        "300000003330003",
        "300033000000003",
        "300000000000003",
        "300000000000003",
        "333333333333333",
    ]
    def room(name, mode, cells, entrance):
        x, y = entrance
        return dict(name=name, mode=mode, cols=len(cells[0]), rows=len(cells),
                    tiles=[int(tile) for row in cells for tile in row],
                    camera="full", entities=[dict(type="tele", cx=x, cy=y, ch=1)])

    names = ("Ashshaph front", "Ashshaph back", "Ashshaph overhead side", "Ashshaph profile")
    sprites = []
    for i, name in enumerate(names):
        clips = [[int(pixel, 16) for pixel in f] for f in HERO_FRAMES[i * 3:i * 3 + 3]]
        sprites.append(dict(name=name, size=16, pixels=clips[0], frames=clips[1:]))
    return dict(
        format="bloommaker/project-web-v1",
        project=dict(game_name="Thee Ashshaph", subtitle="Select a file"),
        rooms=[room("Lair Entrance", "topdown", surface, (7, 1)),
               room("Red Dragon's Lair", "sidescroll", cavern, (2, 8))],
        sprites=sprites, playerSprite=0, heroPoses={"up": 1, "side": 2, "profile": 3},
        penColors=["#000000", *PALETTE], weaponId="sword", playerHp=5,
        settings=dict(scanlines=False, grid=False, autosave=False, startRoom=0, autoFullscreen=False),
    )


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Expected one build 121 hook for {old[:65]!r}")
    return text.replace(old, new, 1)


def patch_play_ui(app, *, editor):
    def patch(old, new):
        nonlocal app
        app = replace_once(app, old, new)

    patch("<x-dc>\n<helmet>", "<x-dc>\n<helmet>" + STYLE)
    patch('data-nosec="1" style="{{ playStageStyle }}"',
          'data-nosec="1" data-ash-stage="1" data-ash-hud-authoring="{{ ashHudAuthoring }}" style="{{ playStageStyle }}"')
    # The fullscreen-only corner buttons become regular HUD badges.
    corner_start = app.index('<sc-if value="{{ isFullscreen }}"', app.index('title="Stop playing"') - 500)
    corner_end = app.index("</sc-if>", corner_start) + len("</sc-if>")
    if 'title="Stop playing"' not in app[corner_start:corner_end]:
        raise ValueError("Build 121 fullscreen controls hook is missing.")
    app = app[:corner_start] + app[corner_end:]
    pause_start = app.index('<sc-if value="{{ paused }}"')
    start = app.index(">", pause_start) + 1
    end = app.index("</sc-if>", start)
    app = app[:start] + PAUSE + app[end:]
    patch('<div data-hud-row="1"', '<button class="ash-hud-button" onclick="{{ ashToggleHud }}">HUD</button>\n<div data-hud-row="1"')
    editor_action = (
        ", { label: 'EDIT HUD', action: 'hud-edit' }, { label: 'BACK TO EDITOR', action: 'quit' }"
        if editor else ""
    )
    app, count = re.subn(r"(?m)^  PAUSE_MENU = [^\n]+",
        "  PAUSE_MENU = [{ label: 'RESUME', action: 'resume' }, "
        "{ label: 'FULLSCREEN', action: 'fullscreen' }, "
        "{ label: 'TITLE SCREEN', action: 'title' }" + editor_action + "];", app)
    if count != 1:
        raise ValueError("Build 121 pause menu hook is missing.")
    patch("  openTitle() {", MAP_METHOD + """  ashAddHudControls(cfg) {
    if (cfg.ashControlsAdded) return cfg;
    const zones = { ...cfg.zones };
    const badges = this.HUD_ZONES.flatMap(zone => zones[zone] || []);
    const ids = new Set(badges.map(badge => badge.id));
    const controls = [
      { id:'stop', kind:'button', action:'stop', icon:'■', text:'STOP', color:'#ff6f91', show:'always' },
      { id:'fs', kind:'button', action:'fullscreen', icon:'⛶', color:'#78a9ff', show:'always' }
    ];
    const added = controls.filter(control => !badges.some(badge => badge.kind === 'button' && badge.action === control.action));
    for (const badge of added) {
      const base = badge.id;
      for (let number = 1; ids.has(badge.id); number++) badge.id = base + '-' + number;
      ids.add(badge.id);
    }
    zones.topRight = [...(zones.topRight || []), ...added];
    return { ...cfg, zones, ashControlsAdded:true };
  }
  ashDefaultHud() {
    const cfg = this.defaultHud();
    for (const zone of Object.keys(cfg.zones)) {
      cfg.zones[zone] = cfg.zones[zone].filter(badge => badge.id === 'hp' || badge.id === 'boss');
    }
    return this.ashAddHudControls(cfg);
  }
  openTitle() {""")
    patch("if (!h || !h.zones || !(h.v === 1 || h.v === 2)) return this.defaultHud();",
          "if (!h || !h.zones || !(h.v === 1 || h.v === 2)) return this.ashDefaultHud();")
    patch("// v1 -> v2 is additive (per-badge `style` is optional), so no data migration is needed.\n    return h;",
          "// Preserve imported badges while adding any missing Ashshaph controls.\n    return this.ashAddHudControls(h);")
    stop_action = "this.stopPlay();" if editor else "this.stopPlay(); this.openTitle();"
    patch("        if (b.action === 'fullscreen') this.toggleFullscreen();",
          "        if (b.action === 'fullscreen') this.ashFullscreen();\n"
          "        else if (b.action === 'stop') { " + stop_action + " }")
    patch("el.title = b.action === 'fullscreen' ? 'Fullscreen' :",
          "el.title = b.action === 'stop' ? 'Stop playing' : b.action === 'fullscreen' ? 'Fullscreen' :")
    patch("          : (b.action === 'fullscreen' ? (fsOn ? 'EXIT' : 'FULLSCREEN')",
          "          : (b.action === 'stop' ? 'STOP' : b.action === 'fullscreen' ? (fsOn ? 'EXIT' : 'FULLSCREEN')")
    patch("        { value: 'fullscreen', label: 'fullscreen toggle' },",
          "        { value: 'fullscreen', label: 'Fullscreen' },\n"
          "        { value: 'stop', label: 'Stop' },")
    patch("    if (b.kind === 'button') return (b.action || 'button');",
          "    if (b.kind === 'button') return ({ stop:'Stop', fullscreen:'Fullscreen' })[b.action] || b.action || 'button';")
    patch("this.setState({ hud: this.defaultHud(), hudSel: null }",
          "this.setState({ hud: this.ashDefaultHud(), hudSel: null }")
    patch("hudChromeFs: !this.hudHasAction('fullscreen'),", "hudChromeFs: false,")
    patch("hudChromeChat: !this.hudHasAction('chat'),", "hudChromeChat: false,")
    patch("onClick: () => { this.setState({ menuIndex: i }); this.activateAction(m.action); }",
          "selected: String(sel), onClick: () => { this.setState({ menuIndex: i }); this.activateAction(m.action); }")
    patch("isFullscreen() { return !!this.state.nativeFs || !!this.state.cssFullscreen; }",
          "isFullscreen() { return (!!this.state.running && !this.state.ashHudAuthoring) || !!this.state.nativeFs || !!this.state.cssFullscreen; }")
    patch("m === 'always' || fsActive || this._isTouchDevice() || this._padConnected",
          "m === 'always' || this._isTouchDevice()")
    patch("const fsActive = !!s.nativeFs || !!s.cssFullscreen;", "const fsActive = (!!s.running && !s.ashHudAuthoring) || !!s.nativeFs || !!s.cssFullscreen;")
    patch("toggleFullscreen: () => this.toggleFullscreen(),",
          "toggleFullscreen: () => this.ashFullscreen(),\n"
          "      ashFullscreen: () => this.ashFullscreen(),\n"
          "      ashToggleHud: () => this.togglePause(),\n"
          "      ashHudAuthoring: String(!!s.ashHudAuthoring),\n"
          "      ashMap: s.paused ? this.ashMap() : null,\n"
          "      ashRoom: s.rooms[s.roomIndex]?.name || '',\n"
          "      ashWeapon: (s.weaponId === 'sword' ? 'Violet Sword' : (this.WEAPONS[s.weaponId] || {}).name || 'Violet Sword'),\n"
          "      ashHealth: 'Health ' + (this.hp ?? 0) + ' / ' + (this._maxHp ?? 0),")
    patch("if (action === 'fullscreen') this.toggleFullscreen();", "if (action === 'fullscreen') this.ashFullscreen();")
    patch("fsActive ? 'EXIT FULLSCREEN' : 'FULLSCREEN'", "document.fullscreenElement ? 'EXIT FULLSCREEN' : 'FULLSCREEN'")
    patch("else if (sideMode) pose = Math.abs(ddx) > 0.01 ? 'side' : null;",
          "else if (sideMode) pose = hpz.profile != null ? 'profile' : 'side';\n"
          "        if (sideMode && pose === 'jump' && hpz.jump == null && hpz.profile != null) pose = 'profile';")
    # Keep the existing top-down facing precedence and use a profile fallback for jumping.
    patch("        else if (Math.abs(ddy) > Math.abs(ddx) + 0.01)",
          "        if (!sideMode && !pose && Math.abs(ddy) > Math.abs(ddx) + 0.01)")
    patch("        else if (Math.abs(ddx) > 0.01) pose = 'side';",
          "        else if (!sideMode && !pose && Math.abs(ddx) > 0.01) pose = 'side';")
    patch("TILE_COLORS = " + re.search(r"TILE_COLORS = (\[[^\n]+\]);", app)[1] + ";",
          "TILE_COLORS = " + json.dumps(TILE_COLORS) + ";")
    return app


def patch_hud_editor(app):
    def patch(old, new):
        nonlocal app
        app = replace_once(app, old, new)

    patch("  hudBadgeLabel(b) {", """  ashIsHealthPips(badge) {
    return badge.kind === 'pips' && ['hp', 'hearts'].includes(badge.bind);
  }
  ashHealthPipId() {
    const badges = this.HUD_ZONES.flatMap(zone => this.hudBadges(zone));
    return badges.find(badge => badge.id === 'hp' && this.ashIsHealthPips(badge))?.id ||
      badges.find(badge => this.ashIsHealthPips(badge))?.id || null;
  }
  ashEditHealthPips() {
    let id = this.ashHealthPipId();
    if (!id) {
      id = 'hp';
      for (let number = 1; this.hudFind(id); number++) id = 'health-pips-' + number;
      const health = this.ashDefaultHud().zones.topCenter.find(badge => badge.id === 'hp');
      this.hudMutate(cfg => { cfg.zones.topCenter.push({ ...health, id }); });
    }
    this.setState({ hudSel:id, hudEdit:true });
  }
  hudBadgeLabel(b) {
    if (this.ashIsHealthPips(b)) return 'Health Pips';""")
    patch("      hudThemeVal: cfg.theme || 'neon',",
          """      ashHealthPipsLabel: this.ashHealthPipId() ? 'HEALTH PIPS' : 'ADD HEALTH PIPS',
      ashEditHealthPips: () => this.ashEditHealthPips(),
      hudThemeVal: cfg.theme || 'neon',""")
    patch("    else if (action === 'quit') this.stopPlay();",
          """    else if (action === 'hud-edit') {
      this.exitFullscreen();
      this.keys.clear();
      this._padHeld.clear();
      this._pointerDown = false;
      this._mouseFire = false;
      this.setState({ ashHudAuthoring:true, paused:false, hudEdit:true, hudSel:this.ashHealthPipId() });
    }
    else if (action === 'quit') this.stopPlay();""")
    patch("  stopPlay() {", "  stopPlay() {\n    this.setState({ ashHudAuthoring:false, hudEdit:false, hudSel:null });")
    patch("      ashHudAuthoring: String(!!s.ashHudAuthoring),",
          """      ashHudAuthoring: String(!!s.ashHudAuthoring),
      ashShowHudDone: !!s.ashHudAuthoring,
      ashHudDone: () => this.setState({ ashHudAuthoring:false, hudEdit:false, hudSel:null }),""")
    patch('<button onclick="{{ hudEditToggle }}" style="{{ hudEditBtnStyle }}">{{ hudEditLabel }}</button>',
          """<button onclick="{{ hudEditToggle }}" style="{{ hudEditBtnStyle }}">{{ hudEditLabel }}</button>
              <button type="button" onclick="{{ ashEditHealthPips }}" style="display:block;width:100%;margin-top:8px;padding:8px;background:#312038;color:#efd2a0;border:1px solid #957353;cursor:pointer;font:inherit">{{ ashHealthPipsLabel }}</button>
              <sc-if value="{{ ashShowHudDone }}">
                <button type="button" onclick="{{ ashHudDone }}" style="display:block;width:100%;margin-top:8px;padding:8px;background:#312038;color:#efd2a0;border:1px solid #957353;cursor:pointer;font:inherit">DONE EDITING HUD</button>
              </sc-if>""")
    return app


def patch_template(app, project):
    def patch(old, new):
        nonlocal app
        app = replace_once(app, old, new)

    patch('min-width:440px;max-width:520px">', 'min-width:440px;max-width:520px" data-ash-title="1">')
    app, count = re.subn(r'<button onclick="{{ closeTitle }}"[^>]*>[^<]*BACK TO EDITOR</button>',
                        '', app)
    if count != 1:
        raise ValueError("Build 121 title button hook is missing.")

    patch("static KEY = 'bloomstudio.v1';", "static KEY = 'thee-ashshaph.v1';")
    patch("  closeTitle() {", "  closeTitle() {\n    if (!this.state.running) return;")
    patch("const N = 6;\n          if (key ===", "const N = 5;\n          if (key ===")
    patch("const N = 6;\n    if (up", "const N = 5;\n    if (up")
    patch("if (i === 4) { this.toggleSetting('autoFullscreen'); return; }",
          "if (i === 4) { this.ashFullscreen(); return; }")
    patch("titleToggleFs: () => this.toggleSetting('autoFullscreen'),",
          "titleToggleFs: () => this.ashFullscreen(),")
    patch("{{ titleFsLabel }}</button>", "FULLSCREEN</button>")
    patch("winQuit: () => this.stopPlay(),",
          "winQuit: () => { this.stopPlay(); this.openTitle(); },")
    # Boot the game directly. The editor bundle can pre-load its own sample
    # project and save it, so use a separate name and avoid that startup path.
    start = app.index("    let restored = false;\n    let storageOk = true;")
    end = app.index("    this._onUp = ", start)
    app = (app[:start]
           + "    this.setState({ ...this.bloomPatchFrom(window.ASHSHAPH_PROJECT),\n"
           + "      storageNotice: false, title: true, titleIndex: 0, activeTool: 'Run' });\n"
           + "    this._titlePoll = setInterval(() => this.pollTitlePad(), 80);\n"
           + app[end:])
    patch("<head>", "<head><title>Thee Ashshaph</title><script>window.ASHSHAPH_PROJECT="
          + json.dumps(project, ensure_ascii=True).replace("<", r"\u003c") + ";</script>")
    return app


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine", type=Path, help="Local BloomStudio (121).html")
    parser.add_argument("--project", type=Path, help="Optional BloomStudio .bloom.json project")
    parser.add_argument("--card", action="append", type=Path, default=[], help="Card JSON from Character Sheets. Repeat as needed.")
    parser.add_argument("--card-placements", type=Path, help="JSON array of card pickup locations")
    parser.add_argument("--editor", action="store_true", help="Build the Ashshaph editor with sheets in Actor")
    parser.add_argument("--output", type=Path, help="Destination HTML file")
    args = parser.parse_args()
    output_path = args.output or Path('dist/Ashshaph-Editor.html' if args.editor else 'dist/Thee-Ashshaph.html')
    if args.engine.resolve() == output_path.resolve():
        parser.error("Choose an output path different from the BloomStudio input.")
    bundle = args.engine.read_text(encoding="utf-8-sig")
    match = BUNDLE_TEMPLATE.search(bundle)
    if not match or 'const BLOOM_BUILD = "121";' not in bundle:
        parser.error("Expected a bundled BloomStudio2D build 121 HTML file.")
    project = json.loads(args.project.read_text(encoding="utf-8-sig")) if args.project else prototype_project()
    if not isinstance(project, dict) or not project.get("rooms"):
        parser.error("Expected a BloomStudio project with at least one room.")
    try:
        cards = card_manifest(project["rooms"], args.card, args.card_placements, use_samples=args.project is None)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    app = patch_play_ui(json.loads(match[2]), editor=args.editor)
    if args.editor:
        sheets = Path(__file__).with_name("tools").joinpath("Character-Sheets.html").read_text(encoding="utf-8-sig")
        app = patch_hud_editor(patch_editor(app, project, sheets, replace_once))
    else:
        app = patch_template(app, project)
    app = install_cards(app, cards, replace_once)
    template = json.dumps(app, ensure_ascii=True).replace("<", r"\u003c")
    output = bundle[:match.start(2)] + template + bundle[match.end(2):]
    title = "BloomStudio — Ashshaph Editor" if args.editor else "Thee Ashshaph"
    output = replace_once(output, "<title>BloomStudio v2.10.13 · build 121</title>", f"<title>{title}</title>")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(output, encoding="utf-8")
    print(output_path)


if __name__ == "__main__":
    main()
