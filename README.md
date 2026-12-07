# SVG Assets

一个帮我画 Logo、图标和吉祥物的 Codex skill。

它来自一次完整的品牌资产整理：先做方向，再收敛到主标、字标、吉祥物和一套平台图标。过程里踩过的坑不少，所以把还能复用的部分记了下来。

它不保证一画就好看。能保证的是少在几个地方白费力气：先问清楚风格，别在错方向上画半天；小尺寸单独画，不拿大图硬缩；第三方图标去找官方图，不手绘；最后一定放在 16px、深色底和手机宽度里看一眼。

## 安装

```bash
git clone https://github.com/Ronalci/svg-assets.git \
  ~/.codex/skills/svg-assets
```

重启 Codex 后，提到「SVG Logo / 图标 / 吉祥物 / 字标 / 小尺寸图标 / SVG 动效」时会自动匹配；也可以直接输入 `$svg-assets`。

## 怎么用

不用填表。把品牌名、想要的风格、用在哪里、最小尺寸说清楚就行。

比如：

> 做一个企业 AI 助手的 Logo，想要克制一点的科技感，不要赛博朋克，16px 也要清楚。

我会先回三个方向，每个方向说明 16px 保留什么、删什么，等你选一个再画。不会直接甩一版成品让你猜。

如果你只说「高级」，我不会去加金色。我会先问：是想要更低的饱和度、更多的留白，还是更精确的对齐？「科技感」也不等于蓝色渐变，可能是几何切角、等宽字标，或者一条更硬的线。

## 里面有什么

真正干活的是 `SKILL.md`，但内容最多的是 `references/`：

- `style-system.md`：把「高级、温暖、科技感、可爱」这类词拆成形体、线条、转角、质感、密度、气质六个方向，再给 8 个可以改的风格起点。
- `logo-and-wordmark.md`：Logo 类型怎么选，母版参数怎么定，字标怎么转曲，定版文档该写什么。
- `mascot-motion.md`：吉祥物怎么用一条连续的线做身体，五官怎么克制，24px 时删什么，动效怎么收住。
- `brand-icons.md`：第三方平台图标怎么拿官方 512px 图、怎么矢量化、外框怎么统一，以及商标上要注意什么。

`scripts/` 里有三个工具：`svg_audit.py` 用来在真实尺寸下渲染检查，`official_brand_tile.py` 用来生成 64×64 的平台图标，`text_to_path_macos.m` 用来把字标转成路径。

`examples/` 是一套示例品牌的案例和画廊。打开 `examples/index.html` 能按 16/24/32/52px 的实际大小看主标和吉祥物，不是只放一张大图。

## 几个坑

**第一版很容易做成字谜。** 把首字母塞进图形，再加一层双关，大图能讲通，缩到 16px 就只剩两团形状。图形只要有一个能记住的动作就够了，完整名字交给字标。

**吉祥物一开始像颗胶囊。** 外轮廓画得太圆，看起来像豆子。改成一根连续线之后才成立。中间还遇到过线断掉、手指画成圆圈像耳朵、手臂从脸中间伸出来，都是缩到 24px 才看见的。

**平台图标手绘一眼就假。** 按记忆画简化版，颜色和比例通常都不对。后来全部换成 App Store 的官方 512px 图标，用 vtracer 转成 SVG，只统一外面的圆角和尺寸，里面不动。这个差别比想象中大。

**大图好看，不等于能用。** 细线在 52px 很漂亮，到 16px 会粘成一块。现在每做完一个资产，都会先在 16px、深色底和圆形容器里看一遍，不行就单独做小尺寸版，不硬缩。

## 例子

`examples/sample/` 里有主标、16px 头像、转曲字标、吉祥物的常态/24px/挠头版和 favicon。`examples/third-party/` 里没有直接打包 24 个平台图标，只留了清单和生成脚本。平台图标是别人的商标，放进 MIT 仓库容易让人误会可以随便再分发。

画廊在 [`examples/index.html`](examples/index.html)。本地看的话：

```bash
cd ~/.codex/skills/svg-assets
python3 -m http.server 8080
```

然后打开 `http://localhost:8080/examples/`。

## 脚本

```bash
# 实尺寸对照表，附 16/24px ASCII 预览
python3 scripts/svg_audit.py logo.svg --sizes 16,24,32,52

# 加上圆形裁切预览
python3 scripts/svg_audit.py avatar.svg --circle

# 官方 512px 应用图标 -> 64x64 统一圆角 SVG
python3 scripts/official_brand_tile.py --query "飞书" --name feishu --country cn

# 字标转曲（macOS）
clang -fmodules-cache-path=/tmp/svg-brand-modules \
  -framework AppKit -framework CoreText \
  scripts/text_to_path_macos.m -o /tmp/text2path
/tmp/text2path AvenirNext-DemiBold 60 -2.7 Northstar 60 /tmp/wordmark.path
```

## 依赖

Python 3.9 和 Pillow 是必须的。SVG 渲染用 `cairosvg`、macOS 的 `qlmanage` 或 `rsvg-convert` 都行。平台图标矢量化要装 `vtracer`。字标转曲只能在 macOS 上用，需要 Xcode Command Line Tools。

## 许可

代码和文档是 MIT。`examples/sample/` 下的示例品牌资产只用来展示这套方法，不在 MIT 里。第三方平台图标和字体归各自所有者，仓库只提供获取和生成方法，不打包再分发。
