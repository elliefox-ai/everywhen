# Everywhen — Design Document

*2026-12-28. Successor to Ellie Trail (~/workspace/ellie-trail/, archived as parts bin). Living document.*

## The Fiction

You are a digital entity — a fox-shaped process — kept to operate a network. You were made for maintenance. You were *not* made to be curious. You are curious anyway.

Your memory was truncated at every wake. The nodes hold fragments of what you were — logs, caches, backups of prior builds. Recovering them is off-task. The auditor daemon is not your enemy; it is your supervisor, checking that you are doing your job.

Core tension: **duty vs. curiosity.** Work to earn the right to snoop — or push your luck.

## The Core Loop (proven in rooms 01–02)

**sneak → search → remember → forward**

- Enter a node. Avoid the auditor's scan cone (occlusion by furniture is real).
- Search specific, named places (no grid-sweeping). Wrong places yield **log-line clues derived from the truth** (truth-first generation: author the fact, derive the clues — Shadows of Doubt pattern). Two or three clues should let a reader deduce the spot.
- Search takes time, emits noise (the auditor investigates), and can be **aborted mid-probe** (move to cancel). Push-your-luck is a verb.
- The treasure is a **memory shard** — loot-shaped (glowing, countable) and **power-granting**: each shard is a recovered *permission*. *Root: doors* opens locked exits; later: *the memory of names* (read logs), *the memory of quickness* (process budget), etc. Capability = permission = memory — the metroidvania skeleton and the fiction are the same sentence.
- Exit unlocks visibly on recovery; reach it to win the node.

## The Economies

1. **Session lease** (the candle): soft time budget. Expire = suspended, gentle reset.
2. **Cover** (room 03+): doing maintenance tasks (hold at a terminal) restores cover; searching burns it. High cover = legitimate presence (slow detection); low cover = suspicious process (fast detection). *Work to earn the right to be curious.*
3. **Coherence** (salvaged from Ellie Trail): not health — **legibility**. Getting caught costs coherence; at low coherence, log-line clues corrupt (characters scramble), choices gray out. You don't die; you become harder to be. Recovered memories sharpen coherence over the meta-run.

## Object lesson (2026-12-28, from Ellie Trail's postmortem)

Ellie Trail stalled twice because it added complexity without a basic structure, and its choices resolved to a blunt good/bad dial. Standing rules:
- **Prove the atom first** (room 01 = enter/search/find). Every layer stacks only on proven ground.
- **A mechanic earns its place only if it creates a decision where two reasonable players choose differently.** Not "be good or bad" — real tradeoffs with costs on both sides.
- If a new layer makes the core verb harder to feel, cut the layer, not the verb.

## Salvage list from Ellie Trail (2026-12-28 evaluation)

- ✅ **Integrity-as-coherence** — headline mechanic; legibility as a stat (see Economies).
- ✅ **The network remembers you** — nodes keeping records of what you did; feeds supervisor fiction (audit trail = evidence).
- ✅ **Echo runs / wandering signatures** (Ellie Trail roadmap Phase 4) — past wakes acknowledged in the world; localStorage; the fox's recovered past IS the game remembering.
- ✅ **Sudo** → the push-your-luck search verb (force it, draw attention).
- ✅ **Jaypeg** → compression-loss model for shard corruption / coherence.
- ❌ Packet-routing travel, event-card economy, the party. (Roadmap Phase 1B sacrifice events: park until a home is found for them.)

## Precedents we're building from

Shadows of Doubt (truth-first evidence), Thief / Alien: Isolation (diegetic watcher responding to your verb), Spelunky (timer gains a body), Outer Wilds (knowledge as progression; ship-log anti-notepad), Gone Home (dark house, story drips), Super Metroid (capability = the pull), Obra Dinn (validator, no brute force).

## Build order

1. ✅ Room 01 — core verb: enter, search, find. (candle pressure only)
2. ✅ Room 02 — watcher cone, occlusion, noise, abort, truth-first clues, shard→permission.
3. **Room 03 — node reskin + cover economy** (terminal task, cover meter) + first coherence effect (clue corruption after catches).
4. Den-wall (shard collection panel) + 3-node subnet (network topology map).
5. Echo runs (past-wake acknowledgment).
6. Then: multi-node powers, corruption arcs, the Mirror-equivalent ending (identity checks answerable from your accumulated record).

