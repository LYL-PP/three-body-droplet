# 三体 · 水滴

《三体Ⅱ·黑暗森林》中「水滴」与联合舰队的视觉复现。Blender 离线渲染工程 + Three.js 单文件交互网页，保留 V1–V5 五轮迭代的完整工程、成片、源码与自查记录。

## 版本与目录

| 目录 | 主题 | 主要入口 |
| --- | --- | --- |
| 根目录 | V1 · 静默接触 | `水滴_静默接触.blend`、`frames/Contact_01–04.png`、`构建与自查记录.md` |
| `V2/` | 阵列与点 | `水滴_阵列与点_V2.blend`、`frames/`、`构建与自查记录_V2.md` |
| `V3/` | 潮汐边界 | `threebody_droplet_v3.html`、`水滴_阵列与点_V3.blend`、`frames/Tide_*.png`、`src/` |
| `V4/` | 掠日 | `threebody_droplet_v4.html`、`水滴_阵列与点_V4.blend`、`frames/Eclipse_*.png`、`src/` |
| `V5/` | 主舰 K-01 · 木星轨道 | `threebody_droplet_v5.html`、`水滴_工业电影版_V5.blend`、`frames/Orbit_*.png`、`使用说明.md`、`src/`（场景/打包/验证脚本与 `checks/` 试片） |

`Three-Body-Droplet-Blender-V1-V2.zip` 是 V1–V2 的整体打包备份；各版本目录下的 `checks/` 为低清试片与验收截图。

## 怎么看

- **交互网页**：直接双击 `V3/threebody_droplet_v3.html`、`V4/threebody_droplet_v4.html` 或 `V5/threebody_droplet_v5.html`，用开启硬件加速、支持 WebGL 2 的新版 Chrome / Edge 从 `file://` 打开，单文件即可离线运行，无需服务器和联网。快捷键与操作见 `V3/使用与自查记录.md`、`V4/使用说明.md`、`V5/使用说明.md`。
- **离线工程与成片**：用 Blender 5.2.5 LTS 打开对应 `.blend`；时间线第 1–4 帧是四个独立分镜，不是连续动画。`frames/` 内为 2048 × 1152、16 位 RGB PNG 成片。
- **重建 / 复测**：`src/` 仅为构建留档，使用网页或工程时不需要。重建命令与依赖见各版本说明文档。

## 技术

Blender 5.2.5 LTS，Cycles CPU、自适应采样、OpenImageDenoise、AgX；舰队、星点与木星均为场景几何体，镜面倒影由光线追踪产生，不是贴图。网页端基于 Three.js 0.180.0、WebGL 2，用 ACES Filmic、立方体反射与实时着色器近似实现，与离线渲染不逐像素一致。

木星云图来自 [NASA / JPL / Space Science Institute，Cassini PIA07782](https://science.nasa.gov/photojournal/cassinis-best-maps-of-jupiter-cylindrical-map/)，已重新调色并打包进工程；Three.js 的 MIT 许可已内嵌在 HTML 中。

## 关于 Git LFS

`.blend`、`.png`、`.zip` 通过 Git LFS 管理（见 `.gitattributes`）。克隆前请安装 Git LFS，若只拿到指针文件，运行 `git lfs pull` 取回实际资源。
