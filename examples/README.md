# Examples

这里放一套示例品牌资产，用来看这套流程在真实尺寸下长什么样。不是模板。

打开 [index.html](index.html) 可以在浏览器里按实际大小查看。

## 示例品牌

一套虚构的示例品牌：单线主标、字标、回形针吉祥物，以及一套平台图标。

| 资产 | 演示什么 | 关键尺寸 |
| --- | --- | --- |
| `sample/paperclip-b-mark.svg` | 单线 Logo、`currentColor`、深色反白 | 26px 顶栏 / 21px 侧栏 |
| `sample/paperclip-b-avatar.svg` | 16px 头像版，独立加粗放大 | 16–32px |
| `sample/sample-wordmark.svg` | 字标转曲，避免字体回退 | 19.5px 顶栏 / 14px 侧栏 |
| `sample/mascot.svg` | 连续回形针身体、克制五官 | 52px 节点 |
| `sample/mascot-24.svg` | 24px 光学版，删眉毛/瞳孔/手臂 | 24px |
| `sample/mascot-work.svg` | 单臂挠头、前后遮挡 | 52px 动作态 |
| `sample/favicon.svg` | 16px favicon，深底白标 | 16px |

这套示例里，真正值得复用的几条：

- 把首字母和物件叠成双关，通常都是「大图能讲通、16px 变噪点」的方案。
- 吉祥物最初像胶囊/豆子，改成一根连续线后才成立；断线、手指像耳朵、手臂穿脸都在 24px 检查里暴露。
- 主标 16px 不能直接用细线母版，头像版要重新放大、加粗、居中。
- 24 个第三方图标手绘近似一眼就假，最后全部换成官方 512px 图标矢量化。

## 第三方平台图标

没有把 24 个平台图标作为 SVG 打包进仓库。它们是第三方商标，直接随 MIT 仓库再分发会造成授权误解。

这里只保留：

- `third-party/manifest.json`：平台名称、搜索词、国家/地区、统一外框参数。
- `scripts/official_brand_tile.py`：从 App Store 官方 512px 图标重新生成 64×64 圆角 SVG。

复现其中一枚：

```bash
python3 scripts/official_brand_tile.py \
  --query "飞书" --name feishu --country cn \
  --out /tmp/brand-tiles
```

## 中性示例

`neutral/neutral-tile.svg` 是用合成图标跑 `official_brand_tile.py` 得到的 64×64 统一外框示例，不含任何第三方商标，可以直接看圆角、留白和 24/28px 显示效果。

## 版权

- `examples/sample/` 下的示例品牌资产仅用于展示本 skill 的方法，不在 MIT 授权范围内。
- 第三方平台名称、图标和商标归各自所有者；本仓库不打包其 SVG，仅提供获取与生成方法。
- `examples/neutral/neutral-tile.svg` 为合成示例，随仓库 MIT 授权。
