# ⑧ BLP 美术管线（纯命令行，无需 ModBuddy）

> 文明6 的 UI 只能读取打包后的 `.blp` 文件——散装的 `.dds` 会被 UI 忽略。
> 好消息：打包可以**纯命令行**完成，`Civ6AssetCooker_FinalRelease.exe` 不需要任何 GUI。

## 0. 安装 SDK（一次性）

- Civ6 SDK（Development Tools）AppID = **404350**（⚠️ 400750 是 Call to Arms，别搞混）
- 触发安装：Steam 运行中执行 `steam.exe steam://install/404350`，约 818 MB
- 装好后：`<SDK>\AssetModTools\Cooker\Civ6AssetCooker_FinalRelease.exe` + `<SDK>\AssetModTools\Cooker\Civ6.cfg`

## 1. 两个类名系统（第 #1 大坑，写反必失败）

| 文件 | 字段 | UI 图标 | 领袖立绘 |
|------|------|---------|---------|
| `.xlp` | `m_ClassName` | **UITexture** | **LeaderFallback** |
| `.tex` | `m_ClassName` | **UserInterface** | **Leader_Fallback** |

把 `UserInterface` 写进 XLP → `XLP class 'UserInterface' does not exist!`

全部合法 TextureClass 名在 `Civ6.cfg` 里（ElementTree 解析 `AssetObjects..TextureClass` 的 `m_Name`，约 61 个）。

## 2. 文件布局（mod 目录直接当 Cooker 的 "pantry"）

```
<Mod>/
  Art/Source/*.png        # 高分辨率原图（不随 mod 发布）
  Textures/<NAME>.dds     # 每个条目每尺寸一份
           <NAME>.tex     # TextureInstance 伴生文件
  XLPs/UI_Icons.xlp       # m_PackageName "UI/Icons"
  XLPs/LeaderFallbacks.xlp
  XLPs/UILeaders.xlp
  Platforms/Windows/BLPs/...   # Cooker 输出
```

- `.tex` 结构：root `<AssetObjects..TextureInstance>`，含 `m_ExportSettings`（ePixelformat `PF_R8G8B8A8_UNORM`、eExportMode `TEXTURE_2D`、mips 图标关/立绘开）、`m_Width/m_Height`、`m_ClassName`、`m_DataFiles/Element/m_RelativePath`= .dds 文件名、`m_Name`=条目名
- `.xlp` 结构：root `<AssetObjects..XLP>`，含 `m_ClassName`、`m_PackageName`、`m_Entries/Element/{m_EntryID,m_ObjectName}`、`m_AllowedPlatforms`

**`m_PackageName` 决定 BLP 输出路径**：`UI/Icons` → `Platforms/Windows/BLPs/UI/Icons.blp`（斜杠=子目录）。

## 3. ⚠️ 包名必须用官方标准名（自定义名=静默不加载）

游戏 UI/渲染系统**按固定官方包名**查找 BLP：

| 内容 | 必须的包名 |
|------|-----------|
| 领袖立绘 | `LeaderFallbackImages` |
| 选人/加载/外交 UI 图 | `UI/UI_Leaders` |
| 图标 | `UI/Icons` |

写 `LeaderFallbacks` / `UILeaders` 等自定义名 → `Unable to resolve Package`，**BLP 永不加载**（立绘/背景全不显示），且不报错。排查时：

```bash
grep "Loading Package" <日志>/ForgeUI_BLPTextureLoader.log   # 你的包名必须出现
grep "Unable to resolve Package" <日志>/ArtDef.log           # 自定义名会在这里报错
```

## 4. 尺寸铁律

一个图标 = 一个 .dds+.tex **每尺寸一份**，缺哪个尺寸哪个界面空白：

| 用途 | 尺寸 |
|------|------|
| 文明图标 | 22/30/36/44/45/48/50/64/80/256 |
| 领袖头像 | 32/45/50/55/64/80/256 |
| 单位图标 | 22/32/38/50/80/256 |
| 领袖立绘（选人 `LEADER_X_NEUTRAL` / 前景 `ForegroundImage` / 外交立绘） | 竖版原图 1:1 直显（官方基准 **700x1016**） |
| 背景场景（载入 `LEADER_X_LOADING` / 外交 `LEADER_X_NEUTRAL_DIP`） | **横版 1920x1080**，无角色纯场景 |

> ⚠️ **尺寸的根因是 UI 绘制方式**：`StretchMode="Auto"` 无 Size = **贴图原尺寸 1:1 绘制，不缩放铺满**。背景矮了在下面露缝、竖了在两端露黑边（1080x1920 在 1920 屏各露 ~420px）；立绘被构建裁过底部就"半身/缺脚"。立绘构图安全线：**人物全身落在源图上部 ~78% 内**，构建端 trim 一律归零。

## 5. 写 DDS 的正确姿势

