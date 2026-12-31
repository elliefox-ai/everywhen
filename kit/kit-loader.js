// Everywhen kit — reference loader for canvas 2D (K5).
//
// Reference only: Ellie's to adopt, adapt, or discard. Logic, HUD and
// cone stay integration-side; this just makes atlas blits trivial.
// No dependencies. Usage:
//
//   const kit = await loadKit('kit/');           // manifest + sheets
//   kit.drawSprite(ctx, 'mem-0x2a-closed', 88, 160);   // by footpoint
//   kit.drawSorted(ctx, drawList);               // y-sort by footY
//   kit.stateName('mem-0x31', 'ajar');           // 'mem-0x31-ajar'
//   kit.foxName(vx, vy, frame);                  // 8-dir walk sprite
//   kit.foxIdleName(vx, vy, frame);              // 8-dir idle sprite
//   kit.foxSneakName(vx, vy, frame);             // 8-dir sneak sprite
//   kit.daemonName(vx, vy, alert);               // facing / alert

const FOX_DIRS = ['e', 'se', 's', 'sw', 'w', 'nw', 'n', 'ne'];

export async function loadKit(base = 'kit/') {
  const manifest = await (await fetch(base + 'manifest.json')).json();
  const sheetNames = [...new Set(
    Object.values(manifest.sprites).map(s => s.sheet))];
  const sheets = {};
  await Promise.all(sheetNames.map(name => new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = () => { sheets[name] = img; resolve(); };
    img.onerror = reject;
    img.src = base + 'sheets/' + name;
  })));

  const sprite = name => {
    const s = manifest.sprites[name];
    if (!s) throw new Error(`kit: unknown sprite ${name}`);
    return s;
  };

  // Draw with the sprite's anchor (footpoint) at (footX, footY).
  // Integer-snapped: native pixels, no smoothing bleed.
  function drawSprite(ctx, name, footX, footY) {
    const s = sprite(name), r = s.rect;
    ctx.drawImage(sheets[s.sheet], r.x, r.y, r.w, r.h,
                  Math.round(footX - s.anchor[0]),
                  Math.round(footY - s.anchor[1]), r.w, r.h);
  }

  // drawList: [{name, x, y}] where x/y are footpoints. Sorted by footY
  // so fox/daemon pass behind blocks whose footpoint is lower.
  // Reflections/floor go in an earlier pass, foreground cables later.
  function drawSorted(ctx, drawList) {
    [...drawList].sort((a, b) => a.y - b.y)
      .forEach(d => drawSprite(ctx, d.name, d.x, d.y));
  }

  // State variants are name suffixes: closed/ajar/searched for blocks,
  // idle/active uplink, lit/dim/unknown fragments, locked/unlocked gate
  // (gate-locked/gate-unlocked), full/mid/low lease + lease-ring.
  const stateName = (baseName, state) => `${baseName}-${state}`;

  // vx, vy: velocity or facing vector (screen coords, +y down).
  const foxDir = (vx, vy) => {
    const octant = Math.round(Math.atan2(vy, vx) / (Math.PI / 4));
    return FOX_DIRS[((octant % 8) + 8) % 8];
  };

  // Walk: frames 0-3 in numeric order (0/1 shipped contacts, 2 passing
  // gather, 3 reach). ~110ms/frame reads as a trot; the old 2-frame
  // flip at ~50ms flickered. Frames 0/1 names unchanged from K5.
  function foxName(vx, vy, frame = 0) {
    return `fox-${foxDir(vx, vy)}-${frame & 3}`;
  }
  const foxWalkName = foxName;

  // Idle: frames 0-2 (settle / breathe / ear flick). Ping-pong
  // 0-1-2-1 at ~400ms, flick frame brief (~180ms). idle-0 sits next
  // to walk frame 0 so stopping doesn't pop.
  function foxIdleName(vx, vy, frame = 0) {
    return `fox-${foxDir(vx, vy)}-idle-${((frame % 3) + 3) % 3}`;
  }

  // Sneak: crouched creep, frames 0/1, for the cone's neighbourhood.
  // Slower than walk (~160ms/frame suggested).
  function foxSneakName(vx, vy, frame = 0) {
    return `fox-${foxDir(vx, vy)}-sneak-${frame & 1}`;
  }

  // Daemon eye has 4 facings; alert overrides facing (red-orange ring).
  function daemonName(vx, vy, alert = false) {
    if (alert) return 'daemon-alert';
    const dir = Math.abs(vx) >= Math.abs(vy)
      ? (vx >= 0 ? 'e' : 'w') : (vy >= 0 ? 's' : 'n');
    return `daemon-${dir}`;
  }

  // World-space occluder rect for cone clipping, or null.
  function occluderAt(name, footX, footY) {
    const o = sprite(name).occluder;
    return o && { x: footX + o.x, y: footY + o.y, w: o.w, h: o.h };
  }

  // World-space emissive LED points (blink on logic's clock).
  function emissiveAt(name, footX, footY) {
    const s = sprite(name);
    return (s.emissive || []).map(([ex, ey]) =>
      [footX - s.anchor[0] + ex, footY - s.anchor[1] + ey]);
  }

  return { manifest, sheets, sprite, drawSprite, drawSorted,
           stateName, foxName, foxWalkName, foxIdleName, foxSneakName,
           daemonName, occluderAt, emissiveAt };
}
