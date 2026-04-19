# Shark Man — Claude Code Build Instructions

## Project goal

Build a single-file 2D combat platformer called **Shark Man** delivered as `shark-man.html`.
Open directly in a browser — no build step, no server, no dependencies.
Use HTML5 Canvas for rendering and vanilla JavaScript for all game logic.

---

## File structure

```
shark-man/
└── shark-man.html    ← everything: HTML, CSS, JS, all art drawn via Canvas API
```

No external libraries. No images or audio files. All art is procedural Canvas drawing.

---

## Art style — Hollow Knight underwater gothic

The entire visual language must feel like **Hollow Knight transported to a deep-sea abyss**.

| Property | Value |
|---|---|
| Rendering | Canvas 2D, pixel-art scale optional but crisp edges required |
| Background | Near-black deep ocean — `#050a14` base with subtle blue-indigo gradient |
| Platforms | Dark stone / coral-encrusted rock — desaturated teals and greys, hand-drawn feel |
| Lighting | Bioluminescent accents only — soft cyan/teal glows on enemies, particles, and UI |
| Characters | Hollow Knight–style silhouettes: thick black outlines, limited but striking color |
| Color palette | Deep navy `#0a1628`, slate `#1a2a3a`, bioluminescent cyan `#00e5ff`, toxic green `#39ff14`, gold `#ffd700`, blood red `#cc2200` |
| Atmosphere | Idle particle system — slow-drifting white bubble/dust particles at all times |
| UI chrome | Gothic serif font (use CSS `Georgia` or `serif` fallback). HP bar styled as a grim dark strip with red fill |

**Never** use bright flat colors, gradients with white, or a "cartoony" look. Every color choice should feel cold, deep, and slightly menacing.

---

## World layout

- Canvas: **960 × 540** px (16:9), centered on the page, black letterbox if needed.
- A single horizontally-scrolling level with a camera that follows Shark Man.
- Level width: at least **5× the canvas width** (4800+ px).
- Platforms are stone slabs at varying heights. At least 3–4 layers of vertical play space.
- Background parallax: 2 layers — far background scrolls at 20% camera speed, mid at 50%.
- A stone-textured floor runs the full level width.
- Occasional hanging stalactites and coral formations as foreground dressing (non-collidable).

---

## Shark Man — player character

### Appearance
Draw Shark Man procedurally on Canvas each frame. He faces left or right based on movement direction.

| Body part | Description |
|---|---|
| Head | Shark head in profile — elongated snout, visible triangular teeth, black eye with white sclera. Grey-blue skin `#5a7a8a`. |
| Body | Upright humanoid torso, two arms, two legs. Same grey-blue skin. Slightly muscular silhouette. |
| Outline | Thick black stroke on all body parts — Hollow Knight style. |
| Idle animation | Subtle breathing bob (±2 px vertical sine wave, ~1 Hz). Occasional tail-fin twitch on back. |
| Run animation | 4-frame cycle: legs stride, arms pump, head stays level. |
| Jump animation | Body tucks slightly, arms raise. |
| Attack animation | Arm thrusts forward with trident — full extension over 6 frames, recoil over 4 frames. |

### The gold trident
- Held in Shark Man's right hand at all times.
- Three tines, ornate crossguard. Color: `#ffd700` with a white glint stroke.
- On attack: thrust forward, emit a **water blast** (see Combat section).
- The trident should feel heavy and powerful — no spinning or twirling.

### Stats
| Stat | Value |
|---|---|
| Max HP | 5 |
| Move speed | 220 px/s |
| Jump force | -520 px/s (upward) |
| Gravity | 1200 px/s² |
| Max fall speed | 600 px/s |
| Coyote time | 80 ms |
| Jump buffer | 100 ms |

### Controls
| Key | Action |
|---|---|
| Arrow Left / A | Move left |
| Arrow Right / D | Move right |
| Space / Arrow Up / W | Jump (hold for higher jump, max 200 ms) |
| Z / J / F | Attack (water trident swing) |

---

## Combat — water trident attack

When the player attacks:

1. Play a 10-frame trident thrust animation on Shark Man.
2. Spawn a **water blast projectile** from the tip of the trident.
3. The blast travels horizontally in the direction Shark Man is facing at **400 px/s**.
4. Visually: an elongated teardrop / jet of water. Core color `#00bcd4`, outer glow `#0077aa`, white leading edge highlight.
5. The blast is **80 px wide × 28 px tall**.
6. Lifespan: 600 ms or until it hits an enemy or a wall.
7. On hit: spawn a **water splash burst** — 8–12 blue particle droplets radiating outward, fading over 400 ms.
8. Damage: **1 HP per hit**.
9. Attack cooldown: **500 ms** (no spamming).

---

## Enemy type 1 — Anglerfish

### Appearance
Draw the Anglerfish procedurally. It should look unsettling and feel dangerous.

