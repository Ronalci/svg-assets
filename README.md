# SVG Assets

一个 Codex skill，用来做能直接放进产品里的 SVG：Logo、字标、头像、吉祥物、平台图标和简单动效。

它不是“给一句话就出十版图”的生成器。它会先问清楚风格、使用场景和最小尺寸，给 2–3 个方向；你选定之后，再画主文件和小尺寸版本。

## 适合谁

- 只有一个模糊的感觉，不知道怎么把“高级”“温暖”“科技感”说清楚。
- Logo 在大图上好看，缩到 16px 就糊成一团。
- 已经有 SVG，但不确定 favicon、深色底或圆形头像里能不能用。
- 需要把主标、字标、头像、favicon、深色版分开做。
- 需要统一第三方平台图标，但不想手绘近似版。
- 吉祥物要能缩到 24px，或者需要一个简单的状态动效。

不适合：位图插画、照片修图、完整品牌手册，或者“照着别人的 Logo 一模一样做一个”。

## 安装

```bash
git clone https://github.com/Ronalci/svg-assets.git \
  ~/.codex/skills/svg-assets
```

重启 Codex 后，提到「SVG Logo / 图标 / 吉祥物 / 字标 / 小尺寸图标 / SVG 动效」时会自动匹配；也可以直接输入 `$svg-assets`。

## 怎么用

直接说人话，最好带上这几件事：

- 做什么：Logo、字标、吉祥物、图标或动效。
- 给谁看：产品、社区、活动，还是个人项目。
- 想要什么感觉：克制、温暖、复古、可爱、科技感……
- 用在哪：网页顶栏、favicon、App 图标、深色背景。
- 最小尺寸：16px、24px 还是 52px。
- 不要什么：不要渐变、不要大眼、不要赛博朋克。

比如：

| 想做什么 | 可以怎么说 |
| --- | --- |
| 产品 Logo | 做一个协作工具的 Logo，几何、克制，16px favicon 要清楚。 |
| 吉祥物 | 给开源项目做一只回形针吉祥物，线条简单，24px 还能看出表情。 |
| 字标 | 把这个品牌名做成字标，保留现在的字重，转成 SVG 路径。 |
| 平台图标 | 做一组平台接入图标，统一成 64px 圆角卡片，内部保持官方原样。 |

不用写很长的提示词。如果你只说「高级」，它会先问：是想要更低的饱和度、更多留白，还是更精确的对齐？「科技感」也不等于蓝色渐变，可能是几何切角、等宽字标，或者一条更硬的线。

## 你会拿到什么

确认方向后，通常会得到一套分层资产，而不是一张看起来不错的图：

- 主标或字标主文件，透明底，适合网页和印刷。
- 16px / 24px 专门重画的小尺寸版，不是把大图硬缩。
- 深色底、浅色底、圆形或圆角容器里的实际效果。
- 需要时再加头像、favicon、吉祥物状态和动效。
- 一份说明：每个尺寸怎么用、哪些细节该删、哪些做法不要用。

## 它会检查什么

这些不是审美偏好，是上线后真的会碰到的问题：

- **缩小后还能不能读。** 16px 下主轮廓还在不在，24px 下相邻的线有没有粘住。
- **图形是不是一眼能认出来。** 如果一个图形同时要表达两个字母或两层含义，大图可能讲得通，小图通常只剩一团。
- **深色底有没有消失。** 标志在深色背景里要真的反白，不能只看浅色预览。
- **圆形和圆角容器有没有切到主体。** 头像、favicon、机器人图标都要单独看。
- **第三方图标是不是官方版本。** 不按记忆手绘，内部构图和配色保持原样，只统一外框和显示尺寸。
- **动效有没有结束态。** 不常驻抖动，键盘能触发，减少动效模式下仍然可用。

## 示例

[`examples/index.html`](examples/index.html) 是一套虚构示例品牌的画廊。打开后可以按 16/24/32/52px 的实际大小看主标、头像、字标和吉祥物，不是只放一张大图。

本地看：

```bash
cd ~/.codex/skills/svg-assets
python3 -m http.server 8080
```

然后打开 `http://localhost:8080/examples/`。

示例资产只用来展示方法，不在 MIT 授权范围内。第三方平台图标没有打包，只保留了清单和生成脚本；它们是别人的商标，不适合跟着 MIT 仓库一起再分发。

## 仓库里有什么

- `SKILL.md`：完整工作流和交付前检查。
- `references/style-system.md`：把风格词拆成形体、线条、转角、质感、密度和气质，再给 8 个风格起点。
- `references/logo-and-wordmark.md`：Logo 类型、主文件参数、字标转曲和定版说明。
- `references/mascot-motion.md`：吉祥物结构、五官、小尺寸删减和动效。
- `references/brand-icons.md`：第三方平台图标的获取、矢量化、外框统一和商标注意事项。
- `scripts/`：实尺寸检查、平台图标生成、macOS 字标转曲。
- `examples/`：示例品牌资产和本地画廊。

## 进阶用法

如果只在 Codex 里用，不需要手动跑这些脚本。想自己批量处理或检查文件时再用：

```bash
# 实尺寸对照表，附 16/24px ASCII 预览
python3 scripts/svg_audit.py logo.svg --sizes 16,24,32,52

# 加上圆形裁切预览
python3 scripts/svg_audit.py avatar.svg --circle

# 官方 512px 应用图标 -> 64x64 统一圆角 SVG
python3 scripts/official_brand_tile.py --query "飞书" --name feishu --country cn

# 字标转曲（macOS）
clang -fmodules-cache-path=/tmp/svg-assets-modules \
  -framework AppKit -framework CoreText \
  scripts/text_to_path_macos.m -o /tmp/text2path
/tmp/text2path AvenirNext-DemiBold 60 -2.7 Northstar 60 /tmp/wordmark.path
```

## 依赖

脚本需要 Python 3.9 和 Pillow。SVG 渲染用 `cairosvg`、macOS 的 `qlmanage` 或 `rsvg-convert` 都行。平台图标矢量化要装 `vtracer`。字标转曲只能在 macOS 上用，需要 Xcode Command Line Tools。

## 许可

代码和文档是 MIT。`examples/sample/` 下的示例品牌资产只用来展示这套方法，不在 MIT 里。第三方平台图标和字体归各自所有者，仓库只提供获取和生成方法，不打包再分发。
