"""Build the Actor Sheets workspace into a BloomStudio2D editor copy."""
import json

ACTOR_PREVIEW = """        <sc-if value="{{ showActor }}" hint-placeholder-val="{{ true }}">
          <div style="width:100%;height:100%;box-sizing:border-box;display:flex;gap:0;align-items:stretch;flex-wrap:wrap;justify-content:center;overflow:auto;padding:20px 24px"""

ACTOR_SHEETS = """
          <div style="{{ ashActorSheetPaneStyle }}">
            <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;padding:8px 12px;border-bottom:1px solid #695148;color:#efd2a0">
              <span>ACTOR SHEETS · {{ actorTitle }}</span>
              <button type="button" onclick="{{ ashActorCloseSheets }}" style="padding:5px 10px;background:#282030;border:1px solid #957353;color:#efd2a0;font:inherit;cursor:pointer">BACK TO PREVIEW</button>
            </div>
            {{ ashActorFrame }}
          </div>
"""

OPEN_BUTTON = """
            <button type="button" onclick="{{ ashActorOpenSheets }}" style="display:block;width:100%;padding:8px;margin:0 0 14px;background:#312038;border:1px solid #957353;color:#efd2a0;font:inherit;cursor:pointer">CHARACTER SHEETS &amp; CARDS</button>
"""

FRAME_METHOD = """
  ashBuildActorFrame(context) {
    const deliver = (frame) => {
      if (!frame || !frame.contentWindow) return;
      frame.contentWindow.postMessage({ type:'ashshaph.actor-context', context }, '*');
    };
    const signature = JSON.stringify(context);
    return React.createElement('iframe', {
      title:'Character, weapon, and item sheets',
      srcDoc:window.ASH_EDITOR_SHEETS,
      style:{ border:0, flex:'1 1 auto', minHeight:'360px', width:'100%', background:'#100d15' },
      ref:(frame) => {
        if (frame && frame._ashContext !== signature) {
          frame._ashContext = signature;
          deliver(frame);
        }
      },
      onLoad:(event) => deliver(event.currentTarget),
    });
  }
"""

CONTEXT_JS = """
      ashShowActorPreview: mode === 'actor' && !this._ashActorSheets,
      ashActorSheetPaneStyle: mode === 'actor' && this._ashActorSheets ?
        'width:100%;height:100%;min-height:0;display:flex;flex-direction:column;box-sizing:border-box;background:#1b1521;border:1px solid #695148' :
        'display:none',
      ashActorOpenSheets: () => { this._ashActorSheets = true; this._ashActorSheetsLoaded = true; this.forceUpdate(); },
      ashActorCloseSheets: () => { this._ashActorSheets = false; this.forceUpdate(); },
      ashActorFrame: this._ashActorSheetsLoaded ? (() => {
        const sprite = isPlayerActor ? s.playerSprite : isNpcActor ? curNpc.sprite :
          isEnemyActor ? curEnemy.sprite : isBossActor ? curBossActor.sprite :
          isPetActor ? s.petSprite : null;
        const spriteName = s.sprites?.[sprite]?.name || '';
        const art = Number.isInteger(sprite) && sprite >= 0 && this.spriteHasArt(sprite)
          ? this.spriteDataURL(sprite, 0) : '';
        const projectName = s.project?.game_name || '';
        const name = isPlayerActor && spriteName && !/^(player|hero)$/i.test(spriteName) ? spriteName :
          isPlayerActor && /ashshaph/i.test(projectName) ? 'Ashshaph' : actorTitleVal;
        const role = isPlayerActor ? 'Hero' : isNpcActor ? 'NPC' : isPetActor ? 'Sidekick' :
          isBossActor ? 'Boss' : 'Enemy';
        const dialogue = isNpcActor ? (s.dialogues || []).find(entry => entry.id === curNpc.dialogue) : null;
        const lines = Array.isArray(dialogue?.lines) ? dialogue.lines.filter(line => typeof line === 'string' && line.trim()) : [];
        const actorId = isNpcActor ? curNpc.id : isEnemyActor ? curEnemy.id :
          isBossActor ? (curBossActor.id || (s.actorIndex - bossBase)) : role;
        const source = role + '/' + String(actorId ?? s.actorIndex);
        return this.ashBuildActorFrame({
          actor:{ kind:'character', source:projectName+'/'+source, name, role, portrait:art || '',
            palette:(isNpcActor ? curNpc.color : isEnemyActor ? curEnemy.color : isBossActor ? curBossActor.color : '') || '',
            dialogue:lines.map(text => ({ cue:'BloomStudio dialogue', speaker:dialogue.speaker || name, text })) },
          weapon:isPlayerActor ? { kind:'weapon', source:projectName+'/weapon/'+s.weaponId, name:eqW.name || '', role:'Equipped weapon', effect:eqW.desc || '' } : null,
        });
      })() : null,
"""


