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
| 领袖立绘（选人 `LEADER_X_NEUTRAL` / 前景 `ForegroundImage` / 外交立绘） | **1024x1024** |
| 背景场景（载入 `LEADER_X_LOADING` / 外交 `LEADER_X_NEUTRAL_DIP`） | **1920x941** |

> 推荐规格（实测）：立绘统一 **1024x1024**、背景统一 **1920x941**，两档覆盖全部槽位。引擎对尺寸容忍度高，但统一两档最省心——美术只画两种画布，BLP 体积也更小。

## 5. 写 DDS 的正确姿势

- 未压缩 **RGBA8 内存序**（`PF_R8G8B8A8_UNORM`，像素按 R,G,B,A 字节写入）即可，**无需 DXT 编码器**（代价是 BLP 偏大，1920x941 约 7MB）。⚠️ 必须 RGBA 内存序：Cooker 不做通道转换、把字节流按声明格式原样搬进 BLP（CIVBLP 容器已字节级验证）；若写 BGRA 内存序则引擎 R/B 互换 → 立绘整体发蓝（暖色变冷、黑白不变）。
  - **打包后自检（健康信号）**：读 BLP 首像素——大色块为海洋/夜空的图应 **B > R**；黑白灰不变、暖冷互换 = 通道反了；半透明发蓝 = alpha 不足；写完 DDS 后立刻读回校验（`tobytes("raw","RGBA")` + 断言）可在进游戏前抓出问题。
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

> ⚠️ **多领袖 mod 的纹理顺序**：Cooker 按**纹理尺寸**分组打包（实测大尺寸在前、小尺寸在后）；`UILeaders.xlp` 里 entry 的声明顺序必须与之一一同步——顺序错位可能读到错误纹理（表现为立绘错乱/金发默认领袖）。

## 7. 接到 mod 里

- **modinfo**：每个 .blp 列进 `<Files>`；`UpdateArt`（.dep）在 **InGame 和 FrontEnd 两处**都放
- **Icons.xml**：`IconTextureAtlases`（每尺寸一行）+ `IconDefinitions`（Atlas/Index 收口）
- **ConfigData.xml（Players）**：`CivilizationIcon`/`LeaderIcon`= 你的 `ICON_*`；`Portrait="LEADER_X_NEUTRAL"`（`_DIP` 变体自动找，没有对应列）
- **FallbackLeaders.artdef**：`m_EntryName`= 你的纹理名，`m_BLPPackage`= **`LeaderFallbackImages`**（官方包名）
- **Governors 表**：`Image`/`PortraitImage`/`PortraitImageSelected` 填**纹理名**（全局查 BLP），不是 ICON_ 名

## 8. 图片处理（动漫/透明底风格）

- AI 生图工具（如 ImageGen）的 `background:"transparent"` 参数**通常无效**——输出是 RGB 白底。别依赖它。
- **不要**用 PIL 颜色键"去白"（像素阈值）——会腐蚀主体的白色部分（白衣、高光），毁图。
- **正确**：AI 分割（rembg u2net 模型）抠图 → 透明底。
- 领袖头像源图**预裁成圆形**（UI 不做遮罩，方形角=界面方形）：椭圆 alpha 遮罩 + 抗锯齿 + 外圈 1% 透明边。**文明图标保持方形**（HUD 自己圆角）。