| Body part | Description |
|---|---|
| Body | Bulbous, roughly oval. Dark grey-black `#1a1a2e` with a faint blue-purple iridescence. |
| Mouth | Huge — bottom half of the body is jaw. Interior dark red `#330000`. Jagged teeth, some crossing. |
| Eye | One large pale yellow eye `#e8e000` with a slit pupil. Hollow Knight–style: a bit too large, staring. |
| Lure | Stalk extending from forehead with a bioluminescent bulb at the tip. The bulb pulses cyan `#00ffcc` → off in a 1.5 s sine cycle. |
| Fins | Two small side fins that flutter during movement. |
| Outline | Thick black stroke — matches the Shark Man style. |

### Stats
| Stat | Value |
|---|---|
| HP | 2 |
| Move speed | 80 px/s |
| Detection range | 320 px horizontal |
| Attack range | 60 px |
| Attack damage | 1 HP to player |
| Attack cooldown | 1200 ms |
| Score value | 100 pts |

### AI behavior
1. **Idle**: Float in place with a gentle up-down sine bob (±6 px, 0.6 Hz). Lure pulses.
2. **Patrol**: If no player detected, move back and forth on its platform (turn at edges or walls).
3. **Aggro**: When player enters detection range, charge directly toward player at aggro speed (150 px/s). Emit a brief aggro flash (lure brightens to white for 200 ms).
4. **Attack**: When within attack range, snap mouth open and deal damage. Brief lunge animation (1 px forward, then back).
5. **Hurt**: Flash white for 200 ms when hit. Knock back 80 px away from damage source.
6. **Death**: Explode into 6–8 dark particle fragments + one bioluminescent green particle burst. Play a short screen flash (1 frame, very faint). Remove from world.

---

## Game systems

### Health & damage
- Player HP displayed as 5 small shark-tooth icons in top-left corner. Lost teeth go dark/greyed.
- When player takes damage: brief **invincibility frames** (1200 ms), player flashes white every 100 ms.
- Player death: screen fades to black over 1 s, "YOU DIED" appears in gothic serif font (red), then restarts after 2 s.

### Score
- Running score in top-right corner. Gothic font. Format: `SCORE  000000`.
- Each Anglerfish kill: +100 pts.

### Camera
- Follows player with smooth lerp (factor 0.1 per frame).
- Clamps to level bounds — never shows outside the level.
- On player hit: brief **camera shake** (±4 px, 300 ms, dampening).

### Atmospheric particles
- 30–50 idle bubble/dust particles always present on screen.
- Each particle: 1–3 px white/light-blue circle, opacity 0.3–0.6, drifts upward slowly (15–30 px/s), slight horizontal drift, wraps when leaving canvas top.

---

## Screen flow

```
Title Screen  →  Game  →  (death)  →  Game Over  →  Game (restart)
```

### Title screen
- Background: animated underwater scene (parallax layers, bubbles, a silhouetted Shark Man pose).
- Title: **"SHARK MAN"** in large gothic serif, gold color, slight glow.
- Subtitle: *"Of the Abyss"* — smaller, white, italic.
- "PRESS ENTER TO BEGIN" — blinking at 1 Hz.

### HUD (during game)
- Top-left: HP teeth icons.
- Top-right: Score.
- No other chrome — keep it clean and atmospheric.

---

## Code architecture

All code lives in a single `<script>` block at the bottom of the HTML file.

Organize with clear comment headers:

```
// === CONSTANTS ===
// === GAME STATE ===
// === INPUT ===
// === PHYSICS ===
// === PLAYER ===
// === ENEMIES ===
// === PROJECTILES ===
// === PARTICLES ===
// === CAMERA ===
// === LEVEL ===
// === DRAW HELPERS ===
// === GAME LOOP ===
// === SCREENS ===
```

- Use a `requestAnimationFrame` game loop with a fixed timestep (target 60 fps, delta-time capped at 50 ms).
- All positions in world space. Camera transform applied once per frame via `ctx.save() / ctx.translate() / ctx.restore()`.
- HUD drawn after camera transform is restored (screen space).

---

## What to build first (suggested order)

1. Canvas setup, game loop, delta-time
2. Level geometry (platforms + floor)
3. Parallax background layers + bubble particles
4. Shark Man: draw, physics, movement, jump
5. Camera follow + clamp
6. Trident attack + water blast projectile
7. Anglerfish: draw, patrol AI, aggro AI, attack
8. Hit detection (blast vs enemy, enemy vs player)
9. Damage, invincibility frames, death/respawn
10. HP display, score display
11. Title screen
12. Polish: camera shake, death particles, lure pulse, screen flash

---

## Quality bar

Before calling the game done:

- [ ] Shark Man's shark head is recognizable and reads as a shark, not a blob.
- [ ] Anglerfish lure visibly pulses with a glow effect.
- [ ] Water blast looks like water — blue, translucent, with a splash on impact.
- [ ] The game feels like it is set in a dark, gothic deep-sea world at first glance.
- [ ] Jumping feels good — coyote time and jump buffer both implemented.
- [ ] No console errors during normal play.
- [ ] Runs at smooth 60 fps on a modern laptop.
