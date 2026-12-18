# 富春山居图 · 一江入墨

**中国长卷三维重绘　卷五**　｜　元 · 黄公望　｜　浙江 · 富春江

[**观看 30 秒影片**](https://raw.githubusercontent.com/Asnow365/fuchun-scroll-3d/main/Fuchun.mp4)　·　[**下载三维全景 GLB**](https://raw.githubusercontent.com/Asnow365/fuchun-scroll-3d/main/Fuchun.glb)　·　[**下载离线游览**](https://raw.githubusercontent.com/Asnow365/fuchun-scroll-3d/main/Fuchun.html)　·　[**展开长卷**](https://raw.githubusercontent.com/Asnow365/fuchun-scroll-3d/main/Fuchun-Scroll.jpg)　·　[**完整工程 ZIP**](https://github.com/Asnow365/fuchun-scroll-3d/archive/refs/heads/main.zip)

[![江帆晓渡。两岸松影渐次让开，一叶帆船顺水穿过晨光。](media/Spring.webp)](https://raw.githubusercontent.com/Asnow365/fuchun-scroll-3d/main/Fuchun.mp4)

*江帆晓渡*　从梅城一带出发。江面上先看见一只帆，岸上有松树和小小的渡口。

[![峡江层岚。镜头从山脊上方缓缓转向峡口，远处江水折入墨色深处。](media/Gorge.webp)](media/Gorge.jpg)

*峡江层岚*　江面收窄，两岸山势渐高。顺坡落下的细纹取意于黄公望的披麻皴，脊线上留下几簇浓墨。

[![月照水亭。江中渔舟轻摇，岸上的纸窗透出暖光。](media/Lights.webp)](media/Lights.jpg)

*月照水亭*　钓翁没有收竿，屋里已点了灯。原卷中的松、草亭、钓舟和水禽在这里相遇，月夜是此次创作的尾声。

## 展卷

从右向左，顺着一条江看完。最右从梅城附近起，途经桐庐、富阳，向左抵达三江口一带。下图宽 37,440 像素，下载原图放大到实际大小可横向细读。

[![富春江山通景，右起梅城，左至三江口一带。](media/Scroll.jpg)](https://raw.githubusercontent.com/Asnow365/fuchun-scroll-3d/main/Fuchun-Scroll.jpg)

[**洲上人家 · 13,440 × 2,016 近景长图**](https://raw.githubusercontent.com/Asnow365/fuchun-scroll-3d/main/media/Island.jpg)　沿着这段沙洲找一找亭中书案、埠头渔篓、树隙里的屋脊和拢在浅滩边的水鸭。

[![松下的水亭，钓舟近岸，鸭群从埠头右边游过。](media/First.jpg)](https://raw.githubusercontent.com/Asnow365/fuchun-scroll-3d/main/media/Island.jpg)

## 三种看法

| 文件 | 观看方式 |
| --- | --- |
| [展示片 MP4](https://raw.githubusercontent.com/Asnow365/fuchun-scroll-3d/main/Fuchun.mp4) | 30 秒，1536 × 672，24 帧每秒。八个镜头从同一座场景取景。第 19 秒起看水亭由日入夜。无对白，配乐《一棹入烟》含合成琴箫、橹声和水声。 |
| [离线游览 HTML](https://raw.githubusercontent.com/Asnow365/fuchun-scroll-3d/main/Fuchun.html) | 将链接另存为 Fuchun.html，或解压完整工程，双击打开。模型、相机、着色器已内嵌。建议使用支持 WebGL 2 的桌面浏览器。 |
| [三维全景 GLB](https://raw.githubusercontent.com/Asnow365/fuchun-scroll-3d/main/Fuchun.glb) | 在 Blender 中导入 glTF 2.0，设置 24 帧每秒、画幅 16∶7、范围 0 至 3600 帧，切到相机播放 150 秒沿江行旅。舟船轻摆，人物略微转身。 |

游览版可拖动环视，滚轮或双指缩放，右键拖动或按住 Shift 拖动平移。按空格启停沿江游览，数字 1 至 6 依次到水亭、渔舟、溪桥、江帆、群峰和全境。**N** 切换日夜，**H** 或双击隐藏工具栏。「全境」朝北俯视，缩远时隐去细小景物以便辨认河道。

GLB 保存几何、顶点色、材质、相机与动画。影片和长图另用离线渲染器绘制纸纹、轮廓、墨色层次与水面反射。离线游览版用实时着色近似这些效果。不同软件的光照会改变观感。

## 山从何来，屋落何处

[![狭溪木桥，扶杖人从亭子前过桥。](media/Bridge.jpg)](media/Bridge.jpg)

两幅残卷里有密也有疏。我们对照[《剩山图》和《无用师卷》九处画面](reference/README.md)，让树间村舍、溪桥行人、临水小亭和几叶钓舟落在真实山谷、洲渚与支流旁，把开阔江面留给水光。近景的屋、树、人和船相对山川做了放大，便于从空中读出微缩人物的动作。

- **一座连续地形**，东西 84 公里，南北 72 公里。现代高程来自 Copernicus DEM GLO-30，永久水体来自 ESA WorldCover 2021。模型向东为 +X，向北为 −Z，向上为 +Y。沿栅格主槽寻路约 106.7 公里。
- **一份场景文件**，地形含 978,516 个顶点。计入所有实例合计 3,629,652 个三角面。73 座屋舍和亭子，6 座小木桥，8 处渔埠，20 艘舟船，57 人含船夫，2,922 株林木与竹丛，39 只水禽。
- **取景的边界**，原画采用移动视点，无法逐屋定位。近现代水库、坝体和城镇改变了岸线。本作将江面归一，在主槽狭窄处补入 17 个水像元，保留整体河道走向与相对山势。村桥位置和数量经过艺术安排，不能当作元代历史测绘。

详见[地理数据、处理方法与署名](CREDITS.md)和[原画图录](reference/README.md)。

## 工程复建

完整工程包含已发布的模型、影片、图集、游览版、参考图与源码。直接观看无需安装开发环境。以下命令供重建使用，会重新下载八张地理瓦片并覆盖对应的生成文件，建议在新副本运行。

测试环境为 Linux、Python 3.12、GDAL 3.10、FFmpeg 7、G++ 及 GNU Make，需 curl 和支持 libx264 的 FFmpeg。Blender 导入复核使用 4.3.2。

```bash
make verify
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
make all
make media-check
make blender
```

单独执行 `make model` 生成三维场景，`make tour` 打包游览版，`make film` 合成影片，`make scroll` 生成两幅长图，`make loop` 输出三幅动图。地形生成时验证内边与边界拓扑，`make check` 复核桥头、船位、实际地形落点与相机净空。文件校验清单对应仓库发布的原始文件，不同编译器和编码器重建的像素及字节可能略有差异。

---

[卷一　清明上河图](https://github.com/Asnow365/qingming-scroll-3d)　 ·　[卷二　姑苏繁华图](https://github.com/Asnow365/gusu-scroll-3d)　 ·　[卷三　南都繁会图](https://github.com/Asnow365/nandu-scroll-3d)　 ·　[卷四　千里江山图](https://github.com/Asnow365/qianli-jiangshan-3d)　 ·　**卷五　富春山居图**
