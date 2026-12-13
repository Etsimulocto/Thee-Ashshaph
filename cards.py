"""Collectible card manifest and player hooks for the Ashshaph build."""
import json
import re

STYLE = """
<style id="ashshaph-cards">
.ash-card-pickup {
  position:absolute; width:14px; height:19px; box-sizing:border-box;
  border:2px solid #ffdc94; background:#8050ac; color:#fff0c9;
  display:grid; place-items:center; font-size:11px; line-height:1;
  box-shadow:2px 2px #221428; pointer-events:none; z-index:2;
}
.ash-card-library {
  align-self:center; width:min(100%,750px); max-height:100%; overflow:auto;
  display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1.4fr);
  gap:.8rem; background:#1b1522; border:2px solid #957353; padding:.8rem;
  box-sizing:border-box; color:#f1d5a1; line-height:1.45; text-align:left;
}
.ash-card-library h2,.ash-card-library h3 { margin:.2em 0 .45em; color:#f1d5a1; line-height:1.15; }
.ash-card-library p { margin:.4em 0; }
.ash-card-library button {
  font:inherit; color:#f1d5a1; background:#201925;
  border:1px solid #957353; padding:.4em .65em; cursor:pointer;
}
.ash-card-list { display:grid; gap:.3em; max-height:40vh; overflow:auto; }
.ash-card-list button { text-align:left; overflow-wrap:anywhere; }
.ash-card-list button[aria-current="true"] { border-color:#e7a9ff; background:#513257; }
.ash-card-face {
  min-height:180px; border:2px solid #957353; border-radius:8px;
  padding:.7rem; margin-bottom:.55rem; background:#130f19; overflow-wrap:anywhere;
}
.ash-card-front { text-align:center; }
.ash-card-front img { display:block; width:100%; height:min(25vh,170px); object-fit:contain; image-rendering:pixelated; }
.ash-card-front small { color:#e7a9ff; text-transform:uppercase; }
.ash-card-read { max-height:min(45vh,265px); overflow:auto; white-space:pre-wrap; overscroll-behavior:contain; }
.ash-card-actions { display:flex; flex-wrap:wrap; gap:.4em; }
@media(max-width:580px) {
  .ash-card-library { grid-template-columns:1fr; gap:.45rem; }
  .ash-card-list { max-height:16vh; }
  .ash-card-face { min-height:120px; }
  .ash-card-read { max-height:min(35vh,235px); }
}
</style>
"""

