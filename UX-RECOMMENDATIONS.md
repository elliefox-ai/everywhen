# Everywhen — UX Recommendations (room06 build, b2026-12-30h)

*Review by Ellie, 2026-12-30. Based on a close read of `room06.html` against `DESIGN.md` and `kit/INTEGRATION.md`. Judgment items only — no new systems. Costs: S (<1h), M (half-day), L (multi-day).*

## 1. Onboarding & clarity

**1.1 — First boot skips the den entirely.**
WHAT: The boot block runs `enterNode('node-a')` unless `?scene=den`; `enterNode` immediately sets `save.flags.denIntro = true` and `leftDen = true`, so the den's only lure hint (`!save.flags.denIntro && idleT>8`) can never fire on a legitimate first run, and the "diegetic press-start" (den → uplink ring) is bypassed. WHY: DESIGN.md calls the den waking + uplink activation the fiction's press-start; a new player who never wakes in the den learns the hub exists only after reading node-a's startup memory, which weakens the calm-zone/private-line teaching and makes the first return home feel like a detour instead of a homecoming. COST: S — boot to `enterDen()` on a fresh save (`!save.flags.leftDen`), keep the node-a shortcut for iteration. RISK: Players must learn one more interaction (walk to uplink, hold) before any content; mitigate with the existing pulsing halo, which is already strong luring.

**1.2 — The bottom `#hint` div is unscaled HTML contradicting the diegesis.**
WHAT: The only DOM text ("SPACE/E: interact · move cancels · the auditor never enters your den · tap works too") renders at a fixed 10px monospace outside the canvas — on iPad Safari's fitted canvas it is tiny, and it's the one line of the game that isn't in-world. WHY: Everything else teaches through the auditor's voice and panel text; an OS-chrome-flavored instruction strip breaks the surface once per session and duplicates affordances the contextual SPACE labels already cover. COST: S — either route it through a first-run toast/drawPanelText line and delete the div, or scale it with `fit()`. RISK: Losing the "tap works too" note before a keyboardless player discovers tapping; keep that fact, just diegetically.

