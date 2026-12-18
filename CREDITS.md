# 从梅城到三江口

场景取浙江建德梅城、桐庐、富阳至三江口一带。为使山水在同一空间展开，范围扩大至富春江两岸群山与钱塘江水系汇流处。主河道的起讫点位于汇流区内，本作不据此划定河段的法定边界。古画依据与地形依据分列，详见[《剩山图》和《无用师卷》的观画索引](reference/README.md)。

## 地表

[Copernicus DEM GLO-30](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM)，取自 [AWS 公共数据](https://registry.opendata.aws/copernicus-dem/) N29 E119、N29 E120、N30 E119 和 N30 E120。数字表面模型包含树冠及建筑物等地表高度，垂直基准为 EGM2008。


produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

## 水体

[ESA WorldCover 2021 v200](https://doi.org/10.5281/zenodo.7254221) 取自 N27 E117、N27 E120、N30 E117 与 N30 E120，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 使用。取 80 类永久水体。植被和房屋依画意制作与布置，树种和住户数不代表当地实测结果。

© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium

Zanaga, D., Van De Kerchove, R., Daems, D., De Keersmaecker, W., Brockmann, C., Kirches, G., Wevers, J., Cartus, O., Santoro, M., Fritz, S., Lesiv, M., Herold, M., Tsendbazar, N.E., Xu, P., Ramoino, F., Arino, O., 2022. ESA WorldCover 10 m 2021 v200. https://doi.org/10.5281/zenodo.7254221

[数据说明及署名要求](https://esa-worldcover.org/en/data-access)。所有配色、地表晕渲及视点由本项目设计。

## 坐标与改动

- 中心为东经 119.83°、北纬 29.821°。WGS84 横轴墨卡托投影，中央经线 119.83°，原点比例因子为 1。X 向东，Z 向南，Y 向上。地表的三个方向皆以 30 米为一模型单位。2,801 × 2,401 个采样点覆盖东西 84 公里、南北 72 公里。
- 高程按双线性插值，水体从 10 米按众数重采样。以主槽内部距离为权重在八邻域网格寻路，跨过一处非水像元，在极窄处共补入 17 个水像元。路线折线约 106.75 公里，受像元方向和弯道选择影响。两侧小溪和远处水面保留分类误差，细支流在远景网格中可能间断。
- 江面统一至 Y = 0 以产生连续反射。按南北位置插值约 2 至 23 米的分段水面基准，从地表高程中扣除，陆地最低取 0.094 单位。模型表现相对起伏。局部坝体、水库、洲滩和城镇受现代地貌影响。不能据此推断元代河岸、高程或房屋的真实位置。
- 全幅沿江自右向左展读。以西南至东北方向的投影为横轴，沿河道平滑调整正交相机，近岸与远山共享同一套三维顶点。此处的散点透视只用于长图。GLB 始终保持一套地理坐标。
- 近景建筑、树木、人物、桥梁与船只按微缩景观作了艺术性放大。墨色与笔触来自地表梯度、分层纹理、几何轮廓与反射，参考原画只用于对读。

高程和水体的原始瓦片下载地址见 [prepare.sh](src/prepare.sh)，各瓦片的 SHA-256 见 [inputs.sha256](src/inputs.sha256)。配乐《一棹入烟》由本项目的 [music.py](src/music.py) 合成。