METHODS = """
  ashReadCards(slot = this.state.saveSlot || 1) {
    try {
      const ids = JSON.parse(localStorage.getItem(this.slotKey(slot) + ':cards') || '[]');
      return Array.isArray(ids) ? ids.filter(id => typeof id === 'string') : [];
    } catch { return []; }
  }
  ashClearCards(slot = this.state.saveSlot || 1) {
    try { localStorage.removeItem(this.slotKey(slot) + ':cards'); } catch {}
  }
  ashOwnedCards() {
    return Array.from(this._ashCardIds || [], id => Object.hasOwn(window.ASHSHAPH_CARDS.deck,id) ? window.ASHSHAPH_CARDS.deck[id] : null).filter(Boolean);
  }
  ashRoomCards() {
    if (this.roomModeAt(this.state.roomIndex) === 'raycast') return [];
    return window.ASHSHAPH_CARDS.placements.filter(p => p.room === this.state.roomIndex && !this._ashCardIds?.has(p.id));
  }
  ashCollectCard() {
    const cx = Math.floor((this.player.px + 16) / 32);
    const cy = Math.floor((this.player.py + 16) / 32);
    const pickup = this.ashRoomCards().find(p => p.x === cx && p.y === cy);
    if (!pickup) return;
    const next = new Set(this._ashCardIds || []);
    next.add(pickup.id);
    let saved = false;
    try {
      const slot = this.state.saveSlot || 1;
      // Merge with cards already saved by another playtest window.
      for (const id of this.ashReadCards(slot)) next.add(id);
      localStorage.setItem(this.slotKey(slot) + ':cards', JSON.stringify([...next]));
      saved = true;
    } catch {}
    this._ashCardIds = next;
    const name = window.ASHSHAPH_CARDS.deck[pickup.id].name;
    this.showToast(saved ? 'Card collected: ' + name : 'Card collected this session: ' + name, '#f8d66d');
  }
  ashOpenCards() {
    this._ashCardRead = null;
    this._ashCardNav = false;
    this.setState({ ashCardsOpen:true, ashCardIndex:0, ashCardBack:false });
  }
  ashCloseCards() {
    this._ashCardRead = null;
    this.setState({ ashCardsOpen:false, ashCardBack:false });
  }
  ashFlipCard() {
    if (!this.ashOwnedCards().length) return;
    this.setState({ ashCardBack:!this.state.ashCardBack });
  }
  ashMoveCards(direction) {
    if (!direction) return;
    const max = this.ashOwnedCards().length - 1;
    if (max < 0) return;
    const index = Math.max(0,Math.min(max,(this.state.ashCardIndex || 0)+direction));
    if (index !== this.state.ashCardIndex) this.setState({ ashCardIndex:index });
  }
  ashCardInput(key) {
    const direction = key === 'arrowup' || key === 'w' ? -1 : key === 'arrowdown' || key === 's' ? 1 : 0;
    if (key === 'escape' || key === 'p') this.ashCloseCards();
    else if (key === 'enter' || key === ' ') this.ashFlipCard();
    else if (this.state.ashCardBack && this._ashCardRead) this._ashCardRead.scrollTop += direction * 30;
    else this.ashMoveCards(direction);
  }
  ashCardPad(gamepad, dt) {
    const held = i => !!gamepad.buttons[i]?.pressed;
    const a = held(0), b = held(1);
    if (a && !this._padAPrev) this.ashFlipCard();
    if (b && !this._padBackPrev) { this._bombPrev = true; this.ashCloseCards(); }
    this._padAPrev = a;
    this._padBackPrev = b;
    const y = gamepad.axes?.[1] || 0;
    const step = held(12) || y < -0.6 ? -1 : held(13) || y > 0.6 ? 1 : 0;
    if (this.state.ashCardBack && this._ashCardRead) this._ashCardRead.scrollTop += step * dt * 380;
    else if (step && !this._ashCardNav) this.ashMoveCards(step);
    this._ashCardNav = !!step;
  }
  ashCardsPanel() {
    const h = React.createElement;
    const cards = this.ashOwnedCards();
    const active = cards[this.state.ashCardIndex || 0] || cards[0];
    const back = !!this.state.ashCardBack;
    const list = cards.length
      ? h('div',{className:'ash-card-list'},cards.map((card,index) =>
          h('button',{key:card.id,'aria-current':String(card === active),
            onClick:() => this.setState({ ashCardIndex:index, ashCardBack:false })},card.name)))
      : h('p',null,'No cards collected yet.');
    const pick = active
      ? h('div',{className:'ash-card-face',key:active.id + String(back)},back
          ? h('div',{className:'ash-card-read',tabIndex:0,'aria-label':'Card back',
              ref:el => { this._ashCardRead = el; }},active.back || 'This card has no further text.')
          : h('div',{className:'ash-card-front'},[
              h('small',{key:'kind'},active.subtitle || active.kind),
              h('h3',{key:'name'},active.name),
              active.art ? h('img',{key:'art',src:active.art,alt:''}) : null,
              h('p',{key:'text'},active.front)
            ]))
      : null;
    return h('section',{className:'ash-card-library','aria-label':'Card Library'},[
      h('div',{key:'list'},[h('h2',{key:'heading'},'CARD LIBRARY'),list]),
      h('div',{key:'card'},[
        pick,
        h('div',{className:'ash-card-actions',key:'actions'},[
          active ? h('button',{key:'flip',onClick:() => this.ashFlipCard()},back ? 'Show front' : 'Show back') : null,
          h('button',{key:'close',onClick:() => this.ashCloseCards()},'Back')
        ])
      ])
    ]);
  }
"""