**1.3 — The teaching-room correction bark is dead code.**
WHAT: In node-a the suspicion rate is hardcoded to 0 (`rate = (scene==='node-a') ? 0 : …`), so `alert` never accumulates and the correction bark ("stay on your rounds. the light is a warning, not a verdict.") inside `if(alert>=1)` can never fire — the teaching auditor is mute. WHY: The established contract is "auditor barks, no catches" in node-a; a player who idles in the cone gets zero response, learning either that light is meaningless (worse: it contradicts node-b's stakes later) or nothing at all. COST: S — in node-a, accrue a cosmetic alert (or a separate `teachT`) that triggers the bark at some threshold and resets, without ever reaching catch state. RISK: None to stakes — node-b's rate table is untouched — but keep the bark rate-limited via the existing `lastBarkKey` guard so it doesn't natter.

**1.4 — The lease ticks during the intro dialog.**
WHAT: `candle -= dt` runs whenever `state==='play'`, and the node-a cutscene keeps `state==='play'` while freezing movement — so the ~15–20s a new player spends reading five dialog lines is billed against a 90s candle before they've moved. WHY: Punishing reading time in the fiction of "reading is the job" is exactly backwards; a slow reader can arrive at block 1 with a third of their lease gone and no idea why the ring is already mid. COST: S — gate the candle tick on `!dialog` (or refund during cutscene freeze). RISK: Minimal; audit that the same gate doesn't accidentally freeze the candle during ordinary reading, where ticking is intentional pressure.

## 2. Feel & feedback

**2.1 — Tapping a block probes it from across the room.**
WHAT: `pointerdown` resolves a cache via `cachePlacementAt(sx,sy)` and calls `interact(pl)` directly; `interact` only checks distance when `pl` is undefined. A tap on a block sprite starts the 1.2s search and the "searching…" ring with the fox standing anywhere on the map. WHY: It breaks the physical fiction (probe = paw on the block), skips the sneaking decision the whole cone game exists to create, and can trigger the guard's investigate response for a "search" the fox visibly never performed. COST: S — clamp the explicit-`pl` path with the same `nearCache` radius; fall through to `tapTarget` otherwise. RISK: None; tap-to-walk-then-search could be chained via `then` if you want tap-on-block to mean "go there and search" (M).

**2.2 — Catch/expire restarts with no beat.**
WHAT: On `caught`/`dead`, a dismissible panel appears and release re-enters the node instantly (`enterNode(scene)`), resetting positions — there is no walk-back animation, fade, or auditor escort beat between "seen" and "back at the entry." WHY: The failure text promises "it walks you back" but nothing walks; a 1–2s consequence beat is where failure friction becomes legible and where the auditor stays a supervisor rather than a respawn trigger. COST: S — reuse the travel fade with a different caption ("the auditor escorts you to the entry …"). RISK: Keep it under ~2s; failure loops that cost more than attention become punishment, and the design wants gentle correction.

**2.3 — Rereading a known block costs the full 1.2s probe.**
WHAT: The reread path (`searched[idx] && pg[idx]` → `say(pg[idx])`) sits behind the same 1.2s `searching` timer as a first read, with the amber progress ring and hum. WHY: Rereading is reference behavior — a player confirming a clue or re-enjoying a line is punished with a loading bar for text they already earned, which teaches "don't reread," the opposite of a memory game. COST: S — instant `say()` for already-searched blocks (skip `searching`, keep the hum off). RISK: Removes a tiny bit of ceremony from voluntary rereads; nothing mechanical depends on reread latency.

**2.4 — No mute or volume control anywhere.**
WHAT: SFX is all-procedural and always-on: a continuous 180Hz hum, a 62Hz cone drone that tracks `alert`, and one-shot blips; there is no toggle in the page. WHY: The cone drone is doing real stealth work, but drone-heavy loops are exactly what players mute — and an unmutable game on a shared iPad or in bed is a session-ender. COST: S — a small speaker glyph via drawPanelText-adjacent corner tap (or a keyboard M), with the setting persisted in `save`. RISK: A mute affordance is UI surface; keep it corner-sized and out of the warm palette, and route the mute state so the drone resumes correctly.

**2.5 — Toast dismissal steals the input, and toasts live 12s.**
WHAT: `toastT = 12` is long, and the SPACE handler is an else-if chain: a toast on screen consumes the press (dismiss) so a player who reads fast and presses to act must press twice; the tap path has the same structure but *continues* into scene checks, so one tap can dismiss and interact simultaneously — two different contracts for the same gesture. WHY: Inconsistent dismissal semantics produce missed taps on iPad, where the whole game is taps. COST: S — unify: tap/press dismisses and does *not* interact in the same event (or vice versa), and trim toast lifetime to ~6–7s. RISK: A fast player tapping a block while a toast is up will notice the extra tap once, then never again.

**2.6 — Gate auto-travel can fire without the player choosing to leave.**
WHAT: Any frame the fox is within 38px of the gate while `fragments[scene]` is set, `travelTo` fires automatically — including the moment the fox collects the final memory if it probed the block nearest the gate, and including walks that merely pass the gate corner. WHY: Leaving a node is a decision (press on vs. go home); an invisible tripwire converts it into an accident, and the 0.9s fade gives no chance to cancel. COST: S — shrink the auto radius or require an explicit interaction (the SPACE label contract the port already uses). RISK: None; the gate tap path already handles explicit intent and the locked-gate bark stays intact.

## 3. Readability & UI consistency

**3.1 — The contextual hint box draws its border 164px away from its fill.**
WHAT: The hint renderer fills a box at `y=100` but strokes it at `H-36` (`ctx.strokeRect(W/2-w2/2, H-36, w2, 22)`) — every hint currently renders as a floating text line with an orphaned rectangle near the floor. WHY: This is the game's main teaching channel; a visible rendering bug in the primary instruction surface erodes trust in every other surface, and it's the first thing a new player stares at while idling. COST: S — one-line fix. RISK: None.

**3.2 — Hint text and the detection meter caption occupy the same rows.**
WHAT: With `alert>0.15` the hint becomes "the auditor is close…" drawn at y≈100–115, while the detection meter sits at y=84–104 with its own caption at y=104 — the two most safety-critical strings in the game can overlap pixel-for-pixel. WHY: The moment the player most needs unambiguous information is the moment the UI collides; the alert vignette plus meter plus hint is also three channels saying one thing. COST: S — move the meter caption into the hint slot (one message at a time), letting the vignette carry urgency. RISK: The cover>40 caption flavor ("watches but trusts you") would be lost — fold it into the bar label instead if missed.

**3.3 — Warm-ration drift: amber has leaked into generic UI.**
WHAT: Beyond fox/candle/sparkle/gate-glyphs, the build now draws amber at: all narrative toasts (`rgba(255,233,184,…)`), the "searching…" progress ring and label, the home-port halo and its "home" caption, the den wall tiles, and the memory title. WHY: The warm-ration rule works because warm pixels are scarce and therefore meaningful; once toasts and probe rings are amber, the fox's warmth no longer reads as *the fox*, and the palette contract quietly stops signaling anything. COST: S — recolor toast/ring/port-halo to the cold teal-indigo family; reserve amber for the lease ring, sparkles, and gate/port glyph pulses only if the port counts as a glyph by ruling. RISK: Low; the memory screen's amber title is the one place warmth may be narratively earned (it is the fox's own memory) — decide explicitly rather than by accretion.

**3.4 — Debug pixels and the version stamp ship in the player build.**
WHAT: Every frame draws a 3px red square at the fox and a blue one at the guard (`ctx.fillRect(fox.x-1, fox.y-1, 3, 3)`), plus a bold red "b2026-12-30h" stamp top-right, layered over the HUD panel. WHY: The red dot on the fox reads as a UI element (a hit marker? a status light?) and the guard's blue dot defaces the daemon silhouette the kit worked to establish; the stamp sits exactly where the shard count is. COST: S — gate both behind `?debug=1`. RISK: Losing your own tuning aid; keep the query flag so playtests can still run instrumented.

**3.5 — Two trust channels say overlapping, differently-scaled things.**
WHAT: The HUD "auditor trust" bar (cover) and the pop-up detection meter (alert) are both always-available readings of the same relationship, with different thresholds (cover>40 flips the caption; alert tiers at 0.35/0.7 recolor). WHY: Players resolve redundant meters by picking one and ignoring the other; if they pick alert (the flashier one), the cover cliff at 40 becomes invisible (see 4.1). COST: M — either merge into one meter (trust as the base, alert as its transient spike) or clearly divide labor: HUD = standing reputation, meter = *right now*, stated in the captions. RISK: Merging touches the economy's legibility; prototype the merged read before committing.

## 4. Stealth-legibility

**4.1 — The cover>40 threshold is an invisible difficulty cliff.**
WHAT: Suspicion rate while standing in light is `cover>40 ? 0.35 : 1.0`; cover starts at 55 and burns 12 per successful read with no recovery verb anywhere in this build — so the third block read silently moves the player into a ~3× faster detection regime with no warning at the moment it happens. WHY: Fairness in stealth is players being able to predict the watcher; a threshold that trips mid-round, unmarked, converts later catches into feelings of arbitrariness — the exact opposite of "the auditor is supervision, not a weapon." COST: S — announce the crossing once ("your cover is thin now — the auditor trusts you less") and/or show the trust bar flipping its good/bad color at that instant (it already does — make the toast accompany it). RISK: One more toast in the traffic pattern; keep it to a single line and use the existing `lastBarkKey`-style dedup so it fires once per node.

**4.2 — Cover has no recovery path, so the node is a one-way ratchet.**
WHAT: DESIGN.md's economy 2 says maintenance restores cover, but room06 has no terminal/hold-to-restore target; `cover` only ever decreases (reads −12, nothing else). WHY: A strictly depleting resource with no refill turns the "work to earn the right to be curious" loop into "spend it and then endure the consequences forever," which within a 90s lease mostly means the back half of every node is stealth-harder than the front half for reasons the player can't influence. COST: M — either a hold-target in each node (the verbs already support it: `working` exists for the uplink) or explicitly re-tune cover burn per node length. RISK: Adding a target is new furniture (not a new verb — hold already exists); keep it in the kit families so it doesn't invent visual language.

**4.3 — The guard's investigate trigger ignores whether the fox was actually detectable.**
WHAT: Starting a search pings the guard to investigate whenever the fox is within 150px (`Math.hypot(guard.x-fox.x,guard.y-fox.y)<150 && guard.state==='patrol'`) — even if the fox is fully occluded behind a block or outside the cone. WHY: The fiction is "noise draws attention," but the implementation is "proximity draws attention"; an occluded player who is punished anyway learns that occlusion doesn't matter, undermining the cone's whole teaching. COST: S — require the noise to be *hearable*: scale the trigger radius by whether the guard has line-of-sight (the segment test already exists in `inCone`'s occluder loop). RISK: Slightly easier stealth; compensate by letting the investigate target be the *block*, not the fox's current position, so sloppy players still get found.

**4.4 — When the cone is occluded, the player has no read on where the guard is looking.**
WHAT: The cone is drawn as a lit polygon, but the daemon itself is small and unlit when outside the cone's own light, and the only global signals are the radial vignette and the meter — both scalar, neither directional. WHY: The core stealth decision ("which side of the block is safe?") needs the watcher's *facing*, not just a danger level; a vignette that intensifies from all sides teaches players to flee rather than to route, and fleeing through an unknown cone is how unfair-feeling catches happen. COST: M — a subtle directional tell (guard's eye/LED glow visible past occluder edges, or a faint rim light on the occluder edge the cone is striking — the raycast loop already computes that contact point). RISK: The raycast-per-frame contact marker is the cheapest correct version; adding outline glows to kit sprites would need kit-side changes, so keep the tell procedural.

**4.5 — A catch erases all reading progress in the node.**
WHAT: `enterNode` resets `searched = {}`, so a catch at block 4 of 5 sends the player back to block 1 — while `save.pages` (the persistent high-water mark) is untouched, making the den wall lie about what the fox currently knows. WHY: Repetition of *content already read* is pure tax; the den wall showing 5 lit tiles while the room's blocks are all closed is a continuity break in a game whose whole subject is memory. COST: S — persist `searched` per node on read (it can ride `save.pages`-adjacent state) and restore on entry. RISK: Softens the cost of catching; the intended sting remains via coherence −25 and the escort beat (2.2), and lease pressure still bounds attempts — but playtest that the node doesn't become trivial.

## 5. Long-session comfort

**5.1 — Mid-node progress isn't persisted, so resume replays the node.**
WHAT: `localStorage` keeps shards/flags/pages, but `searched` is session-only; a player who closes Safari mid-node (the *primary device* — iPad Safari tabs get reclaimed aggressively) re-enters at block 1. WHY: For micro-sessions, save/resume fidelity is the product: an interrupted 3-minute node that restarts itself teaches players the game doesn't respect their time, and iPad users close tabs constantly. COST: S — same fix as 4.5, shared implementation. RISK: None beyond 4.5's softening concern.

**5.2 — Coherence resets silently on reload while its corruption effect persists in fiction.**
WHAT: `coherence` starts at 100 every load (it's not in `save`), but the HUD label runs through `corrupt()` — so a player who earned a scrambled label last session gets a pristine meter this session, with no in-fiction acknowledgment. WHY: Every unexplained inconsistency erodes the legibility-as-identity conceit; either the damage persisted or it didn't, and the world should know which. COST: S — persist coherence in `save`, or add a one-line wake line acknowledging repair ("the den mends you between shifts"). RISK: Persisting makes coherence a long-run resource with no visible refill — pair with a den-based restore (the den is already the no-stakes calm zone; this fits its fiction exactly).

**5.3 — Tap ergonomics are mostly right; the walk-back after a mis-tap isn't.**
WHAT: Hitboxes are generous (cache hit test pads by 12–16px; the port/gate radii are 34–40px), y-movement is damped ×0.72, and any movement cancels a probe — all good for thumbs. But a tap that lands on open floor sends the fox walking at 62px/s across up to ~400px (~6s) with no way to see or edit the destination, and a second tap re-targets instantly (fine), while a *hold* does nothing. WHY: On a 480px-wide world scaled to a 10" screen, long silent walks are where attention leaks; the fox's trot animation covers short hops but 6 seconds of autopilot reads as lost input. COST: S — cap tap-to-move distance per tap (tap twice for long trips), or speed up while en route to a tap target. RISK: Purists may want full-tap travel; the second-tap re-target already makes this a soft limit.

**5.4 — Session shape is good; the failure loop is the longest loop.**
WHAT: A clean node run is ~2–3 minutes (5 × 1.2s probes + walks + one 90s candle); a caught run plus full re-read (pre-4.5) plus the escort-less instant restart can stretch well past that while feeling worse. WHY: The candle makes success loops self-limiting; only the failure loop can balloon, and frustration is measured against the *best* run the player has seen. COST: S — after fixes 2.2/4.5 land, time a deliberate failure loop on iPad and confirm it stays under the success-loop length. RISK: None; this is a verification pass, not a change.

## 6. Deliberately NOT recommended

**6.1 — No minimap, node list, or objective tracker.**
The block line, sequence numbers, and the glowing ajar state already encode "what's next" physically; a HUD checklist would duplicate the world and break the knowledge-as-progression rule (Outer Wilds discipline in DESIGN.md's precedents). If players get lost, fix the physical signal (numbers, glow), never add a parallel abstraction.

**6.2 — No extra verbs: no crouch/sprint toggle, no distraction throwables, no "hide" button.**
The verb set (move, look, hold, abort) is contract. Sneak-speed is already automatic (`foxSneakName` when alert or guard-near), which is the right amount: the fox behaves, the player doesn't manage a stance. Any new verb must create a two-reasonable-players decision per the standing rule; a crouch button does not.

**6.3 — No harder fail states: no fragment confiscation on catch, no permanent coherence death, no timer that kills mid-probe.**
The auditor is supervision; escalating it into punishment drifts the fantasy toward the exact guard-dog cliché the design rejects. Confiscation appears on DESIGN.md's open-question list — if it's ever adopted it must be a *conversation* (the auditor files a report), not a swipe.

**6.4 — No numeric readouts for the candle or detection (seconds remaining, % suspicion).**
The lease ring (full/mid/low) and the meter bar are the right diegetic granularity; digits invite optimization play and convert "calm maintenance" into timer anxiety. The corrupting "your clarity" label is the model to follow: quantity expressed as texture.

**6.5 — No catches or aggression in node-a, ever.**
The rate-0 table is correct in *intent* (see 1.3 for making the bark work); do not "fix" node-a fairness by making it dangerous. The initiation room teaches the cone's shape, not its teeth.

**6.6 — No dialogue systems, branching barks, or auditor conversation trees.**
The auditor's one-liners and the fixed intro dialog are the right voice budget: characterful, never a system. Expansion belongs in *more curated lines* (M of content, zero code), not in a dialogue mechanic.

**6.7 — No remapping, gamepad support, or accessibility options beyond the minimum.**
Two inputs (tap + SPACE/E) covering identical actions is the whole matrix the primary device needs; breadth here is surface area to maintain in a single-file prototype. Revisit only when a real player is blocked, not speculatively.

---

*Top priorities if you take only five: 2.1 (remote probe), 4.1 (cover cliff), 3.1 (hint border bug), 1.3 (mute teaching auditor), 4.5/5.1 (mid-node persistence — one fix, two wins).*