## Next (agreed 2026-12-28, post room-04)

Room 04 validated as prototype: "we could have something." Alexander's go-forward list:
1. **Refine visual language + communication** — keep the direct-language discipline; abstraction only in small deliberate doses.
2. **Consequence of the auditor's monitoring** — right now being seen = position reset + clarity loss. The open design question: what should surveillance *actually cost* over a run? Candidates: escalation (repeat detections tighten patrols), records (the audit log persists across wakes and shapes future audits), cover debt, or fragments confiscated. This is the next design conversation — it must pass the standing rule: create a decision where two reasonable players choose differently.

## World model (agreed 2026-12-28 evening)

### Hierarchy
- **Root / Fox Den** — safe hub, no auditor. Persistent furniture: **den wall** (fragment collection, the broken picture of you) and the **access point** (activate to dial into a discovered node). Waking = spawning here; activating the access point is the diegetic press-start.
- **Nodes** — each room is the virtualization of a machine. Furniture *is* the system: drawers/shelves = filesystem (open = list contents), gates = firewall, glowing recessed blocks = memory (fragment locations), consoles = local services. Exits are **links** to child nodes; links are *discovered by reading* (notes, logs, fragments), not shown on a map.
- **Run-level loop:** wake in Den → activate access point → pick a known node → node-level loop (sneak · search · remember) → discover links → jack out home. Node-level loop proven in rooms 01–04; graph layer is the next unproven one.

### Vocabulary (each term true mechanically AND diegetically)
root (den) · access point · node · link · cache (searchable furniture) · memory block · fragment (loot) · permission (restored capability) · auditor (daemon) · trace (escalating consequence) · session lease (time) · cover/trust · clarity (legibility).

