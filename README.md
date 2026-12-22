# 九里晴昼 · Jiuli Flythrough

**[▶ 在线播放完整影片 · 59.52 秒](https://zzengy-lab.github.io/jiuli-flythrough/)**　·　[下载 2K 原片（578 MB）](https://github.com/Zzengy-lab/jiuli-flythrough/releases/download/v1.0.0/Jiuli_2K.mp4)

[![点击播放《九里晴昼》完整影片，2560 × 1440，60 fps](docs/film.webp)](https://zzengy-lab.github.io/jiuli-flythrough/)

从西南交通大学九里校区南门起飞，掠过零号教学楼，在蓝色跑道上压弯，最后贴着镜湖拉升，回望校园。

在线版由原片压缩，保留 2560 × 1440、60 fps 和完整 3,571 帧。影片无声，包含 18 处地标字卡。原片采用制作时的题字与校徽，开源工程使用可再分发的字体及简化标识。

**[下载 Blender 工程](https://github.com/Zzengy-lab/jiuli-flythrough/releases/latest) · [查看 18 个地标](docs/landmarks.jpg) · [查看模型和航线检查结果](docs/checks.json)**

这是一套非官方的校园三维重建与飞行摄影工程。仓库包含可编辑的校园网格、程序化建模脚本、逐帧相机、地标字卡、OpenGL 渲染器和视频验收脚本。下载源码后可以离线重建场景，无需原作者的工作目录、参考照片或云端服务。

| 场景 | 航线 | 影片 |
| --- | --- | --- |
| 170 个独立网格，含 19 个植被原型 | 3,571 帧，5 次切镜 | 2560 × 1440，60 fps |
| 16 栋眷诚斋，67 段道路 | 18 张中英双语地标字卡 | 59.52 秒，无配乐 |

## 打开工程

从 [Releases](https://github.com/Zzengy-lab/jiuli-flythrough/releases) 下载 `Jiuli_South.blend`，用 Blender 5.3.1 打开。主相机为 `FPV • 60p`。可直接跳到第 1743 帧看田径场、第 2239 帧看三食堂、第 2612 帧看西门、第 3077 帧看镜湖。

**要复现影片的蓝天和地标字卡，请使用下方的 preview 或 film 命令。** [查看公开版南门样张](docs/south.jpg)。 Blender 自带的 Cycles 工程使用 AgX 色彩管理和独立的天空、材质与光照。F12 输出的颜色会有差异，画面不含后期字卡。

## 从源码重建

在 Windows PowerShell 中运行。测试环境为 Python 3.14、Blender 5.3.1 和支持 OpenGL 4.3 的 NVIDIA 显卡。将 Blender 加入 PATH，或给 build、check 传入 `--blender "实际路径\blender.exe"`。只重建网格无需 Blender 或显卡。

```powershell
git clone https://github.com/Zzengy-lab/jiuli-flythrough.git
cd jiuli-flythrough
python -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
& $py jiuli.py build --repeat
& $py jiuli.py preview --frames 40 1743 2090 2239 2612 3077 3490
```

生成的工程位于根目录，样张位于 `movie/draft/`。首次构建会重建并检查网格，保存后重新打开工程，核对场景和相机，再把场景导出至 `movie/`。可选的 `--repeat` 会额外重建一次，逐字节比较 170 个网格文件及 3 份清单。不同软件版本生成的 Blender 二进制文件不保证具有相同哈希值。

| 命令 | 用途 |
| --- | --- |
| `python jiuli.py model --repeat` | 只重建网格并检查道路、建筑与树干 |
| `python jiuli.py check` | 对已有工程和对应网格再次检查并导出 |
| `python jiuli.py preview` | 渲染 8 个代表机位 |
| `python jiuli.py film` | 生成 3,571 帧，编码整片和原速节选并检查视频 |
| `python jiuli.py qc` | 复查已有影片、逐帧时间戳、亮度、字卡和抽帧误差 |

影片需要 PATH 中的 FFmpeg、ffprobe 和 libx264。完整帧序列会占用数十 GB 磁盘。整片写入 `movie/stage/联播/Jiuli.mp4`，节选写入 `movie/stage/重点修改_正常速度.mp4`。同一版本中断后可再次执行 film。场景、驱动或字卡变化后，先移走旧的 `movie/frames/`，防止不同版本混帧。再次 build 前备份手工修改的工程，确认后添加 `--replace`。

## 修改模型和航线

- `source/base/` 保存不可变的起始数据。126 个部件槽位对应 120 个 NPZ 文件及 6 个由字体重新生成的题字槽位（46–51）。NPZ 中的 `v` 是顶点坐标，`f` 是三角形顶点索引，`c` 是逐面 RGB 与材质编号。
- `survey.py` 每次从基线读取，依次调用 `model.py` 和各 `.inc` 模块。西门、三食堂、校外街区分别见 `west_real.inc`、`canteen.inc`、`urban.inc`。根目录的 `mesh/`、`world.json`、`plus.json` 均为生成物。
- `camera.json` 是发布用逐帧航线。`flight.py` 可生成候选航线和清理列表，修改航线后请同步核对植被避让与切镜位置。`timeline.py`、`title_times.json` 和 `titles.py` 控制地标名称、时段和图标。
- `build.py` 组装 Blender 场景。`export.py` 读取保存后的网格、植被实例与主相机。`proxy.py` 在 OpenGL 中计算光照、天空、阴影与抗锯齿，最后叠加字卡。

![18 处地标，按航线从左至右排列](docs/landmarks.jpg)

## 资料与许可

建筑轮廓与地标参照[校方总图](https://jjgh.swjtu.edu.cn/info/1025/1871.htm)、[南门与零号楼](https://www.swjtu.edu.cn/info/1782/133932.htm)、[三食堂改造资料](https://bidding.swjtu.edu.cn/info/1017/32337.htm)与[网架工程报道](https://jjgh.swjtu.edu.cn/info/1025/4141.htm)。交大路西门依据百度街景和实景近照建模。校园雕塑[《聚与散》](https://news.swjtu.edu.cn/info/8081/186446.htm)原作者为邓乐。建筑高度、窗位和植被经过估算，校外 697 栋建筑为背景示意。请勿用于测绘、导航或施工。

项目原创代码与模型数据按 [MIT](LICENSE) 发布。开发参考 [City Sandbox Astra](https://github.com/KyrieAI-Lab/city-sandbox-astra)，详见 [NOTICE](NOTICE.md)。公开版使用 [马善政毛笔楷书](OFL.txt) 重新生成题字与字卡，简化了校徽，未附参考照片、街景、音乐或商业字体。项目与学校无官方隶属关系，许可范围不包括第三方商标、校徽和艺术原作。
