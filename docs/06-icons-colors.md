# ⑥ 图标 / 颜色（独立数据库）

## 1. 铁律

**图标表走 `UpdateIcons`（IconManager 库），颜色表走 `UpdateColors`（ColorManager 库）——绝不能放进 gameplay XML（UpdateDatabase）**，否则报"表不存在"。

## 2. 图标系统（IconManager 独立数据库）

### 2.1 复用官方图标：IconAliases（最省事）

```xml
<IconAliases>
  <Row Name="ICON_CIVILIZATION_X" OtherName="ICON_CIVILIZATION_ENGLAND"/>
  <Row Name="ICON_UNIT_X" OtherName="ICON_UNIT_APOSTLE"/>
</IconAliases>
```

### 2.2 自制图标：多尺寸 + Atlas

一个图标要在各界面都显示，需**按尺寸各出一份 .dds + .tex**（见 docs/08），再在 `IconTextureAtlases` 里每个 IconSize 一行，最后 `IconDefinitions` 用 `Atlas="..." Index="0"` 收口。

```xml
<IconTextureAtlases>
  <Row Name="ICON_ATLAS_X_CIV" IconSize="256" IconsPerRow="1" IconsPerColumn="1"
       Filename="ICON_CIVILIZATION_X_256"/>
  <!-- 每个尺寸一行 -->
</IconTextureAtlases>
<IconDefinitions>
  <Row Name="ICON_CIVILIZATION_X" Atlas="ICON_ATLAS_X_CIV" Index="0"/>
</IconDefinitions>
```

**实战标准尺寸**（缺哪个尺寸哪个界面空白）：

| 用途 | 尺寸 |
|------|------|
| 文明图标 | 22/30/36/44/45/48/50/64/80/256 |
| 领袖头像 | 32/45/50/55/64/80/256 |
| 单位图标 | 22/32/38/50/80/256 |

### 2.3 IconAliases 的边界（外键陷阱）

`<IconAliases>` 的 `OtherName` 只能引用**已加载**的图标。

- DLC 图标（如 `ICON_GOVERNOR_*`，总督是《迭起兴衰》内容）在 mod 加载时**还没注册** → `FOREIGN KEY constraint failed`
- **DLC 永远在自定义 mod 之后加载到前端库** → 无法在 mod 里 alias DLC 图标

**解决方案**：DLC 专属图标全部**自建**（进自己的 BLP + IconDefinitions 直接定义，不要 IconAliases）。基础游戏图标（如 `ICON_BUILDING_TEMPLE`，在 `Base/Assets/UI/Icons/`）可以安全 alias。

### 2.4 特殊表

- `GovernorPromotions` 表**没有 Icon 列**——官方用通用图标 `ICON_GOVERNOR_GENERIC_PROMOTION`；自建晋升用 IconAliases 指过去即可。
- 字体图标（城市栏显示）：需要 `ICON_ATLAS_FONT_..._BASELINE_N` 条目，Name 用区域 Type。

### 2.5 圆形还是方形？按 UI 槽位定（游戏实测）

| UI 槽位 | 形状 |
|---------|------|
| 文明徽章 / 兵种图标 / 领袖头像 / **建筑图标** | **圆形**（四角 alpha=0） |
| **总督肖像** | **抠图无背景（非圆形！）**——官方默认就是透明抠图人物 |
| 总督晋升徽章 | 方形（暂定待实测，唯一保留方形的槽位） |

- 源图就算画的是圆形图案，只要外层是不透明方块，UI 圆槽一套就**露方角**。
- 生成立绘/图标时对 AI 明确要求 `circular medallion, contained within the circle`，然后裁到圆盘外接框。
- 圆/方结论必须**游戏实测**再定稿：建筑图标曾被凭推断写成"方形"，实测是圆形——推广前先做像素级模拟。

## 3. 颜色系统（ColorManager 独立数据库）

```xml
<PlayerColors>
  <Row Type="LEADER_X" Usage="Unique" PrimaryColor="COLOR_STANDARD_YELLOW_MD" SecondaryColor="COLOR_STANDARD_GRAY"/>
</PlayerColors>
```

可直接引用 `COLOR_STANDARD_*`（官方已定义），无需自定义 Colors 表。

## 4. 图像字段填"纹理名"不是 ICON_ 名（三个易错点）

1. **`Governors.PortraitImage` / `PortraitImageSelected` / `Image`** → Lua 里直接 `SetTexture(值)`，**全局按纹理名查 BLP**（`ICON_GOVERNOR_CARDINAL` 这类并不存在于 IconDefinitions）；控件约 206x208，给 256 方图正好。
   - ⚠️ **两个隐形坑（实测"总督没图"的完整根因）**：
     - `Image="GOVERNOR_X"` 会让 UI 去找 **`ICON_GOVERNOR_X`**，且还有 `_FILL`/`_SLOT`/`_PROMOTION` 三个变体——**缺一个就空白**。四个条目可指向同一个 Atlas 同一 Index（省图）。
     - `PortraitImage` 必须写**完整纹理名含 `_256` 后缀**（如 `GOVERNOR_X_256`），**引擎不会自动补后缀**。
2. **`Players.Portrait="LEADER_X_NEUTRAL"`** → 外交界面**自动**找同名的 `LEADER_X_NEUTRAL_DIP`，无需在 xml 里配置（尺寸规格：立绘竖版 1:1 直显 / 背景横版 1920x1080，见 docs/08）。
3. 手写 DDS 时 `dwPitchOrLinearSize` = **每行字节数 width×4**，不是整图字节数，写错图像撕裂（详见 docs/08）。
