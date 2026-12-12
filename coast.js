const scenery = ['cloud-0', 'cloud-1', 'beacon', 'village', 'sail', 'bush-0', 'bush-1'];

function coastRenderer(ctx, art) {
  const tau = Math.PI * 2;
  const wrap = (x, width) => x - width * Math.floor(x / width);
  let width, height, horizon, verge, unit, background;
  let seed = 8231;

  function random() {
    seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
    return seed / 4294967296;
  }

  const waves = Array.from({length: 135}, () => ({
    x: random(), y: random(), length: random(), phase: random() * tau
  }));
  const flecks = Array.from({length: 275}, () => ({
    x: random(), y: random(), length: random(), light: random() < .54
  }));

  function gradient(y1, y2, stops) {
    const result = ctx.createLinearGradient(0, y1, 0, y2);
    stops.forEach(([pos, color]) => result.addColorStop(pos, color));
    return result;
  }

  function layout(w, h, roadY) {
    width = w;
    height = h;
    unit = Math.min(height, width * 1.13);
    verge = roadY;
    horizon = verge - unit * .174;
    background = gradient(0, h, [
      [0, '#62c4fb'], [horizon / h * .52, '#94defe'], [horizon / h, '#ddf7fc'],
      [horizon / h, '#59c9ea'], [(horizon + verge) / (2 * h), '#42d7e0'], [verge / h, '#89ece1'],
      [verge / h, '#f1c997'], [1, '#ffe2b1']
    ]);
  }

  function sprite(name, x, bottom, w, h, opacity = 1) {
    ctx.globalAlpha = opacity;
    ctx.drawImage(art[name], x - w / 2, bottom - h, w, h);
    ctx.globalAlpha = 1;
  }

  function drift(origin, distance, span) {
    return wrap(origin * width - distance + span / 2, width + span) - span / 2;
  }

  function sky(time) {
    const cloudLine = Math.min(horizon, unit * .46);
    const clouds = [
      [.018, .23, .36, .96], [.25, .44, .17, .8], [.478, .64, .145, .85],
      [.709, .49, .265, .94], [.996, .19, .426, .97], [.411, .125, .21, .86],
      [.846, .113, .19, .85], [.153, .067, .24, .83]
    ];
    clouds.forEach(([x, y, size, alpha], i) => {
      const w = size * unit;
      const cx = drift(x, time * (.0025 + .008 * size) * unit, w);
      sprite('cloud-' + i % 2, cx, horizon - y * cloudLine, w, w * (.39 + (i % 3) * .028), alpha);
    });

    const gap = Math.min(.067 * width, .115 * unit);
    const flockX = drift(.392, time * .009 * unit, gap * 4);
    for (const [x, y, size, phase] of [[0, .665, 1, 0], [-.62, .556, .68, 1], [.84, .746, .75, 2]]) {
      const birdSize = .023 * unit * size;
      const flap = .25 + .16 * Math.sin(time * 2.86 + phase);
      ctx.save();
      ctx.translate(flockX + gap * x, horizon - cloudLine * y + Math.sin(time + phase) * .004 * unit);
      ctx.scale(birdSize, birdSize);
      ctx.rotate(-.11 + Math.sin(time * .7 + phase) * .09);
      ctx.fillStyle = '#fffefa';
      ctx.beginPath();
      ctx.moveTo(-1, -flap);
      ctx.quadraticCurveTo(-.39, -flap - .09, 0, -.01);
      ctx.quadraticCurveTo(.31, -flap - .12, 1, -flap * 1.2);
      ctx.quadraticCurveTo(.31, -.09, 0, .26);
      ctx.quadraticCurveTo(-.43, -.121, -1, -flap);
      ctx.fill();
      ctx.restore();
    }
  }

  function hills(time) {
    for (const [depth, color] of [[0, '#a8deec'], [1, '#88d0dc']]) {
      ctx.fillStyle = color;
      ctx.beginPath();
      ctx.moveTo(-1, horizon + 1);
      for (let i = -2; i <= 85; i++) {
        const x = width * i / 82;
        const t = x / unit * 6 + time * .013 + depth * 3;
        const ridge = .048 + .026 * Math.sin(t * 1.25) + .022 * Math.cos(t * 2.8) + .008 * Math.sin(t * 6.6);
        ctx.lineTo(x, horizon - (ridge - depth * .037) * unit);
      }
      ctx.lineTo(width + 1, horizon + 1);
      ctx.closePath();
      ctx.fill();
    }
  }

  function sparkle(x, y, r) {
    ctx.beginPath();
    ctx.moveTo(x, y - r);
    ctx.quadraticCurveTo(x + r * .11, y, x + r * .9, y);
    ctx.quadraticCurveTo(x + r * .11, y, x, y + r);
    ctx.quadraticCurveTo(x - r * .11, y, x - r * .9, y);
    ctx.quadraticCurveTo(x - r * .11, y, x, y - r);
    ctx.fill();
  }

  function sea(time) {
    ctx.fillStyle = '#effffb';
    for (const wave of waves) {
      const x = drift(wave.x, time * unit * (.013 + wave.y * .045), .105 * unit);
      const y = horizon + wave.y * (verge - horizon);
      const shine = .5 + .5 * Math.sin(time * 2.37 + wave.phase);
      const length = (.004 + wave.length ** 2 * .073) * unit;
      ctx.globalAlpha = .17 + shine * .54;
      ctx.fillRect(x - length / 2, y, length, (.001 + wave.y * .002) * unit);
      if (wave.length < .088) {
        ctx.globalAlpha = .92;
        sparkle(x, y, unit * (.003 + .008 * shine));
      }
    }
    ctx.globalAlpha = 1;
    for (const [name, origin, y, w, h, opacity] of [
      ['village', .045, .019, .465, .136, .79],
      ['beacon', .933, .023, .341, .204, .92]
    ]) {
      const x = drift(origin, time * unit * .0054, unit * .465);
      const bottom = horizon + y * unit;
      sprite(name, x, bottom, w * unit, h * unit, opacity);
      ctx.fillStyle = '#d4ffff';
      ctx.fillRect(x - w * unit * .49, bottom - .5, unit * w * .96, unit * .0026);
    }

    const boatX = drift(.351, time * .015 * unit, unit * .131);
    const boatY = horizon + (.089 + .0024 * Math.sin(time * 2.16)) * unit;
    sprite('sail', boatX, boatY, unit * .105, unit * .105, .96);
    ctx.fillStyle = 'rgba(247,255,255,.9)';
    ctx.beginPath();
    ctx.ellipse(boatX, boatY, .059 * unit, .0025 * unit, 0, 0, tau);
    ctx.fill();
  }

  function railing(time) {
    const u = unit;
    const spacing = .228 * u;
    const offset = wrap(time * u * .377, spacing);
    const top = verge - u * .084;
    ctx.fillStyle = '#8bd586';
    ctx.fillRect(0, verge - .012 * u, width, .020 * u);
    const post = gradient(top, verge, [[0, '#d1e0df'], [.26, '#fffdf3'], [1, '#d7ded8']]);
    for (let x = -offset; x < width + 8; x += spacing) {
      ctx.fillStyle = post;
      ctx.fillRect(x, top, u * .014, u * .085);
      ctx.fillStyle = '#92b9c4';
      ctx.fillRect(x + .011 * u, top, .0047 * u, u * .085);
      ctx.fillStyle = '#ecf1ea';
      ctx.fillRect(x - .002 * u, top - u * .005, .019 * u, u * .008);
    }
    for (const y of [top, verge - .049 * u]) {
      const thickness = y === top ? .015 * u : .009 * u;
      ctx.fillStyle = gradient(y, y + thickness, [
        [0, '#ffffff'], [.45, '#fffdf1'], [.72, '#e5e9df'], [1, '#a5c5cb']
      ]);
      ctx.fillRect(0, y, width, thickness);
    }

    const step = .442 * u;
    for (let i = -2; i < width / step + 2; i++) {
      const k = i + Math.floor(time * u * .377 / step);
      const x = i * step - wrap(time * u * .377, step);
      const w = (.284 + .085 * Math.sin(k * 27)) * u;
      sprite('bush-' + (k & 1), x, verge + .014 * u, w, w * .31);
    }
    ctx.fillStyle = gradient(verge, verge + .016 * u, [[0, '#fff9dc'], [.54, '#fff0cb'], [.55, '#e2be96'], [1, '#d9ad7a']]);
    ctx.fillRect(0, verge, width, u * .016);
  }

  function road(time) {
    const u = unit;
    const depth = height - verge;
    const edgeY = height - .064 * u;
    const step = .397 * u;
    ctx.fillStyle = 'rgba(255,251,225,.9)';
    ctx.fillRect(0, verge + .032 * u, width, .005 * u);
    ctx.fillRect(0, edgeY - .01 * u, width, .008 * u);
    for (let x = -wrap(time * .681 * u, step); x < width; x += step) {
      ctx.fillRect(x, verge + depth * .59, step * .52, u * .012);
    }
    for (const dot of flecks) {
      const x = drift(dot.x, time * u * (.41 + dot.y * .42), u * .032);
      const y = verge + .016 * u + dot.y * depth;
      ctx.fillStyle = dot.light ? 'rgba(255,252,210,.5)' : 'rgba(181,113,68,.15)';
      ctx.fillRect(x, y, (.0027 + dot.length ** 3 * .016) * u, (.001 + dot.y * .0023) * u);
    }
  }

  function foreground(time) {
    const u = unit;
    const edge = height - .044 * u;
    ctx.fillStyle = gradient(edge, height, [[0, '#c7e958'], [.35, '#98d947'], [1, '#60c347']]);
    ctx.fillRect(0, edge, width, height - edge);
    const step = .338 * u;
    for (let i = -1; i < width / step + 2; i++) {
      const k = i + Math.floor(time * u * .826 / step);
      const x = i * step - wrap(time * u * .826, step);
      const w = (.508 + .063 * Math.cos(k * 18.3)) * u;
      sprite('bush-' + (k & 1), x, height + .086 * u, w, w * .324);
    }
  }

  function draw(time) {
    ctx.fillStyle = background;
    ctx.fillRect(0, 0, width, height);
    sky(time);
    hills(time);
    sea(time);
    railing(time);
    road(time);
    foreground(time);
  }

  return { layout, draw };
}
