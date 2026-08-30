# 文明6 Mod 制作 Skill（civ6-mod-making-kit）

> 一份沉淀了从零到一全流程踩坑经验、可直接喂给 AI 助手使用的《文明6》(Sid Meier's Civilization VI) mod 制作方法论。

## 这是什么

这不是一个 mod，而是一份**制作 mod 的方法论 + 知识库 + 工具集**，打包成标准的 **AI Skill 格式**。

它回答了这些"想当然会翻车"的问题：

- 为什么 mod 的文本在游戏里显示成 `LOC_XXX` 代码？→ 文本要**双加载**到两套数据库
- 为什么新单位/区域不生效？→ 一切实体都是 **Type**，必须先注册、必须挂 `TraitType`
- 为什么一个 modifier 写对了却全局生效？→ **挂载表**决定生效范围，Collection 决定作用对象
- 为什么自定义区域的 3D 模型显示成"平地"？→ 需要 **Districts.artdef + Landmarks.artdef 两级** artdef
- 为什么自制立绘/图标怎么都不显示？→ BLP 包名必须是**官方标准名**，自定义名会被静默忽略
- 为什么"能选领袖但一点开始游戏就报错"？→ `Database.log` 里搜 `Failed Validation`

所有结论都来自真实 mod 项目的反复验证——包括成功路径和血泪教训。

内置**原版数据速查表**（常用表结构、1000+ ModifierType、300+ RequirementType、官方枚举值，全部预生成自游戏文件）：AI 写 mod 时按表精准查询，不必反复遍历原版文件——**省 token，也省时间**。

## 模型适配说明

> ⚠️ 本 skill 主要在**免费 DeepSeek**、低价 **GLM（glm-5.3-flash）** 与 **HY4** 上测试迭代。
> **GPT / Claude 等模型的工作方式可能与此不符**（对文档的遵循度、工具调用习惯、上下文管理策略不同），使用时请根据所用模型自行调整流程与检索节奏。

## 作者

**月晓雪**（月晓雪）

- 本项目的动机与说明见 [DISCLAIMER.md](./DISCLAIMER.md)
- 如果你觉得这份资料对你有帮助，欢迎 ⭐ Star；如果你在创意工坊或社区的原作被本资料参考且感到不适，请联系我，我会立即处理。
- 第一次用 GitHub？上传步骤见 [GITHUB_UPLOAD_GUIDE.md](./GITHUB_UPLOAD_GUIDE.md)

## 目录结构

```
civ6-mod-making-kit/
├── SKILL.md                    # Skill 入口：何时使用、铁律速查、标准工作流
├── docs/                       # 方法论深度文档（10 章）
│   ├── 01-mod-structure.md     #   ① mod 结构、modinfo、Action 体系
│   ├── 02-database-and-types.md#   ② 数据库与 Type/Trait 绑定
│   ├── 03-modifier-system.md   #   ③ Modifier 五层结构与挂载表
│   ├── 04-text-localization.md #   ④ 文本本地化（最大的坑）
│   ├── 05-lua-scripting.md     #   ⑤ LUA 脚本铁律
│   ├── 06-icons-colors.md      #   ⑥ 图标/颜色独立数据库
│   ├── 07-artdef-3d-music.md   #   ⑦ artdef / 3D 模型 / 音乐复用
│   ├── 08-blp-art-pipeline.md  #   ⑧ BLP 美术管线（纯命令行）
│   ├── 09-debugging.md         #   ⑨ 故障诊断
│   └── 10-full-checklist.md    #   ⑩ 从零到一完整清单
├── references/                 # 速查表 + 资源清单（由脚本预生成）
│   ├── vanilla-cheatsheet.md   #   常用表结构 + 官方枚举值 + 精准检索策略
│   ├── vanilla-modifiers.md    #   官方 ModifierType/RequirementType 全清单
│   └── resources.md            #   权威资源清单（Sukritact Wiki 等）
├── scripts/                    # 可复用工具脚本
│   ├── column_check.py         #   表/列名校验（对照官方 schema）
│   ├── key_check.py            #   文本键查重（防撞官方键）
│   ├── scan_logs.py            #   日志快速诊断
│   └── gen_cheatsheet.py       #   重新生成 references/ 速查表
├── LICENSE                     # MIT
├── DISCLAIMER.md               # 免责声明
└── README.md                   # 本文件
```

## 使用方法

### 方式一：作为 AI 助手的 Skill（推荐）

把整个文件夹放进你所用 AI 助手的 skills 目录（例如 WorkBuddy 为 `~/.workbuddy/skills/`），然后对 AI 说：

> "帮我做一个文明6 mod：……（描述你的想法）"

AI 会加载 `SKILL.md`，按铁律和标准工作流帮你产出 mod，避免绝大部分新手坑。

### 方式二：作为知识库阅读

直接读 `docs/` 下的 10 章文档，从 `10-full-checklist.md` 的完整清单开始对照着做，踩坑时回到对应章节查原因。

### 方式三：使用工具脚本

```bash
# 0. 生成/更新原版速查表（写 mod 前跑一次；游戏大版本更新后重跑）
python scripts/gen_cheatsheet.py --game "<游戏安装目录>"

# 1. 校验你的 mod 里每个表的列名是否都存在于官方 schema
python scripts/column_check.py --game "<游戏安装目录>" --mod "<你的 mod 目录>"

# 2. 文本键与官方查重（防止撞键导致整个文本文件失效）
python scripts/key_check.py --game "<游戏安装目录>" --loc "en_US" --keys "你的 LOC_ 键列表文件"

# 3. 快速诊断 mod 为什么没生效/报错
python scripts/scan_logs.py --logs "<游戏日志目录>"
```

## 环境约定

- 游戏版本：最终版补丁（含《风云变幻》Gathering Storm，规则集 `Expansion2`）
- 无 ModBuddy 依赖：美术打包用 SDK 命令行工具（详见 docs/08）

## 许可证

[MIT](./LICENSE) © 2026 月晓雪

## 致谢

- [Sukritact Modding Wiki](https://sukritact.github.io/civilization-modding-wiki/)
- [Hemmelfort 中文教程](https://hemmelfort.github.io/civ6/)
- CivFanatics 社区《Using Modifiers》系列
- Steam 创意工坊中所有无私奉献的 mod 作者
- 使用者“HA会长”为我补充的准确背景图片尺寸数据以及使用体验反馈。
