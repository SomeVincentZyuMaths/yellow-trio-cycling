const canvas = document.querySelector('#scene');
const ctx = canvas.getContext('2d', { alpha: false });
const notice = document.querySelector('#notice');
const pause = document.querySelector('#pause');
const speed = document.querySelector('#speed');
const sound = document.querySelector('#sound');
const fullscreen = document.querySelector('#fullscreen');
const modes = Array.from(document.querySelectorAll('[data-mode]'));
const controls = document.querySelector('.controls');
const tabs = [...document.querySelectorAll('[data-version]')];
const stage = document.querySelector('#stage');
const art = {};
const coast = coastRenderer(ctx, art);
const streetArt = {};
const street = streetRenderer(ctx, streetArt);
const team = [
  { id: 'niulai', name: '牛来', phase: .06, rpm: 47, spread: -1 },
  { id: 'naiwa', name: '奶娃', phase: .67, rpm: 48, spread: 1 },
  { id: 'feidudu', name: '肥嘟嘟', phase: .32, rpm: 49, spread: 0 }
];

let chosen = 'all';
let version = 'model';
const versions = {
  model: {
    location: '海边',
    images: scenery.concat(team.flatMap(rider => [rider.id + '-0', rider.id + '-1'])),
    folder: '',
    art
  },
  imagen: { location: '胡同', images: streetAssets, folder: 'imagen/', art: streetArt }
};
let loadNumber = 0;
let playing = true;
let loaded = false;
let width, height, ground, unit, portrait, clearance;
let clock = 0;
let speedIndex = 0;
let lastTime = 0;
let request = 0;
let timer = 0;
let fade = 1;
let from = [];
const rates = [1, 1.5, 2, .5];
const mix = (a, b, t) => a + (b - a) * t;
const clamp = x => Math.max(0, Math.min(1, x));

function loadImage(name, collection, folder) {
  return new Promise((resolve, reject) => {
    const image = new Image();
    image.onload = () => {
      collection[name] = image;
      resolve();
    };
    image.onerror = reject;
    image.src = './assets/' + folder + name + '.webp';
  });
}

function layout() {
  width = canvas.clientWidth;
  height = canvas.clientHeight;
  if (width === 0 || height === 0) return;
  const scale = Math.min(window.devicePixelRatio || 1, 2, 2560 / Math.max(width, height));
  canvas.width = Math.round(width * scale);
  canvas.height = Math.round(height * scale);
  ctx.setTransform(canvas.width / width, 0, 0, canvas.height / height, 0, 0);
  unit = Math.min(height, width * 1.13);
  portrait = clamp((1.05 - width / height) / .49);
  ground = Math.min(height * .814, controls.getBoundingClientRect().top - unit * .029);
  clearance = tabs[0].getBoundingClientRect().bottom + Math.min(21, unit * .03);
  const verge = Math.max(.24 * height, ground - unit * mix(.236, .636, portrait));
  coast.layout(width, height, verge);
  street.layout(width, height, verge + .035 * unit);
  fade = 1;
  schedule();
}

function position(rider) {
  const solo = chosen !== 'all';
  const lead = !rider.spread;
  const live = version === 'imagen';
  const widthRatio = live ? mix(.392, .738, portrait) : mix(.485, .819, portrait);
  const groupHeight = Math.min(height * .662, width * widthRatio, ground - clearance);
  const soloHeight = Math.min(ground - clearance, width * (live ? 1.08 : 1.25));
  const sideRatio = live ? mix(.865, .68, portrait) : mix(.87, .769, portrait);
  const size = solo ? soloHeight : groupHeight * (lead ? 1 : sideRatio);
  const spread = Math.min(width * mix(.285, .272, portrait), height * .552);
  const stagger = Math.min(mix(.063, .482, portrait) * unit, ground - clearance - groupHeight * sideRatio);
  const side = solo && chosen === rider.id ? 0 : rider.spread;
  const sway = Math.sin(clock * 1.12 + rider.phase * Math.PI * 2);
  const visible = !solo || chosen === rider.id;
  return {
    x: width / 2 + side * spread + sway * size * .012,
    y: ground - Math.abs(side) * stagger + Math.cos(clock * 1.3 + rider.phase * 7) * size * .004,
    size: (visible ? size : groupHeight * .8) * (rider.id === 'naiwa' && solo && !live ? 1.085 : 1),
    opacity: visible ? 1 : 0
  };
}