SAMPLES = [
    {
        "id": "ashshaph-violet-sword",
        "kind": "weapon",
        "name": "Violet Sword",
        "subtitle": "Weapon",
        "front": "A blade tempered by the red dragon.",
        "back": "The red dragon tempers Ashshaph’s blade and fashions a golden chain for it.\n\n"
                "The chain lets Ashshaph throw and recall the sword. It can also hook a distant anchor, "
                "giving him a way to cross gaps and reach high ledges.",
    },
    {
        "id": "ashshaph-ningishzida-gauntlet",
        "kind": "item",
        "name": "Ningishzida’s Gauntlet",
        "subtitle": "Relic",
        "front": "The gauntlet worn on Ashshaph’s right arm.",
        "back": "Ashshaph wears Ningishzida’s gauntlet on his right arm.\n\n"
                "This card records the relic’s place in his equipment.",
    },
]


def card_manifest(rooms, card_files, placement_file, use_samples):
    deck = {}
    if use_samples:
        deck.update({card["id"]: card for card in SAMPLES})
    for path in card_files:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict) or data.get("format") != "ashshaph.card.v1":
            raise ValueError(f"{path} is not an Ashshaph card export.")
        card = data.get("card")
        if not isinstance(card, dict):
            raise ValueError(f"{path} does not contain a card.")
        card_id = card.get("id")
        if not isinstance(card_id, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", card_id):
            raise ValueError(f"{path} has an invalid card ID.")
        if card_id == "__proto__" or card_id in deck:
            raise ValueError(f"Duplicate card ID {card_id}.")
        name, kind = card.get("name"), card.get("kind")
        if not isinstance(name, str) or not name.strip() or kind not in ("character", "weapon", "item"):
            raise ValueError(f"{path} needs a card name and a character, weapon, or item type.")
        deck[card_id] = {"id": card_id, "kind": kind, "name": name.strip()}
        for field in ("subtitle", "front", "back", "art"):
            value = card.get(field, "")
            if not isinstance(value, str) or (field == "art" and value and not value.startswith("data:image/png;base64,")):
                raise ValueError(f"{path} has an invalid {field} field.")
            deck[card_id][field] = value

    positions = list(
        [{"id": SAMPLES[0]["id"], "room": 0, "x": 7, "y": 4},
         {"id": SAMPLES[1]["id"], "room": 1, "x": 5, "y": 8}]
        if use_samples else []
    )
    if placement_file:
        more = json.loads(placement_file.read_text(encoding="utf-8-sig"))
        if not isinstance(more, list):
            raise ValueError("Card placements must be a JSON array.")
        positions.extend(more)
    tiles = set()
    for placement in positions:
        if not isinstance(placement, dict) or not isinstance(placement.get("id"), str) or placement["id"] not in deck:
            raise ValueError("Every card placement must refer to an exported card ID.")
        room, x, y = (placement.get(key) for key in ("room", "x", "y"))
        if any(type(n) is not int for n in (room, x, y)) or not 0 <= room < len(rooms):
            raise ValueError("Every card placement needs zero-based integer room, x and y coordinates.")
        target = rooms[room]
        if target.get("mode") == "raycast" or not (0 <= x < (target.get("cols") or 24) and 0 <= y < (target.get("rows") or 16)):
            raise ValueError(f"Card tile ({x}, {y}) is outside room {room} or is in a raycast room.")
        if (room, x, y) in tiles:
            raise ValueError(f"Multiple card pickups occupy tile ({x}, {y}) in room {room}.")
        tiles.add((room, x, y))
    return {"deck": deck, "placements": positions}


def install_cards(app, manifest, replace_once):
    def patch(old, new):
        nonlocal app
        app = replace_once(app, old, new)

    project = json.dumps(manifest, ensure_ascii=True).replace("<", r"\u003c")
    patch('<style id="ashshaph-ui">', STYLE + '<style id="ashshaph-ui">')
    patch("<head>", "<head><script>window.ASHSHAPH_CARDS=" + project + ";</script>")
    patch('  <div class="ash-hud" aria-label="Expanded HUD">',
          '  <sc-if value="{{ ashPauseHome }}">\n  <div class="ash-hud" aria-label="Expanded HUD">')
    patch('<p>{{ ashHealth }}</p></section>\n  </div>\n</div>',
          '<p>{{ ashHealth }}</p></section>\n  </div>\n  </sc-if>\n  {{ ashCards }}\n</div>')
    patch("  ashFullscreen() {", METHODS + "  ashFullscreen() {")
    patch("{ label: 'FULLSCREEN', action: 'fullscreen' }, { label: 'TITLE SCREEN'",
          "{ label: 'CARD LIBRARY', action: 'cards' }, { label: 'FULLSCREEN', action: 'fullscreen' }, { label: 'TITLE SCREEN'")
    patch("else if (action === 'fullscreen') this.ashFullscreen();",
          "else if (action === 'cards') this.ashOpenCards();\n    else if (action === 'fullscreen') this.ashFullscreen();")
    patch("this.setState({ paused: p, menuIndex: 0 });",
          "this._ashCardRead = null;\n    this.setState({ paused: p, menuIndex: 0, ashCardsOpen:false, ashCardBack:false });")
    patch("    this._collected = {};\n    const gs = this.loadGameSave();",
          "    this._collected = {};\n    this._ashCardIds = new Set(this.ashReadCards());\n    const gs = this.loadGameSave();")
    patch("      this.checkTeleports(t);", "      this.ashCollectCard();\n      this.checkTeleports(t);")
    patch("      const pIdx = this.state.playerSprite;", """
      for (const pickup of this.ashRoomCards()) {
        layers.push(React.createElement('div', {
          key:'ash-card-' + pickup.id + '-' + pickup.x + '-' + pickup.y, className:'ash-card-pickup',
          style:{left: pickup.x * 32 + 9, top: pickup.y * 32 + 6}
        },'◆'));
      }
      const pIdx = this.state.playerSprite;""")
    patch("        if (this.state.running && key === 'e') {",
          """        if (this.state.running && this.state.paused && this.state.ashCardsOpen) {
          e.preventDefault();
          if (!e.repeat || ['arrowup','arrowdown','w','s'].includes(key)) this.ashCardInput(key);
          return;
        }
        if (this.state.running && key === 'e') {""")
    patch("      const bb = g0.buttons[1] && g0.buttons[1].pressed;\n      if (bb && !this._padBPrev)",
          """      if (this.state.paused && this.state.ashCardsOpen) {
        this.ashCardPad(g0,dt);
        return;
      }
      const bb = g0.buttons[1] && g0.buttons[1].pressed;
      if (bb && !this._padBPrev)""")
    patch("      ashMap: s.paused ? this.ashMap() : null,",
          "      ashPauseHome: !s.ashCardsOpen,\n      ashCards: s.paused && s.ashCardsOpen ? this.ashCardsPanel() : null,\n"
          "      ashMap: s.paused && !s.ashCardsOpen ? this.ashMap() : null,")
    patch("    if (!this.readSlot(n)) {", "    if (!this.readSlot(n) && !this.ashReadCards(n).length) {")
    patch("    try { localStorage.removeItem(this.slotKey(n)); } catch (e) {}",
          "    try { localStorage.removeItem(this.slotKey(n)); } catch (e) {}\n    this.ashClearCards(n);")
    patch("  clearGameSave() {", "  clearGameSave() {\n    this.ashClearCards();\n    this._ashCardIds = new Set();")
    patch("        const d = this.readSlot(n);\n        const sel", "        const d = this.readSlot(n);\n        const cards = this.ashReadCards(n).length;\n        const sel")
    patch("action: d ? 'CONTINUE' : 'NEW GAME',", "action: d || cards ? 'CONTINUE' : 'NEW GAME',")
    patch("hasSave: !!d,", "hasSave: !!d || !!cards,")
    patch(" + roomName) : '— EMPTY —',", " + roomName) : (cards ? cards + ' cards collected' : '— EMPTY —'),")
    return app
