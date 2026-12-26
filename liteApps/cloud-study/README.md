# 潮汐列车 · 云景对比

[打开独立对比页](../reviews/cloud-study.html)。按 V 切换云景，按空格暂停列车便于对比，按 H 可隐藏界面。晴昼少云和黄昏少云最能看出差别。

| 模式 | 用途 | 局限 |
| --- | --- | --- |
| 手绘分层 | 使用透明的远景积云、中景浮云和高空薄云。不同高度的云层独立随风移动。 | 单朵云的基本形状固定，长时间观看会重复。 |
| 混合云 | 用手绘远景控制大块云的轮廓，保留实时的中近景体积变化和风吹碎云。 | 同时渲染两类云，成本较高。 |
| 原版体积云 | 第十三版的两层体积采样和程序化碎云，作为对照。 | 形状由程序生成，可能出现重复的堆叠感。 |

这份样片复用同一个相机和天空渲染流程。无云时清除全部云层。小雨和暴雨时沿用第十三版雨云。每次打开默认选中混合云。对比页只使用一张包含三组云的透明图集，正式版可按路线扩展图集，降低重复率。

在项目根目录执行 `node cloud-study/build.mjs` 重新生成离线对比页。脚本通过 Vite 在内存中接入对比用的着色器，不会改写第十三版或常规构建目录。

## 素材

使用内置 ImageGen 生成 [透明云图集](clouds.png)，保留原始透明度。以下为生成提示词。

An original high-resolution traditional animation background art asset sheet for a coastal sky. Landscape 3:2 canvas, genuine transparent background. Paint ONLY 3 isolated wide horizontal cloud formations in 3 equally tall horizontal strips, one across each row. Absolutely no sky, no blue fill, no sun or light rays, no land or sea, no lettering, text, labels, frames, lines, borders or other objects. No overlap between rows. Clear transparent gaps above and below each row. Each cloud tapers off on BOTH ends within the canvas with a little transparent padding. Each row is a strip about 5 times as wide as it is tall.
Top third: expansive fine distant summer cumulus bank seen from sea level with a broad low feathery base, a dramatically asymmetrical high crest towards the left, irregular gaps between uneven peaks and many small flecks trailing towards the right. 
Middle third: separate drifting fair-weather white cumulus group that stretches low and wide, the largest mass off-centre right with a softly flattened lavender blue underside, a gap then a couple smaller floating pieces to its left. 
Bottom third: airy, sparse, long windswept broken cirrus brush strokes and torn ribbons of hazy high cloud, little pieces, very thin delicate translucent edges, natural loose tapering ends. 
The art direction is exquisite hand painted Japanese animated feature film scenery, evocative summer afternoon. Authentic fine gouache and watercolor sky painting. Atmospheric and naturalistic. Luminous warm ivory sunlit tops giving way to soft middle values, very light cool cerulean and pale periwinkle shadow bases, varied warm and cool edges, fine dry-brush detail. Keep a wonderful airy weightless impression of drifting moisture. Avoid graphic outlines, cotton balls, repeated round shapes, scalloped edges, clip art, flat vector art, solid chunky shapes, symmetrical arrangement, 3D renders, photographic texture. Real alpha cutout including soft semitransparent fringes.