function currentPose(rider, index) {
  const target = position(rider);
  if (fade === 1) return target;
  const t = fade * fade * (3 - 2 * fade);
  const start = from[index];
  const opacity = target.opacity ? clamp(t * 1.7 - .7) : clamp(t * 2);
  return {
    x: mix(start.x, target.x, t),
    y: mix(start.y, target.y, t),
    size: mix(start.size, target.size, t),
    opacity: mix(start.opacity, target.opacity, opacity)
  };
}

function shadow(x, y, rx, ry, density) {
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(.1);
  ctx.scale(rx, ry);
  const shade = ctx.createRadialGradient(0, 0, 0, 0, 0, 1);
  shade.addColorStop(0, 'rgba(100,58,42,' + density + ')');
  shade.addColorStop(.51, 'rgba(136,72,40,' + density * .58 + ')');
  shade.addColorStop(1, 'rgba(149,76,42,0)');
  ctx.fillStyle = shade;
  ctx.fillRect(-1, -1, 2, 2);
  ctx.restore();
}

function drawRider(rider, pose) {
  const { x, y, size, opacity } = pose;
  if (!opacity) return;
  ctx.globalAlpha = opacity;
  const w = size * 576 / 832;
  const foot = y - size * .98;
  const frame = Math.floor(32 * (clock * rider.rpm / 60 + rider.phase)) % 32;
  const sheet = art[rider.id + '-' + Math.floor(frame / 16)];
  shadow(x + w * .05, y - size * .02, w * .62, size * .047, .29);
  shadow(x - w * .286, y - size * .04, w * .168, size * .012, .47);
  shadow(x + w * .277, y, w * .168, size * .012, .47);
  ctx.drawImage(sheet, frame % 4 * 576, Math.floor(frame / 4) % 4 * 832, 576, 832,
    x - w / 2, foot, w, size);
  ctx.globalAlpha = 1;
}

function render(now) {
  request = 0;
  const elapsed = now - lastTime;
  const frameTime = document.hasFocus() || fade < 1 ? 1000 / 32 : 125;
  if (playing && lastTime && elapsed < frameTime - 1) {
    timer = setTimeout(() => {
      timer = 0;
      schedule();
    }, Math.max(0, frameTime - elapsed - 10));
    return;
  }
  const dt = lastTime ? Math.min(.2, elapsed / 1000) : 0;
  lastTime = now;
  if (playing) clock += dt * rates[speedIndex];
  fade = Math.min(1, fade + dt / .41);
  const live = version === 'imagen';
  (live ? street : coast).draw(clock);
  team.forEach((rider, index) => {
    const pose = currentPose(rider, index);
    if (live) street.rider(rider, pose, clock);
    else drawRider(rider, pose);
  });
  if (playing || fade < 1) schedule();
}

function schedule() {
  if (loaded && !request && !timer && !document.hidden) request = requestAnimationFrame(render);
}

function label(button, value) {
  button.title = value;
  button.setAttribute('aria-label', value);
}

function describeScene() {
  const member = team.find(rider => rider.id === chosen);
  const place = version === 'imagen' ? '北京胡同里' : '海边';
  canvas.setAttribute('aria-label', (member?.name || '牛来、肥嘟嘟和奶娃一起') + '在' + place + '骑自行车');
}

function selectRider(mode) {
  if (chosen === mode) return;
  from = team.map(currentPose);
  chosen = mode;
  fade = 0;
  describeScene();
  for (const button of modes) button.setAttribute('aria-pressed', button.dataset.mode === chosen);
  lastTime = 0;
  schedule();
  ring();
}

for (const button of modes) button.addEventListener('click', () => selectRider(button.dataset.mode));

async function switchVersion(tab) {
  const next = tab.dataset.version;
  const scene = versions[next];
  const currentLoad = ++loadNumber;
  notice.hidden = true;
  if (next === version && loaded) return;
  const loading = setTimeout(() => {
    if (currentLoad !== loadNumber) return;
    notice.textContent = '正在加载' + scene.location + '骑行…';
    notice.hidden = false;
  }, 350);
  try {
    scene.loading ??= Promise.all(scene.images.map(name => loadImage(name, scene.art, scene.folder)));
    await scene.loading;
  } catch {
    scene.loading = null;
    if (currentLoad === loadNumber) {
      notice.textContent = scene.location + '素材加载失败，点击版本标签重试';
      notice.hidden = false;
    }
    return;
  } finally {
    clearTimeout(loading);
  }
  if (currentLoad !== loadNumber) return;
  loaded = true;
  notice.hidden = true;
  version = next;
  for (const option of tabs) {
    option.setAttribute('aria-selected', option === tab);
    option.tabIndex = option === tab ? 0 : -1;
  }
  stage.setAttribute('aria-labelledby', tab.id);
  for (const image of controls.querySelectorAll('[data-character]')) {
    const id = image.dataset.character;
    const path = './assets/' + scene.folder + id + (version === 'imagen' ? '-face' : '') + '.webp';
    if (image.getAttribute('src') !== path) image.src = path;
  }
  describeScene();
  fade = 1;
  lastTime = 0;
  schedule();
}

