# 默认配置 更换方法与测试案例

先看[六步使用教程](09-user-guide.md)，需要更换配置时再查下表。

| 需要做什么 | 对应说明 |
|---|---|
| 查默认值及沐曦测试配置 | [默认与案例](#通用默认与课程案例分开) |
| 更换人物和口型 | [更换人物](#更换人物) |
| 更换音色或导入录音 | [更换声音](#更换声音) |
| 更换底图 片头片尾或画风 | [背景与画风](#更换背景-片头片尾与画风) |
| 查样例和核验范围 | [当前样例](#当前样例与真实核查范围) |
| 查参考库 | [GitHub参考](#参考的github仓库) |

## 通用默认与课程案例分开

| 项目 | 通用默认 | 沐曦课程测试使用 |
|---|---|---|
| 单元 | 每知识点独立合成 含首尾不超过300秒 | 第五课三个知识点分别导出 |
| 画风 | Mid-century Cartoon 连续物件机制动画 | 同一画风 各知识点允许浅色场景差异 |
| 人物 | 不预置身份 使用者提供授权动态人物及嘴型素材 | 曦曦 亦称CC 卡通猫 非真人 |
| 声音 | Qwen3-TTS-12Hz-1.7B-CustomVoice Serena | 同一模型 Serena MLX 本地配音 |
| 背景 | 无标识纯色 或使用者的PPT底图 | 使用者授权的沐曦紫色底图及METAX标识 |
| 字幕 | 纯知识轨不烧录 合成默认显示短句无标点 | 同标准 |
| 排版 | 引入双栏 主讲知识主体 回顾双栏 | 已在课程合成中使用 |

**案例中的沐曦背景、标识、人物身份不是通用默认。**仓库不附这些原始素材，不下载或硬编码公司资产。保留的旧课程图片仅作为历史风格参考，不能因其中有机构或角色就自动复用到新课。没有人物素材时先完成知识动画并明确缺项；使用者同意无人物后才交付省略人物版。

`assets/profiles/generic-midcentury-serena.json`是默认模板；`xixi-midcentury-serena.json`和`xixi-comic-serena.json`仅是历史测试/可选配置，不代表默认。白底漫画是保留的可选风格，不覆盖Mid-century Cartoon。`deliveryPolicy`记录制作要求，运行代码不会仅凭此字段自动生成角色与合成。`characterEnabled`与`export.allowComposite`是就绪开关，须在素材和实现检查通过后设置。

## 更换人物

1. 提供授权人物透明PNG、动画帧或带Alpha视频；做卡通口型还需闭嘴及开口嘴型精灵。记录来源与许可。只给一张PNG只能完成静态导入，不能称为动态口型人物。
2. 在项目中复制素材，使用相对路径。基础导入示例：

```sh
python3 scripts/avatar.py --project 工程数据.json --image 人物.png --name 我的讲解员
```

该命令添加独立`exportRole=actor`图层；旧内部ID`xixi-avatar`仅用于兼容已有工程，不表示素材身份。人物名称位于`profile.character.name`，开头自我介绍、片头/片尾角色名和画面标签也要同步改，不能只换图片。

3. 按项目实现动作、姿态和嘴型层：人物为`exportRole=actor`，嘴型为`exportRole=mouth`。确认素材尺寸、脸部锚点、`avatarCanvas`以及双栏构图；人物不进入纯知识轨。
4. 当前有效配音生成后，对已有嘴型层执行`python3 scripts/lipsync.py --project 工程数据.json`。它刷新已有精灵控制，不生成角色原画。包络加真实语音活动范围只实现近似卡通口型，不能声称音素级或完整3D骨骼。
5. 检查静音闭嘴、眨眼/挥手不过度、嘴随人物移动、透明轨真正有Alpha。重新渲染人物与合成，试听引入和回顾、检查全部过渡。

## 更换声音

新建项目：复制profile后修改其中`voice`，再用`project.py init --profile 我的配置.json`。现有项目：修改**工程顶层`voice`**并检查每镜的声音覆盖、`delivery.direction`；只改profile里的说明不一定改变有效声音。默认值为Serena、Chinese、speed=1、temperature=0.65、seed=42；平台后端依已安装环境选择MLX或qwen/PyTorch，不强制其他机器使用MLX。

可选Azure晓晓、Breeze自选Voice ID或导入授权录音，见[10 提供商](10-providers-and-avatar.md)与[11 Breeze](11-breeze-api.md)。密钥只在本机，不能写入工程或Git。先试听确认语速与专名，英文项目名按原名朗读，不强加中文译名。

更换后执行：受影响全支镜头重配音 → 重新核听与声学对齐 → 教学节拍/首定义/对象动作 → 字幕 → 嘴型 → 合成运镜与首尾偏移 → 重新渲染并替换导出缓存。旧声音、计时及成片签名须失效，不能新文稿下载旧MP4。

## 更换背景 片头片尾与画风

- 背景：默认可用无标识纯色。需PPT底图时由使用者提供开头、正文、结尾三类素材；复制入工程，按`background-opening`、`background`、`background-closing`角色配置。没有单独正文底图时可用干净裁切或纯色，不固定紫色。
- 片头标题可编辑，显示课次、知识点序号和名称；片尾谢谢观看。图片自带文字不重复叠字；新课不能沿用案例公司名或商标。变更图片后重算裁切与安全区，片头长度改变后更新合成SRT偏移和镜头时间。
- 构图由项目`assembly`及渲染器实现。双栏和知识主体切换的`knowledgeRect`、`actorRect`、`focusRect`及camera时间需要适配新素材；这些是既有课程约定，通用脚手架不会自动识别所有字段，须核对本项目实现。
- 画风：默认奶油纸色`#F4EAD5`、墨色`#2B2420`，辅色`#E4613F #E8B43A #3FA7A0 #8ACFC6`；允许按学科调整。平面色层、可控断墨轮廓、编号章与连续对象动作；文字及连线端点稳定，不能用随机抖动弄乱。替换风格时修改profile并实际重画对象，单改`style`说明不会改成片。
- 不删图片、SVG、配色或风格参考来解决旧版本混杂。保留的白底资源位于`assets/style-reference/notice-training/`和`docs/readme/`，其用途在各目录说明，属于可选参考。

## 当前样例与真实核查范围

公共入口为[当前样例](../docs/demo/README.md)，播放第五课知识点3《常见知识库项目》的纯知识动画，移除了公共展示中的机构底图和标识。它是知识轨展示，**不宣称它本身包含人物、字幕和首尾**；完整合成核查使用本地已完成的沐曦课程。

2026年12月9日对已完成的第五课知识点3合成片核查：读取真实工程、声音配置与既有技术渲染记录，核对文件SHA，抽查片头、双栏、知识主体、回顾、片尾五个时刻。完整片约143.6秒，1280×720，30fps；角色为曦曦/CC，Qwen3-TTS Serena，紫色课程背景，单条旁白、短字幕与布局切换。此次为配置和抽帧核查，不冒称重新完整观看试听，也不将它作为所有平台或所有学科教学效果证明。技术细节见[本次证据](../tests/evidence/v1.9-generic-skill.json)。

旧版五个演示MP4、重复旧可执行示例及过期演示说明从当前树移除。独有PNG/SVG已迁移保留，声音教程、风格配置和来源资料保留。历史版本可经Git追溯，不重写Git历史；未修改本地已交付课程。

## 参考的GitHub仓库

核对日期2026年12月9日，按实际用途区分：

| 仓库 | 本Skill采用的部分 | 边界 |
|---|---|---|
| [Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar) | Mid-century Cartoon具名风格与代码驱动影片的创作方法 | 读原STYLE 按Codex工具适配 不调用Claude CLI 不因安装就自动获得所有运行工具 |
| [huashu-art-motion](https://github.com/alchaincyf/huashu-art-motion) | 分镜 解释动画语法 对象动作和画面审查方法 | 创作方法参考 非默认渲染器 |
| [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) | Serena本地语音模型与配音能力 | 模型单独下载 许可按模型卡 |
| [MLX Audio](https://github.com/Neywa-Labs/mlx-audio) | Apple Silicon的本地TTS执行适配 | 原Blaizzy/mlx-audio地址已重定向 非所有平台必选 |
| [huashu-design](https://github.com/alchaincyf/huashu-design) | 仓库早期README展示结构 | 不决定课程动画画风 不是运行依赖 |

当前课程实际使用现有Canvas工程与FFmpeg合成；不要把可选HyperFrames或Remotion写成该样例的实际渲染来源。引用方法、复制代码和运行依赖分别记账；复制上游代码或字体时保留对应许可与CREDITS。教学教材放知识依据中，不作为旁白来源报幕。
