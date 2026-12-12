# 黄色三幻神 · 一起骑

[在线骑行 · GitHub Pages](https://somevincentzyumaths.github.io/yellow-trio-cycling/)

牛来、肥嘟嘟和奶娃默认一起出发。点底部头像可以跟着某一位单独骑，再点「一起骑」回到三人队伍。顶部切换版本时会保留角色选择、速度和暂停状态。

- **3D 建模版**沿海边公路骑行。角色、自行车和沿途景物由 Blender 建模，浏览器播放每位角色一圈 32 帧的预渲染动画。
- **Imagen 版**穿过北京胡同。角色和街景由 GPT Image 分别生成，网页分层合成上身、双腿、脚踏、车架和车轮。

左下角暂停或继续，右下角按 1×、1.5×、2×、0.5× 循环换速。右上角可以开关声音和全屏。页面失去焦点时会降到约 8 帧/秒，隐藏后停止绘制。

## 参考图

两版都以**第 4 张**为主要造型依据。牛来的脸窄、眼皮低，尖角向上弯，口鼻偏粉紫。肥嘟嘟有一对圆头长耳，口鼻向前收拢，鼻头呈红棕色。奶娃没有耳朵，绿眼圈和细线嘴下方是连成一体的圆肚子。页面统一使用「肥嘟嘟」这个称呼。

| 1 · 五官近景 | 2 · 正面站姿 |
| :---: | :---: |
| [<img src="docs/reference/01-faces.png" alt="三位角色的自拍近景" width="195">](docs/reference/01-faces.png) | [<img src="docs/reference/02-lineup.png" alt="奶娃、牛来和肥嘟嘟的正面站姿" width="260">](docs/reference/02-lineup.png) |
| 对照眉眼、嘴唇和鼻头的颜色与位置 | 对照头身比、腹部轮廓和手脚形状 |
| **3 · 胡同骑行** | **4 · 主要造型参考** |
| [<img src="docs/reference/03-cycling.png" alt="三位角色在树荫下骑车" width="175">](docs/reference/03-cycling.png) | [<img src="docs/reference/04-proportions.png" alt="主参考图中奶娃、牛来和肥嘟嘟的体形与表情" width="215">](docs/reference/04-proportions.png) |
| 参考握把姿势、黄色自行车和胡同光影 | 以此图确定面部神态、角和耳朵的轮廓、躯干比例 |

## 本地预览

在项目根目录用 Python 3 运行以下命令，然后打开 [本地预览](http://127.0.0.1:33333/)。默认端口为 `33333`，按 Ctrl+C 停止服务。

```sh
python preview.py
```

网页直接读取 `assets/` 中的 WebP 文件。静态托管时将 `index.html`、`style.css`、`ride.js`、`coast.js`、`imagen.js` 和 `assets/` 放在同一目录。

## 动画素材

- 建模版由 `art/render.py` 和 `art/coast.py` 在 Blender 中渲染，`art/pack.py` 用 Pillow 把同一输出目录中的角色帧、头像和沿海景物打包为 WebP。
- Imagen 版使用 `image_gen.py` 命令行工具的图像编辑模式和 `gpt-image-2` 模型。角色原图保存在 [riders.png](art/source/riders.png)，背景原图保存在 [hutong.png](art/source/hutong.png)。安装 Pillow、NumPy 和 OpenCV 后，运行 `python art/imagen.py` 可根据这两张原图重新生成 `assets/imagen/`。分层蒙版和关节位置与原图对应，更换原图时需要同步调整。

<details>
<summary>查看 Imagen 版的两段生成提示词</summary>

### 骑行角色

输入图按上方 1 至 4 的顺序排列。

> Create a production cutout sheet of the three reference characters riding bicycles. The first four input images are character references, NOT source layouts to reproduce. Image 4 is the main identity reference for facial structure, eyes, bodies and proportions, image 1 for the faces up close, image 2 for the full body shapes, image 3 for riding posture and bicycle details. High fidelity to these exact three quirky, slightly surreal meme characters. Keep distinct expressions, animal anatomy and actual proportions. Detailed incredibly lifelike movie VFX with natural directional sunlight from the upper left. Short fuzzy fur with fine edge light, crisp eyes, lifelike shadows within each body. No clothes.
>
> Very wide orthographic lineup, three cleanly separated full-body riders, exactly one subject in each third, front wheel points toward image right on EVERY bicycle. All are in the same three-quarter side view, riding to the right and slightly towards camera, each face turned a little toward us. Each character has both hands on the handlebars and feet pedaling. Side view enough that the two wheels do not overlap. Same scale. The three bicycles are cute real miniature vintage city bikes with thin metal spokes, black tires, yellow painted frames, leather saddles and chrome handlebars. No baskets. Both wheels and the whole rider are fully visible from tips of ears to road. All six wheels rest along the same invisible baseline. Comfortable clear blue gap between each bike and its neighbor. Frame three whole riders as large as possible. No text, no marks, no logos.
>
> LEFT: the middle character of ref 4, NIULAI, golden ochre-brown fuzzy slender upright biped bull, small near human head, two short sharp upturned charcoal horns, triangular bovine ears, dark thin horizontal human eyebrows, VERY narrow half-lidded small sleepy unimpressed human eyes close under brows. Projecting muted lavender-pink primate-like nose and pursed two thick lips with slit, purplish split hooves. Deadpan serious expression. No big cartoon eyes on the bull.
>
> MIDDLE: the rightmost yellow character in ref 4, a pear shaped plump soft yellow kangaroo-like creature, two long separate round-tipped golden ears with no inner pink, tiny white eyes with dot black pupils widely spaced, long tapering projecting pear face ending in a round dark reddish brown button nose, tiny or invisible mouth, no whiskers. Large round butter-yellow belly, warm golden yellow limbs, adorable vacant stare.
>
> RIGHT: the leftmost character in ref 4, see also leftmost in ref 2. Distinct big round chubby yellow earless milk dragon, blob-shaped uninterrupted head-neck-body silhouette, small domed head, no ears, two bright green iris rings with black dots for eyes, a tiny thin horizontal line smile high up, large pale ivory belly, dark brown tips on hands. HUGE round tummy, short legs. Exact shape from references, no beak, no horns.
>
> BACKGROUND: totally featureless flat solid saturated electric blue RGB(0,70,255) chroma-key color, also through the spokes. No floor, no ground plane, absolutely NO cast shadows on the blue, no gradients or horizon or borders. All three riders separated by open space. No caption boxes or text from the references.

### 胡同街景

使用第 3 张图参考胡同建筑和树荫。

> A beautiful cinematic environment plate for a side-scrolling bicycle scene set in a quiet Beijing hutong. Use the attached photo only as reference for the historic courtyard architecture, leafy trees and atmosphere. Completely empty street, absolutely no figures or bicycles in this environment plate. Side-on view, camera looking directly across the street AT the facades, NOT down the street. Straight parallel horizontal walls, curb and street from left edge to right edge, minimal perspective, like a side-scrolling panorama. Full-bleed widescreen image.
>
> Top 32% of frame: sunlit green leafy canopies of large old Chinese scholar trees, dappled warm yellow translucent leaves, patches of clear sky blue. Middle from 32 to 59%: authentic light gray brick courtyard houses, charcoal grey traditional tiled roofs, quiet vermilion wooden gates with brass studs, stone threshold, a pair of subtle hanging red lanterns by one gate, a decorative traditional round window, a few potted green plants at the foot of the wall. Tree trunks rooted just behind the sidewalk. Keep these features spaced out. The horizontal grassy stone curb must run exactly parallel to bottom edge at about 60% of frame height.
>
> Entire lower 40% is an uninterrupted FLAT empty asphalt lane in warm gray, soft patches of gorgeous late afternoon sun and leaf shadows, ancient Beijing hutong charm. Clear open foreground, no objects in the lane. Dreamy, photographic film still with detailed realistic textures, strong warm honey rim light, soft cool shadows, subtle bloom and atmospheric depth. Mostly soft focus upper backdrop suited to compositing in-focus cyclists in front, no lens vignette. Match brightness, wall height and curb position at both edges for a loop. No people, animals, riders, road markings, vehicles, bikes, text, signs, labels, numbers, borders or watermarks.

</details>