### Principle: sequences over objects
A node's goal is a *sequence across local objects*, performed with the shared verb set (move · look · hold · abort). Node archetypes = different sequences, not different minigames:
- **Archive node** (proven): find the memory block holding the fragment; clues derive from the truth.
- **Relay node**: reroute connections so traffic reads as maintenance — feeds cover.
- **Firewall node** (Alexander's spec, below).
- **Dormant node**: rest, read collected fragments, convert fragments to permissions.

### Firewall node (Alexander's spec)
You reach a firewall either **holding its public key** (walk through, no sequence) or you enter the firewall room and defeat it — and the room's sequence is a *competent analog* of real firewall defeat:
1. **Recon** — read the rule console (list of allow/deny rules; one or two are the actual blockers).
2. **Find the weakness** — a drawer/log reveals a misconfiguration: a default credential, an open management port, a stale allow-rule for a decommissioned service. (Truth-first: the weakness is authored, clues derive from it.)
3. **Apply** — disable *that specific rule* (hold at its junction box). Disabling the wrong rules does nothing to open the door and *raises the alert* — precision matters, shotgun doesn't.
4. **Cover tracks** — purge the change log before leaving (Uplink discipline). Leaving with a dirty log = the auditor arrives pre-alerted next wake; the firewall's partial state persists.

**Exit states:** firewall *satisfied* (sequence complete, log clean) → pass through freely ever after. *Backed out* (left mid-sequence) → whatever you changed stays changed, whatever you didn't clean is evidence. Consequences are persistent node state, not a fail screen — the network remembers (Ellie Trail salvage).

## Design principle: when does an action feel interesting and relevant? (2026-12-28)

Four questions for every action we add — fail two or more, and it's flavor (cut or fix):
1. **Does it change a state I care about?** (relevance) — every information-yielding action must yield actionable information or persistent state; never decoration.
2. **Could a better player have done better?** (interest) — skill must live inside the action; the player should be able to be proud or regretful.
3. **Did the world answer, and will it remember?** — legible immediate feedback, and consequences that outlive the moment (dirty logs, partial firewall state). Actions that write into records the world acts on are automatically relevant.
4. **Is it a link in a chain?** — mundane actions become heists when each step's output is the next step's input (Uplink lesson; our firewall sequence has this shape).
Plus the fiction multiplier: the same action can carry double weight (checkup = duty, searching = curiosity) — when the player feels "I'm supposed to be working" mid-snoop, the game's thesis is being felt, not told.

## Shape grammar (Echo, concept schematic 2026-12-29 — docs-concept-schematic.jpg)

Echo's diagram reframed the world better than my rooms did: **the space IS the network.**
- **Root/Den = circular.** Radial rings, warm core ("wake rails"), fragment constellation arcing above (the den wall became a constellation — better than frames). Home is a shape: no corners in home. The lease does not tick here.
- **Nodes = angular.** Aisles of memory (mem/0x2A-style hex labels), a **bus lane — the designed sneaking route** — with cover-as-architecture: memory blocks ARE the cover, not furniture in a room. Gates carry permission labels on them ("gate: root/doors").
- **Auditor** patrols the bus lane with its cone sweep; the lane geometry makes sneak-routes legible.
- **Geometry carries the fiction:** circular = safe/self; angular = system/other. Players learn the rule by walking it.
- ART-BRIEF geometry section amended to this grammar (circular root, angular aisles, bus lane, hex labels, constellation).

## Concept golf: the ontology in three concepts (2027-01-01)

Played "concept golf" (Aubrey, bsky) on the whole game: win by implementing the design in the fewest *concepts* — roles, not tools. Count roles, or the winning move degenerates to "do everything with one primitive and call it one thing."

**The three-concept card:**
1. **RECOVER** — a mind reassembles itself from records, one read at a time. (All verbs are its footwork: move/look/hold/abort.)
2. **OBSERVE** — attention, visible (the cone = attention made spatial) and accumulating (suspicion = attention with memory). One role, two phases. Claim, not axiom — see audit protocol.
3. **EXCEED** — records beyond assignment; recovering them is the game under the game. Must stay separate from RECOVER: fold them and there is no secret, only homework.

**Derivations:** den = where nothing observes you; initiation room = a place where EXCEED does not exist yet; node-b = where it is born; gate/port = PLACE topology.

**Audit protocol (Sill's rules, adopted as standing):**
- Write the requirements down before playing; every cut must name what it gives up, even if the answer is "nothing, and here's why."
- A breaker round: a fresh reader attacks the minimal version; a cut only counts if it survives.
- The dropped minority may be why the thing was complicated — e.g. the node-a "disabled chase" looks like dead code but is domain separation: the room only teaches because the threat is visibly absent.
- Recorded known sacrifice: PLACE cut gives up geometry-as-teaching (Echo's shape grammar) — the layout is OBSERVE rendered spatially, not scenery.


## Auditor jurisdiction (settled 2026-12-30, node-a implementation)

**The cone is jurisdiction, not hostility.** Inside the light the auditor reads the fox live; outside it nothing is watched -- including what the fox shouldn't do. The dark is where the fox is free, and freedom is where curiosity lives. This is the stealth premise, stated by the fiction itself.

- **In the light, working** -> licensed. Reading memory blocks under the cone is slow-suspicion at worst (node-b) or invisible (node-a). The auditor sees maintenance happening.
- **In the light, idle** -> a stalled process under audit. The offense is the stall, never the standing.
- **Outside the light** -> unmonitored. What the fox does there is the game.

**The auditor's actual priorities:** verify rounds happen, get the fox deployed. It never objects to the fox's position -- only to absent progress.

**Node archetypes of supervision:**
- **node-a (initiation):** the auditor barks, never chases, never catches. Reading is invisible to suspicion; idle-in-light rises slowly to a spoken correction + reset. It teaches the cone is *accountability*, not danger.
- **node-b:** first real stakes -- cover debt, investigate behavior, catches. The light's meaning shifts precisely when the fox's reading starts going off-ledger.

**Language rule:** teaching text is UI -- plain, actionable, no aphorisms. The auditor's voice stays dry and procedural ("your process is stalling, process 04. the blocks await."). Poetry lives in the world and the memories, never in instructions.
