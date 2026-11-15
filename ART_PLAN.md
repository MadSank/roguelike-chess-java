# Ashes: pure Java, Undertale-style pixel art drawn in code

Read this first if you are picking the work up (a later session, or another model).
Update the **Status** section at the end of every working session.

## Decision (2026-11-12)
**Pure Java that opens and runs in BlueJ**, no Godot, no Blender, no image or sound files.
The look is **like Undertale** (original art, nothing copied from it), all three parts the user asked for:
1. **Pixel look:** a 480 x 360 canvas drawn with hard pixels and blown up whole (2x, 960 x 720) with
   faint scanlines; a hand-made 5 x 7 pixel font. Quality bar (user's reference image, 2026-11-12):
   painterly pixel art lit by a warm lamp, shadows leaning purple, highlights leaning orange, warm rim
   light, dithered tone clusters instead of black outlines.
2. **Talking:** the masked characters speak in typewriter text boxes ("* ..." narration and quoted
   lines), each letter with a little square-wave voice blip at that character's pitch.
3. **Battle feel:** facing the opponent he is shown big above a text box, with four choices along the
   bottom; choosing PLAY shows the board on the table under him. The shop is the same layout with a
   dealer behind his counter and < > to turn.
Superseded the same day: a "dark storybook" look drawn in Java2D (`Ink.java`, `Figures.java`,
`Cellar.java`, `ArtPreview.java` remain but are unused; delete them once the pixel game is done).
The Godot 3D version (`godot/`, `GameServer.java`, `play3d.cmd`, `ENGINE_PLAN.md`) is kept, set aside.

Carry over: the cellar with one lamp; five opponents cycling by level, masks real people wear covering
the whole face (gas mask, plague doctor, hockey goalie mask, burlap sack, welding helmet); dealers
(Venetian bauta, fencing mask, balaclava); reactions (think, capture, hurt, check, win, lose; dealers
nod / shake); lights-out swap after a win; checkmate lunge; turning between dealers in the shop.
Don't copy Undertale's characters, its heart cursor, or its FIGHT/ACT/ITEM/MERCY labels.

## Direction change (2026-11-13): the megacity, prisoners and guards
The user gave a concept image (a huge, hazy, overcrowded city of towers under a shaft of light, cables,
neon, flying traffic) and asked for:
- **An opening on launch** (`Opening.java`, timed by the "opening" song): it began as a bathroom; the user
  said it didn't read as one, so it is now a smoke break in the rain (see Status). Then the camera follows
  him from the side across a
  skywalk through the rotting city (credits hidden on neon signs: A GAME BY MADDOX, SAMBAR BOY, and
  the ASHES title); his footsteps turn into the music; at the far door he puts on his mask, enters the
  game room, takes his place among the guards; the camera turns to you and moves in; then the menu.
  Any key or click skips it.
- **Who wears what:** the players are prisoners forced to play, in makeshift masks: opponents The Rag
  (t-shirt and swim goggles), The Tape (duct tape), The Box (cardboard, marker smile), The Bag (paper
  bag), The Pillow (pillowcase with a drawn face); you wear a paper plate (`PixelArt.PLAYER`). The guards
  standing round the table wear real masks: the walker is The White Smile (a white smiling mask with a
  curled moustache, the user's "anonymous mask", drawn as our own take), then gas mask, plague doctor,
  hockey, welding (`PixelArt.GUARDS`, standing with folded arms). Two guards stand in the dark either
  side of every table screen. The dealers (bauta, fencing, balaclava) are guards who sell.
- **Music:** the table music continues straight out of the opening (same key and tempo; its kick on the
  third beat is the walk's heartbeat). The menu, name and table screens all use it now.

## Rules
- Plain `javac *.java`, default package, flat folder, BlueJ-openable, no libraries. Tests stay
  plain `Test*.java` classes (`.\test.cmd`). `DESIGN.md` is the rulebook.
- The user's terminal is PowerShell 5.1. Don't paste code into chat; write files and summarise.

**Inspired by Undertale, not a copy of it** (the user's correction). Ashes' own look:
- a lamp-lit brick cellar behind everything (not a black void), the light falling off in dither;
- text boxes are charred wood frames with brass corner rivets, the speaker's name on a brass plate;
  narration in ash grey, spoken lines in cream inside quotes (no "*" narration prefix);
- choices are a row of playing cards (PLAY, CARDS, TALK, LEAVE; in the shop BUY, SELL, TALK, BACK);
  the chosen card rises with a lit candle on it;
- status in the top-left corner as icons: a coin (gold), a skull (level), a pawn (army / requirement).

## Architecture
- `Px.java`: the pixel kit. 480 x 360 canvas (`present` adds faint scanlines; `cellar` caches a
  lit brick wall per lamp position: per-brick tone, cracks, missing bricks, dithered falloff) (`canvas`, `pen`, `present` scales to the window with whole
  pixels, `toCanvas` maps mouse clicks back), palette, the 5 x 7 font (`text`, `centred`, `wrap` with a
  letter count for typewriter text), `box` (white-bordered), `Talk` (typewriter line with voice blips),
  `blip` (Java Sound square wave; silent if there is no audio device).
- `Shade.java`: the shading engine. `part(img, shape, ramp, round)` rasterises a Java2D shape, builds a
  dome height field from a distance transform, lights it (lamp up-left-front), maps it onto a `ramp()`
  (purple shadows to orange lights) with Bayer dithering and a warm rim. `stroke` for hoses / ropes.
  Every sprite is built from these parts plus a few hand-placed pixels (eye glints, stitches, rivets).
- `PixelArt.java`: sprites drawn in code at 1x (never scaled, so all pixels match). `person(who, t,
  reaction, p)` returns a 150 x 140 upper-body image (peaked hood or bare, robe, sleeves, hands on the
  table, mask); the eight `Person`s; `piece(g, code, x, y)` turned wooden pieces 18 x 28, cached.
- `PixelPreview.java`: `java PixelPreview` (live window: click = next screen, key = next character) or
  `java PixelPreview out.png SCREEN WHO` (1 facing him, 2 the board, 3 a dealer).
- `PixelGame.java`: **the game.** One JPanel, a `Mode` per screen (MENU, SCORES, NAME, INTRO, FACE,
  BOARD, LUNGE, SUMMARY, SWAP, SHOP, DRAFT, HAND, CONFIRM, OVER), each with a `drawX` method. Every
  clickable thing adds a `Hit` while drawn; `choices()` draws the card row (keys: left / right, Enter).
  `speechBox()` shows `say(...)` lines. Board geometry: squares 22 x 18 at (152, 156). The AI runs in a
  SwingWorker as before. `java PixelGame out.png SCREEN` saves a picture of a screen (see its `main`).
- `Lines.java`: what everyone says (greet, talk, hurt, capture, check, win, lose, draw; dealers greet,
  talk, yes, no), as {narration, speech}.
- `Music.java`: **all music and sound, synthesized in Java** (no sound files). Songs are written as note
  strings (`seq(layer, instrument, velocity, beat, "D4/1 F4+A4/2 -/1")`) for synth instruments (organ, bass,
  music box, pulse lead, reed, bell, tremolo strings, heartbeat, clock ticks, boom). Each song is rendered
  once in the background with a cellar reverb, levelled, made seamless for looping, and streamed with the
  effects through one line. Songs: menu (D minor, music box over organ), table (E minor ostinato and
  heartbeat; a second layer of clock and strings fades in while you are in check, `Music.tension`),
  shop (A minor waltz), ambient (summary), over (dirge with a bell). Stings: mate, win, lightsout.
  Effects: move, capture, check, coin, deny, card, and the typewriter blips. `PixelGame.setMode` picks
  the song per screen. `java Music music_preview` writes everything as WAVs (folder ignored by git).
- `RoguelikeChessAppSwing.java`: the window (960 x 720) holding one PixelGame. BlueJ: run its `main`.

## Status
(newest first)
- 2026-11-15 (opening on a private skywalk): after trying other ideas (boots close-up, strobe, top-down, CCTV,
  through the hood, typography; prototypes in tools/pixelgen/proto_*.py), back to the side-view walk, made clean:
  an empty private skywalk. The world behind is one painted strip, `assets/intro/skywalk.png` (3040 x 360, from
  `tools/pixelgen/skywalk.py`, outpainted from the empty tower shot to a big red door). The walkway he walks on is
  drawn in code on the painting's 2-pixel grid (`Opening.deck`: glass railing, steel plates, lit edge, truss), so
  his feet are always on it and nothing sits on painted ground. Passing frames raise his upper body a cell. He
  stands by the tower smoking, walks to the door (STOP_X 2830), it opens, he goes in. Credits on the tower at
  2338, ASHES over the door. The street version (street.png) is gone. generate.py now raises if ComfyUI fails
  (it once hung forever after a CUDA error).
- 2026-11-13 (opening walk as one continuous street): the user wanted one unbroken scene, not cuts. The walk is now
  one long generated picture, `assets/intro/street.png` (3680 x 360), painted by `tools/pixelgen/street.py`: it
  starts from the rain picture (shots.py shot 1, candidate 3) and outpaints to the right ten times, each piece
  continuing from the last 512 pixels (beggars, rubbish, a fire, a tower for the credits, an open doorway at the
  end). Steel supports drawn in code hide the joins (every 320 px from 480). The camera follows him. His feet land
  on the music's footsteps (beats 17-95, one stride a beat, `Opening.STEP`). The breakdown is gone: after the
  second flame dies he snaps the lighter shut and throws the cigarette (beat 9.4); the sob sounds are removed. The
  hand-at-mouth pose is a repainted frame (`tools/pixelgen/smoke_pose.py` -> `walk_smoke.png`, `walk_mask_hand.png`)
  with the hanging arm painted out, so there is no extra arm. The five separate shots were dropped.
- 2026-11-13 (opening walk as painted shots): the scrolling skywalk built from separate generated props looked
  wrong (beggars and rubbish floated over the code walkway, the paper-doll legs were odd). Now the walk is five
  full-screen generated pictures, `assets/intro/walk_1..5.png` (made with `tools/pixelgen/shots.py`, painted at
  1536x1152, shrunk to 240x180 cells, shown at 2x): awning in the rain, beggars on a skywalk, a fire in an alley,
  the credits tower, the door under the ASHES title (that one mirrored). He crosses each left to right; cuts land
  on the beat (`Opening.SHOT`), his feet height per shot is `Opening.FEET`. His walk is a four-frame cycle cut
  from one generated sprite sheet (`tools/pixelgen/walk.py` -> `walk.png` masked, `walk_bare.png` face in
  shadow), shown at 2x with a dark outline; a small code arm for the cigarette and the mask. The room entrance
  uses the same frames. Code overlays: rain, cigarette, fire glow and sparks, propaganda screen, neon credits and
  title, the door opening. The old scrolling version stays as the fallback when these pictures are missing.
- 2026-11-13 (opening in the generated style): `assets/intro/`: `city.png` (a magenta megacity panorama,
  panned slowly), `near_a.png` / `near_b.png` (nearer towers, spaced out at parallax 0.4 so the city shows
  between them), `back.png` (you from behind in the game room), `smile_upper.png` and
  `smile_upper_mask.png` (the White Smile in side profile: top hat, long coat, umbrella; face in shadow, then
  masked). He is animated paper-doll style (`Opening.paperDoll`): the generated upper body bobs while
  code-drawn legs swing under the coat; a code arm rises for lighting the cigarette, putting on the mask and
  wiping his face. Titles are neon tubes mounted on the second tower (`wallNeon`), the propaganda screen on
  the first. The room entrance: he walks in through the lit door in profile and cross-fades into the
  front-facing guard. Made with `tools/pixelgen/intro.py` plus image-to-image variants. Code fallbacks
  remain if the pictures are missing. Rain, traffic (now dark silhouettes), smoke, the crowd and the
  skywalk itself are still code.
- 2026-11-13 (generated art for the game): the user said the code-drawn art looked "backward" next to the
  generated guard and asked for the whole game in that style. Done with the local generator (free):
  * All 14 characters: `assets/people/*.png` (rag, tape, box, bag, pillow, you, white_smile, gas_guard,
    beak_guard, goalie_guard, welder_guard, card_dealer, piece_dealer, reseller). Made with
    `tools/pixelgen/cast.py` (shared style, masks stressed, faces / skulls / tables banned, plain backdrop)
    and picked by eye; the box prisoner was made by repainting the code-drawn one (`generate.restyle`,
    image-to-image) because text alone kept putting the box in his hands. PixelArt scales each to about
    126 px tall. Code-drawn people remain as the fallback if a file is missing.
  * Backdrops: `assets/scenes/room.png` (behind every table screen, via `Px.cellar` -> `Px.scene`) and
    `assets/scenes/shop.png` (the dealers), from `tools/pixelgen/scenes.py`, shown through the lamp
    falloff (`Px.litPicture`). They are 160x120 cells shown at 3x, so their pixels are coarser than the
    characters'.
  * Kept in code on purpose: chess pieces (18x28) and card emblems (36x34). `tools/pixelgen/small_test.py`
    showed generated ones turn to mush at that size. Also still code: the table, counter, lamp, frames,
    the opening's city and skywalk.
  * `generate.clean` cutout: flood from the edges using the backdrop's main tone (tol 60, 30 for the box),
    falling back to several border tones when the first pass removes almost nothing.
- 2026-11-13 (generated art trial): the user wants free tools only. A local generator runs on their RTX
  4070: ComfyUI + SDXL + pixel-art-xl in C:\ComfyUI, driven by `tools/pixelgen/generate.py` (prompt ->
  raw + cleaned PNG: 8x pixel grid, edge-flood cutout, 32 colours; outputs git-ignored). SpriteCook (paid
  credits) made one comparison image only. `PixelArt.person` now uses `assets/people/<name>.png` when it
  exists (name lower-cased, "the " dropped, spaces to underscores), placed bottom-centre in the 150x140
  sprite and moved whole for breathing / reactions; otherwise it draws in code. First one: the Beak Guard
  (`assets/people/beak_guard.png`). Waiting on the user before doing the rest of the cast.
- 2026-11-13 (slimmer, cards, taken away): the user liked it ("excellent music"), asked for slimmer bodies,
  more cards, more ways losers are taken away, and a knight that looks like a horse.
  * Bodies: shoulders and sleeves narrowed (about 1.7 heads wide instead of 3), flatter shading; hands
    and folded arms moved in (`PixelArt.robe/hands/build`).
  * Knight piece: a horse's head facing left with mane, ear, eye and nostril (`pieceSprite`), and the
    card emblem's knight likewise (`CardArt.piece`).
  * New cards (tested in TestCards; catalog now 23): Iron Pawns (common: your pawns can't be taken by
    pawns), Smuggled Pawn (common: an extra pawn on your second rank), Blood Money (uncommon: losing a
    piece pays twice its value), Blindfold (uncommon: the AI searches one ply less; `AIPlayer` reads the
    "blindfold" counter). Emblems for each in `CardArt`.
  * Taken away (`PixelGame.TAKEN`, `swapKind`, `takenAway`): picked at random after you win: the lamp
    goes out (as before); two guards drag him off; a sack over his head from behind, a struggle, then
    dark and the sound of dragging; the floor drops him (a clank, he falls, dust, a far thud). Then the
    lamp comes back on the next prisoner as before.
- 2026-11-13 (card faces, hands): `CardArt.java` draws every card: a frame whose metal is its rarity
  (iron, blued steel, gold with gem corners), a night window with an emblem per card (all 19 in
  `emblem()`), an engraved band with a rarity gem, two eyes on global cards. No text on the card; the
  name is on the tag and in the hover line. `card(c, w, h)`: 48x64 on the counter, 96x128 in the
  draft, 24x32 in your fingers. Hands redrawn (`PixelGame.hand`): yours a thin dirty hand with a frayed
  sleeve, his a black leather glove with a buttoned cuff that comes down flat (and pins you flat).
- 2026-11-13 (candle, counter, theft): rules from the user.
  * Cards are played by burning them: a candle stands beside the board (`PixelGame.candle`, `CANDLE_X`).
    Click a card in the hand to pick it up (it follows the mouse), click the candle to burn it (1.3 s:
    eaten from the bottom up, ash and smoke, "burn" sound); its effect happens when it's gone. Clicking
    anywhere else puts it back.
  * The shop is a physical counter: pieces on felt mats and cards lying face up, with paper price tags.
    Buying: your hand comes up, sets coins down, takes the item; the dealer's glove sweeps the coins
    (`Deal`, `drawDeal`, `hand()`). Selling to the reseller is the reverse.
  * Stealing (ShopManager, tested in `TestTheft`): offered only on a piece or face-up card you can't
    afford ("STEAL IT / PUT BACK"); caught with chance 15% + 20 points per theft, cooling 10 points (half
    a theft) per visit, capped at 85%. Caught: his glove slams your hand down, he shouts THIEF to the
    room; all dealers refuse you for the rest of that visit and the next (`isEmbargoed`), then prices
    are 1.5x and refunds 0.75x for 3 visits (`hasMarkup`). While embargoed you may sit down under the
    requirement ("the guards drag you to the table"), so getting caught can't soft-lock a run.
    `RunController.finishRound` calls `shop.startVisit()` before the game-over check.
  Sounds: burn, slam, coins, grab. Not click-tested by the user yet.
- 2026-11-13 (rain scene): from a One Piece reference the user gave (a man crying in the rain, failing to
  light a cigarette) we kept the moment, not the character (no copying the anime design). Beats 0-16, wide
  view: hard rain; flicks miss (2, 2.9), catch (3.7), one breath, the rain hisses it out (5); two weak wet
  sparks (6, 6.8), a flame that gutters and dies (7.6-8.3); he lowers the lighter, head bowed (stage 5
  walker frame), shoulders shaking on each sob (9, 9.7, 10.4, 11.3, 11.9; new "sob" sound); snaps it shut
  (12.3), drops the soaked cigarette (12.5), grinds it out (13.6), sleeve across his face (14.6), walks.
  `Opening.FLICKS` / `SOBS` and the notes in `Music` share these beats. Sobs measured about 7 dB over rain.
- 2026-11-13 (wide smoke break): the user asked not to zoom in: the smoke break now plays in the same wide
  side view as the walk (the close-up code was removed). He stands under the awning at the start of the
  skywalk: hand up to light it (stage 4 walker frame), sparks and a flame glow, the ember brightening on
  each drag, smoke drifting off, the butt dropped and ground out (a foot lifted), then he walks.
- 2026-11-13 (smoke break): the bathroom idea was dropped ("doesn't convey a bathroom"); the user chose a
  smoke break. Beats 0-16: dark rain and out-of-focus neon; a lighter sparks and fails (2), catches (3),
  its flame lights the hood from below while the face inside stays black; the lid snaps shut (5); drags
  make the ember glow (6, 9), smoke breathed out into the neon (7.2, 10.2); he drops it (12), the camera
  follows it down to a wet street with neon in the puddles, a boot grinds it out (13.6), he goes (14.8).
  Sounds on the same beats: rain (new RAIN instrument), flick, catch, clack, drag, exhale, sizzle, grind;
  each measured 6-12 dB above the rain. On the skywalk he now starts under a torn awning by a shuttered
  doorway (the crushed butt by his feet) instead of a WC booth.
- 2026-11-13 (feedback 1): the user said the washing sounds were bad, the masks too round and comical
  (the plague doctor most), and asked for a more disgusting skywalk. They declined downloading real
  recordings (CC BY sounds from actions.google.com/sounds were offered), so the bathroom is now
  synthesized sounds that synthesize well: a fluorescent hum that crackles exactly when the tube flickers
  on screen (`Music.hash` = `Opening.hash`), drips, and a hand dryer spinning up, roaring with hands
  moving in it, and spinning down. Masks redrawn flatter and dirtier (`grime`, `stitch` in PixelArt;
  rounding cut on hoods, robes, sleeves): plague doctor = dark stitched leather hood, long pale two-plane
  beak with a stitched ridge and a cast shadow, brass-rimmed glass eyes, flat hat; gas mask = rounded
  wrinkled rubber hood, ringed eyepieces, screw-on filter, ribbed hose; hockey = yellowed with straps and a
  crack; the white smile = flatter, faint cheeks, cracked and dirty; welding scratched; hands with
  knuckles. Skywalk: litter on every stretch, rubbish heaps with flies, graffiti (NO WAY OUT, WHO WINS?,
  THEY WATCH...), eleven beggars (cups that reach out as he passes, signs, one lying under a blanket, a
  mother and child), two fires in drums with people around them and smoke, rats, a propaganda screen
  (WORK. OBEY. PLAY. / THE HOUSE ALWAYS WINS), drizzle, more people walking, a foreground layer (rubbish
  mounds, a torn fence, leaking pipes, a sleeper on a ledge). Not yet seen moving by the user.
- 2026-11-13 (opening): **the new direction is in, waiting for the user's verdict.** `Opening.java`
  (bathroom tiles, city in parallax layers built once: sky shaft, three tower layers with floors of lit
  windows, neon glyph signs, credit signs, traffic, a barge, god rays, dust, the street and crowd below;
  the skywalk with booth, sleepers, broken vending machine, rubbish, puddle, drone, passers-by, the game
  room door; the walking guard drawn with Shade in 12 frames plus the mask going on; the room with the
  guard ring and your back; the reverse shot of you with a zoom). Music: "opening" song (water, scrub,
  tap, towel, latch, door samples placed on beats; city bed; one footstep a beat from beat 17 to 95, kick
  from 32, the table bass and key jingle from 48, organ and music box from 64, melody from 80; the room
  from 100), `Music.playThen("opening", "table")` chains into the table loop on beat 116;
  `Music.position` drives the pictures (`PixelGame.drawOpening`). Measured: steps land within 15 ms of
  the beat; opening starts about 1 s after launch. New masks and lines for the prisoners (`Lines`).
  Snapshot any moment: `java PixelGame out.png open <beat>`.
- 2026-11-12 (polish): the music was approved by ear ("Sounds good"). Added: pieces glide between squares
  with a small arc (knights hop higher), a dust puff where a piece is taken, an ember line for sniper
  shots, the move sound landing with the piece (`startSlide`, `snapshot`); a figure sitting in the dark on
  the menu, a different opponent each time the lamp stutters (`inTheDark`); a different checkmate lunge
  per opponent (gas fog, beak stab, cracked glass, flicker-closer, welding flare, each with its sound;
  `drawLunge`, `lungeWho`); footsteps down the stairs, a chair when you sit or stand, steps up the
  stairs when you give up, and a longer lights-out where you hear the beaten one leave and the next
  one arrive; drips and creaks in the cellar now and then (`Music.steps`, `Music.later`, ambient).
  Snapshots: `java PixelGame out.png slide|lunge0..4 <seconds>|menu`.
- 2026-11-12 (music): **music and sound effects done, waiting for the user's ears.** `Music.java` (see
  Architecture). Checked by measurement only (levels about -23 dBFS RMS with peaks near 0.3, no clipping,
  seamless loops, keys confirmed by chroma analysis; the check layer doubles the rhythmic activity).
  Analysis tools installed for this: Python mido, music21, librosa, soundfile (plus numpy / scipy).
  The music is not heard by Claude; adjust per the user's feedback (tempo, instruments, loudness).
- 2026-11-12 (conversion): **the whole game is now the pixel style.** `PixelGame` + `Lines` replace
  MenuSwing, BoardViewSwing, ShopScene, IntroScene, CutScene; ScenePlayer, SceneClip, FootageLook,
  BoardArt and the storybook files were deleted (in git history if ever wanted). Flow: menu, name,
  two-line intro, facing him (PLAY / CARDS / TALK / GIVE UP), board (hand on the right, click to play;
  promotion and Sniper choices as cards; Esc gives up), his reactions and lines on captures / check,
  checkmate lunge, summary ledger, lights-out swap after a win, shop with three dealers (< > to turn,
  wares panel, mystery-pack draft), choosing the hand, game over. Tests pass; every screen was checked
  as a picture; not yet click-tested through a whole run by the user. The music files (battle.wav,
  intro.wav) are missing, as before. Ideas next: footsteps / ambience made with Java Sound, a smoother
  piece slide animation, per-opponent lunge, menu backdrop with a figure in the dark.
- 2026-11-12 (quality): **quality upgrade done, waiting for the user's verdict.** Canvas 480 x 360,
  `Shade.java` added, all eight characters, the pieces, the wall, lamp, plank table and board redrawn in
  the reference style. Preview layouts rescaled. Next if approved: the conversion listed below (window
  960 x 720 at 2x, not 3x); board squares 22 x 18 at (152, 156) as in `PixelPreview` screen 2.
- 2026-11-12 (pixel): **pixel prototype done, waiting for the user's verdict.** All eight characters,
  the facing-him screen, the board screen and a dealer screen render (`pixel_preview.png`, ignored).
  Nothing in the game uses them yet. Next if approved: rebuild the game's screens on a single pixel
  panel: menu (title + name entry in a text box), facing-him / board (PLAY shows the board, CARDS the
  hand, TALK a line from him, YIELD gives up the round's hopes = abandon run with a confirm), summary as
  dialogue, shop (turn between dealers, buy / sell in a menu box), lights-out swap, checkmate lunge, a
  short intro. Window 960 x 720 (3x). Dialogue lines per character in a new `Lines.java`. Then retire
  ScenePlayer, SceneClip, FootageLook, BoardArt, IntroScene/CutScene clip playback and the storybook files.
- 2026-11-12: **look prototype done, waiting for the user's verdict.** `Ink.java` (palette, wobbly
  "boiling" ink lines, hatching, glow, darkness, paper grain), `Figures.java` (seated opponent and
  standing dealer, hooded robes, hands, all eight masks, breathing / sway / tilt and the reactions
  think, capture, hurt, check, win, lose, yes, no, lunge), `Cellar.java` (brick wall, his chair, lamp
  and light cone, round table, board in true perspective with `cellAt()` for clicks, pieces as ink
  silhouettes), `ArtPreview.java` (`java ArtPreview` opens a live window, click to cycle the eight
  characters; `java ArtPreview out.png N` saves a picture). Sheet: `storybook_preview.png` (ignored).
  Nothing in the game uses these yet; `ScenePlayer` / `BoardArt` still drive the screens.
  Next if approved: replace the clip-based backdrops in BoardViewSwing (board + portrait), ShopScene
  (dealer views), MenuSwing, IntroScene and CutScene with these drawings; then retire ScenePlayer,
  SceneClip, FootageLook and BoardArt from the game path.
- 2026-11-12: decision made; plan written.