def javascript_value(data):
    return json.dumps(data, ensure_ascii=True).replace("<", r"\u003c")


def patch_sprite_import(app, replace_once):
    def patch(old, new):
        nonlocal app
        app = replace_once(app, old, new)

    hint = "Import a transparent PNG with one animation per row. Each button sets the frame cell size."
    buttons = "".join(
        '<button type="button" onclick="{{ ashImportSheet' + str(size) + ' }}" '
        'style="flex:1;padding:6px;background:#202b40;border:1px solid #51688e;'
        'color:#b8d0ff;cursor:pointer;font:inherit">' + str(size) + '×' + str(size) + '</button>'
        for size in (16, 32, 64)
    )
    anchor = '            <div title="Set this sprite as the look of the hero'
    patch(anchor, '            <div title="' + hint + '" style="margin:0 0 14px">'
          '<div style="margin-bottom:5px;color:#b8d0ff;font-size:10px">IMPORT ANIMATION ROWS</div>'
          '<div style="display:flex;gap:5px">' + buttons + '</div></div>\n' + anchor)
    anchor = '      importSpriteSheet: () => this.importSpriteSheet(),'
    patch(anchor, anchor + ''.join(
        '\n      ashImportSheet' + str(size) + ': () => this.pickImage((img, name) => '
        'this._sliceSheet(img, name, ' + str(size) + ')),'
        for size in (16, 32, 64)
    ))
    patch('  _sliceSheet(img, fname) {', '  _sliceSheet(img, fname, gridSize) {')
    patch('    const N = 16;\n    const cols = Math.ceil(img.width / N), rows = Math.ceil(img.height / N);',
          '''    const N = gridSize || 16;
    if (gridSize && (img.width % N || img.height % N)) {
      this.log('Sheet dimensions must be multiples of ' + N + ' px for this grid.', '#ff6f91');
      return;
    }
    const cols = Math.ceil(img.width / N), rows = Math.ceil(img.height / N);''')
    patch(r'max 4096 cells (e.g. 1024\u00d71024).', 'max 4096 cells.')
    patch('    const found = [];\n    for (let r = 0; r < rows; r++) {\n      let chunk = [];',
          '''    const found = [];
    for (let r = 0; r < rows; r++) {
      if (gridSize) {
        const cells = Array.from({ length: cols }, (_, c) => cellPx(c, r));
        const first = cells.findIndex(Boolean);
        if (first >= 0) {
          const frames = cells.slice(first, cells.findLastIndex(Boolean) + 1);
          found.push(frames.map(px => px || new Array(N * N).fill(0)));
        }
        continue;
      }
      let chunk = [];''')
    patch("    const MAX = Math.min(64, allow), cut = found.length > MAX, list = found.slice(0, MAX);",
          '''    if (gridSize && found.length > allow) {
      this.log('This sheet has ' + found.length + ' animation rows, with room for ' + allow +
        ' more sprites. Export fewer rows and try again.', '#ff6f91');
      return;
    }
    const MAX = gridSize ? allow : Math.min(64, allow);
    const cut = found.length > MAX, list = found.slice(0, MAX);''')
    patch("name: base + ' ' + (i + 1), pixels: fr[0], frames: fr.slice(1)",
          "name: base + ' ' + (i + 1), size: N, pixels: fr[0], frames: fr.slice(1)")
    patch(r""" + '" \u2014 sliced on a 16\u00d716 grid; runs of up to 4 cells in a row became animation frames.' + """,
          """ + '" — ' + (gridSize ? N + '×' + N + ' grid, one animation per occupied row.'
        : '16×16 grid, up to four frames per sprite.') + """)
    return app


def patch_editor(app, project, sheets, replace_once):
    def patch(old, new):
        nonlocal app
        app = replace_once(app, old, new)

    patch("<head>", "<head><title>BloomStudio — Ashshaph Editor</title><script>"
          "window.ASH_EDITOR_SHEETS=" + javascript_value(sheets) + ";"
          "window.ASH_EDITOR_PROJECT=" + javascript_value(project) + ";</script>")
    patch("static KEY = 'bloomstudio.v1';", "static KEY = 'thee-ashshaph.editor.v1';")
    app = app.replace("window.BLOOM_BAKED", "window.ASH_EDITOR_PROJECT")
    patch(ACTOR_PREVIEW, ACTOR_SHEETS + ACTOR_PREVIEW.replace("{{ showActor }}", "{{ ashShowActorPreview }}"))
    patch('\n            <div title="tune the numbers"', OPEN_BUTTON + '            <div title="tune the numbers"')
    patch("  openTitle() {", FRAME_METHOD + "  openTitle() {")
    patch("      showActor: mode === 'actor',", "      showActor: mode === 'actor'," + CONTEXT_JS)
    return patch_sprite_import(app, replace_once)