- 未压缩 **RGBA8 内存序**（`PF_R8G8B8A8_UNORM`，像素按 R,G,B,A 字节写入）即可，**无需 DXT 编码器**（代价是 BLP 偏大，1920x1080 约 7MB）。⚠️ 必须 RGBA 内存序：Cooker 不做通道转换、把字节流按声明格式原样搬进 BLP（CIVBLP 容器已字节级验证）；若写 BGRA 内存序则引擎 R/B 互换 → 立绘整体发蓝（暖色变冷、黑白不变）。
  - **通道序校验（决定性方法）**：用**构建脚本在写 DDS 前自动导出同参数参考图，打包后逐字节比对**（`ref.tobytes("raw","RGBA")` == DDS 像素区 + assert）。❌ 别用"与源图比通道均值/相关系数"或"首像素 B>R"这类启发式——立绘经缩放/暗角/裁切后与源图非逐像素对应，冷蓝调图（B 天然大于 R）会稳定误报，实测 6 张判错 4 张。黑白灰不变、暖冷互换仍是"通道反了"的直观症状；半透明发蓝 = alpha 不足。
- **`dwPitchOrLinearSize` = width × 4（每行字节数），不是总字节数**——写错图像撕裂

## 6. 运行 Cooker

```bash
Civ6AssetCooker_FinalRelease.exe --absolute_paths --no_mt \
  --mode XLP --platform Windows \
  --pantry   "<mod目录>" \
  --stewpot  "<mod目录>\Platforms\Windows\BLPs" \
  --config   "<SDK>\AssetModTools\Cooker\Civ6.cfg" \
  --log_path "<mod目录>\XLPs\logs" \
  "<mod目录>\XLPs\UI_Icons.xlp" "<mod目录>\XLPs\LeaderFallbacks.xlp" ...
```

（参数抄自 `<SDK>\ModBuddy\Civ6.targets` 的 `XLPCookerCmdWindows`；`--shaders` 已废弃可省。`--mode` 也支持 `ArtDef` / `Dependency`。）

> ⚠️ 路径含撇号/空格时 shell 引号易错，建议从 Python 脚本驱动 Cooker。

> ⚠️ **多领袖 mod 的纹理顺序**：Cooker 按**纹理尺寸**分组打包（实测大尺寸在前、小尺寸在后）；`UILeaders.xlp` 里 entry 的声明顺序必须与之一一同步——顺序错位可能读到错误纹理（表现为立绘错乱/金发默认领袖）。验证用**纹理名字符串法**（像素指纹法对图标无区分度）；3+ 领袖时 Cooker 会重排条目，用**两遍 Cooker** 收敛 XLP 与 BLP 物理顺序一致（输出 ALL ALIGNED）。

## 7. 接到 mod 里

- **modinfo**：每个 .blp 列进 `<Files>`；`UpdateArt`（.dep）在 **InGame 和 FrontEnd 两处**都放
- **Icons.xml**：`IconTextureAtlases`（每尺寸一行）+ `IconDefinitions`（Atlas/Index 收口）
- **ConfigData.xml（Players）**：`CivilizationIcon`/`LeaderIcon`= 你的 `ICON_*`；`Portrait="LEADER_X_NEUTRAL"`（`_DIP` 变体自动找，没有对应列）
- **FallbackLeaders.artdef**：`m_EntryName`= 你的纹理名，`m_BLPPackage`= **`LeaderFallbackImages`**（官方包名）
- **Governors 表**：`Image`/`PortraitImage`/`PortraitImageSelected` 填**纹理名**（全局查 BLP），不是 ICON_ 名

## 8. 图片处理（动漫/透明底风格）

- AI 生图工具（如 ImageGen）的 `background:"transparent"` 参数**通常无效**——输出是 RGB 白底，甚至是**假透明**（棋盘格印在 RGB 里、alpha 全 255）。别依赖它；抠完必须统计透明像素数量验证（全身 256 图应有上万透明像素）。
- **不要**用 PIL 颜色键"去白"（像素阈值）——会腐蚀主体的白色部分（白衣、高光），毁图。
- **正确**：AI 分割（rembg u2net 模型）抠图 → 透明底 + **alpha 拉实**（<10 置 0 清噪点、≥128 拉 255 防衣袍透底）。
- **领袖头像/文明徽章/兵种/建筑图标=预裁圆形**（UI 不做遮罩，方形角=界面方形）：椭圆 alpha 遮罩 + 抗锯齿 + 外圈 1% 透明边。
- **总督肖像=抠图无背景，不加圆形遮罩**（官方默认就是透明抠图人物；圆形遮罩会切发丝）。
- **立绘融入 UI**：暗角融合（边缘渐变到 UI 底色，只动 RGB 不动 alpha），消灭"深色图块嵌在渐变背景上"的突兀感。
- **总督 256 图标**：头肩特写裁切（约 crop 0.20w,0.02h,0.88w,0.72h）+ 锐化——全身图直接缩到 256 人脸只剩 20% 像素=马赛克。
- **水印**：默认只检测不裁切（平坦背景/海面会误判成水印；边缘密度阈值 ~0.015 可区分）；检出才位置感知处理，**禁固定 trim_bottom**——它会切掉源图底部（人物脚下），造成"半身/缺脚"。