tabs.forEach((tab, i) => {
  tab.addEventListener('click', () => switchVersion(tab));
  tab.addEventListener('keydown', event => {
    if (!['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return;
    event.preventDefault();
    let target = tabs[1 - i];
    if (event.key === 'Home') target = tabs[0];
    if (event.key === 'End') target = tabs[1];
    target.focus();
    switchVersion(target);
  });
});

pause.addEventListener('click', () => {
  playing = !playing;
  pause.classList.toggle('paused', !playing);
  label(pause, playing ? '暂停骑行' : '继续骑行');
  lastTime = 0;
  updateWaves();
  schedule();
});

speed.addEventListener('click', () => {
  speedIndex = (speedIndex + 1) % rates.length;
  const value = rates[speedIndex];
  speed.textContent = value + '×';
  label(speed, '骑行速度 ' + value + ' 倍，点击换速');
  ring();
});

document.addEventListener('visibilitychange', () => {
  lastTime = 0;
  updateWaves();
  if (document.hidden) {
    cancelAnimationFrame(request);
    clearTimeout(timer);
    timer = 0;
    request = 0;
  } else schedule();
});

fullscreen.hidden = !document.fullscreenEnabled;
fullscreen.addEventListener('click', async () => {
  try {
    if (document.fullscreenElement) await document.exitFullscreen();
    else await document.documentElement.requestFullscreen();
  } catch {
    notice.textContent = '当前窗口无法全屏，请在浏览器中打开';
    notice.hidden = false;
    setTimeout(() => { notice.hidden = true; }, 2500);
  }
});
document.addEventListener('fullscreenchange', () => label(fullscreen, document.fullscreenElement ? '退出全屏' : '全屏'));

// A filtered loop of soft surf and the two bright notes of a bicycle bell.
let audio, waves, master;
let audible = false;
function createAudio() {
  audio = new AudioContext();
  master = audio.createGain();
  master.gain.value = 0;
  master.connect(audio.destination);
  const buffer = audio.createBuffer(1, audio.sampleRate * 8, audio.sampleRate);
  const data = buffer.getChannelData(0);
  for (let i = 0; i < data.length; i++) {
    data[i] = (Math.random() - .5) * (.8 + .35 * Math.cos(i / data.length * Math.PI * 4));
  }
  const surf = audio.createBufferSource();
  surf.buffer = buffer;
  surf.loop = true;
  const filter = audio.createBiquadFilter();
  filter.type = 'lowpass';
  filter.frequency.value = 660;
  waves = audio.createGain();
  waves.gain.value = 0;
  surf.connect(filter).connect(waves).connect(master);
  surf.start();
}

function updateWaves() {
  if (!audio) return;
  master.gain.setTargetAtTime(audible && !document.hidden ? 1 : 0, audio.currentTime, .04);
  waves.gain.setTargetAtTime(playing ? .26 : 0, audio.currentTime, .2);
}

function ring() {
  if (!audible) return;
  for (const [delay, volume] of [[0, .095], [.155, .065]]) {
    for (const [frequency, gain] of [[1340, 1], [2750, .33], [3670, .16]]) {
      const tone = audio.createOscillator();
      const envelope = audio.createGain();
      const start = audio.currentTime + delay;
      tone.frequency.value = frequency;
      envelope.gain.setValueAtTime(0, start);
      envelope.gain.linearRampToValueAtTime(gain * volume, start + .006);
      envelope.gain.exponentialRampToValueAtTime(.00001, start + .91);
      tone.connect(envelope).connect(master);
      tone.start(start);
      tone.stop(start + .94);
    }
  }
}

sound.hidden = !window.AudioContext;
sound.addEventListener('click', async () => {
  if (!audio) createAudio();
  if (audio.state === 'suspended') await audio.resume();
  audible = !audible;
  updateWaves();
  sound.setAttribute('aria-pressed', audible);
  label(sound, audible ? '关闭声音' : '开启声音');
  ring();
});

new ResizeObserver(layout).observe(canvas);
layout();
switchVersion(tabs[0]);
