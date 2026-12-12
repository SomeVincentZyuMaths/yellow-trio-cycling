const streetAssets = ['hutong', 'wheel', 'bike', 'niulai', 'feidudu', 'naiwa',
  'niulai-legs', 'feidudu-legs', 'naiwa-legs', 'niulai-face', 'feidudu-face', 'naiwa-face'];

function streetRenderer(ctx, art) {
  let width, height, curb, unit;

  function layout(w, h, roadY) {
    width = w;
    height = h;
    unit = Math.min(h, w * 1.13);
    curb = roadY;
  }

  function draw(time) {
    const scene = art.hutong;
    const skyline = Math.round(scene.height * .684);
    const span = Math.round(curb * scene.width / skyline);
    const start = -(time * .314 * unit % span);
    for (let x = start; x < width; x += span) {
      ctx.drawImage(scene, 0, 0, scene.width, skyline, x, 0, span + 1, curb + 1);
      ctx.drawImage(scene, 0, skyline, scene.width, scene.height - skyline,
        x, curb, span + 1, height - curb);
    }
  }

  function castShadow(x, y, w, h, intensity) {
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(w, h);
    const shade = ctx.createRadialGradient(0, 0, 0, 0, 0, 1);
    shade.addColorStop(0, 'rgba(31, 18, 15, ' + intensity + ')');
    shade.addColorStop(.5, 'rgba(35, 21, 15, ' + intensity * .55 + ')');
    shade.addColorStop(1, 'rgba(39, 24, 16, 0)');
    ctx.fillStyle = shade;
    ctx.fillRect(-1, -1, 2, 2);
    ctx.restore();
  }

  function wheel(hub, turn) {
    ctx.save();
    ctx.translate(hub, 605);
    ctx.rotate(turn);
    ctx.drawImage(art.wheel, -95, -95);
    ctx.fillStyle = '#fcb634';
    ctx.beginPath();
    ctx.ellipse(77, 0, 5, 10, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  function pedal(sheet, frame, back) {
    const angle = frame * Math.PI / 16;
    const dx = back ? -19 : 0;
    const dy = back ? -7 : 0;
    const x = 350 + 45 * Math.cos(angle) + dx;
    const y = 618 + 45 * Math.sin(angle) + dy;
    ctx.save();
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(341, 625);
    ctx.lineTo(x, y + 6);
    ctx.lineWidth = 13;
    ctx.strokeStyle = '#645952';
    ctx.stroke();
    ctx.lineWidth = 7;
    ctx.strokeStyle = '#d8c7ad';
    ctx.stroke();
    ctx.fillStyle = '#483423';
    ctx.fillRect(x - 25, y - 1, 50, 10);
    ctx.fillStyle = '#ffa828';
    ctx.fillRect(x - 16, y + 2, 31, 4);
    if (back) {
      // The far thigh sits behind the saddle and the rider.
      ctx.beginPath();
      ctx.rect(191, 429, 335, 291);
      ctx.clip();
    }
    ctx.drawImage(sheet, frame % 8 * 320, Math.floor(frame / 8) * 384, 320, 384,
      160 + dx, 320 + dy, 320, 384);
    ctx.restore();
  }

  function rider(member, pose, clock) {
    const { x, y, size, opacity } = pose;
    if (opacity <= 0) return;
    const phase = clock * member.rpm / 60 + member.phase;
    const turn = phase * 2 * Math.PI;
    const frame = Math.floor(phase * 32) % 32;
    const legs = art[member.id + '-legs'];
    ctx.save();
    ctx.globalAlpha = opacity;
    ctx.translate(x, y);
    ctx.scale(size / 724, size / 724);
    ctx.translate(-377, -717);
    castShadow(434, 721, 377, 32, .48);
    for (const hub of [193, 562]) castShadow(hub, 716, 86, 10, .86);

    pedal(legs, (frame + 16) % 32, true);
    for (const hub of [193, 562]) wheel(hub, turn * 1.5);
    ctx.drawImage(art.bike, 0, 0);
    ctx.save();
    ctx.translate(490, 417);
    ctx.rotate(Math.sin(turn) * .012);
    ctx.drawImage(art[member.id], -490, -417 + Math.sin(turn * 2) * 2.7);
    ctx.restore();
    pedal(legs, frame, false);
    ctx.restore();
  }

  return { layout, draw, rider };
}
