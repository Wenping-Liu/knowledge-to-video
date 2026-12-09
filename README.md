# Knowledge to Video

把教材、教案或导学单制作成可编辑的教学动画，按知识点独立导出完整视频。

**通用版 v1.9.0：默认不预置机构底色、METAX标识或固定人物。** 使用者可以换人物、配音和PPT背景；已完成的沐曦课程仅作为测试案例。默认画风仍为Mid-century Cartoon，不改回旧白底PPT式画面。

[当前纯知识动画](docs/demo/README.md) · [首次使用](references/09-user-guide.md) · [人物声音背景更换](references/15-defaults-and-examples.md) · [生产标准](references/14-production-standard.md) · [声音定制教程](docs/breeze/README.md)

![当前Mid-century Cartoon知识动画 无机构底图与标识](docs/demo/media/current-knowledge.jpg)

## 最后导出什么

每个逻辑完整的知识点是一支独立短片，含片头片尾默认不超过五分钟。不是按镜头导出，也不是只交一支全课拼接。

| 交付 | 内容 |
|---|---|
| 每知识点完整合成MP4 | 课次与知识点封面 → 动态人物引入 → 知识动画主体 → 人物总结 → 片尾；包含配音、短字幕及背景 |
| 纯知识动画MP4 | 有旁白，无人物与机构背景，默认不烧录旁白字幕 |
| 独立人物透明轨 | 已授权人物动作和当前配音驱动的卡通口型；需实际人物与嘴型素材 |
| 正文SRT及合成SRT | 语义短句无标点；合成字幕加片头时间偏移 |
| 可编辑HTML与工程 | 旁白、文字、对象、素材、图层、时间轴、声音和来源记录 |

课程入口首屏选择知识点，点击“导出当前知识点视频 MP4”，每次只下载选中知识点完整合成。独立SRT和人物轨另有出口。用户明确不需要人物、合成字幕或只要HTML时按其范围记录；素材缺失不能冒称完整合成已交付。

完整合成保留两种布局：引入时知识加人物双栏；主体放大知识动画；衔接和总结适量切回。背景铺满全画幅，不加无意义蓝线、黑色字幕框或意外空带。纯知识轨保留少量关键词、必要数据和概念首次出现的短定义。

## 默认值与更换

- 画风：Mid-century Cartoon，连续对象状态变化，平面色层、可控断墨轮廓与清晰文字。保留原图片、SVG、风格配置及教程，旧白底资源属于可选参考。
- 配音：Qwen3-TTS-12Hz-1.7B-CustomVoice **Serena**。可换Azure晓晓、Breeze Voice ID或授权录音；改声音后重新生成全部相关计时。
- 人物：不预置身份。使用者提供透明人物、动作及嘴型素材；仅PNG不能自动变成动态对口型角色。沐曦测试使用的是曦曦，也称CC。
- 背景：无机构标识纯色，或使用者提供的PPT开头、正文和结尾底图。沐曦紫色底图与METAX不属于默认资源。

详细字段、命令和重新导出流程见[配置与测试案例](references/15-defaults-and-examples.md)。角色、背景和模型素材各自保留许可，安装Skill不等于获得私有素材。

## 开始使用

```sh
git clone https://github.com/Wenping-Liu/knowledge-to-video.git
cd knowledge-to-video
python3 scripts/doctor.py --check
# 首次实际制作且缺依赖时
python3 scripts/setup.py --yes
```

将整个文件夹放入宿主支持的技能目录，或直接让智能体读取`SKILL.md`。只更新Skill不下载声音模型。首次模型可能占数GB，已有环境优先复用；只导入录音可用`setup.py --yes --voice none`。安装说明见[运行环境](references/runtime.md)。Codex是已验证宿主，其他宿主需要文件读写和本地执行工具并另做验证。

可直接交给智能体：

> 使用 $knowledge-to-video，根据我提供的导学单，为初中生制作讲解。先合并零散知识并核验逻辑，再写连续讲稿及逐句动画分镜。每知识点独立视频，含片头片尾不超过五分钟。用Mid-century Cartoon与Serena；人物用我提供的授权素材，背景无机构标识。每支含封面、动态人物引入、知识动画、短句无标点字幕、总结和片尾；主体放大知识动画，衔接时切回双栏。HTML首屏可独立导出当前知识点完整MP4，另交纯知识轨、透明人物轨、SRT与来源记录。先完成一个完整样片。

已确认样片可直接续做。流程讲解先总览步骤数及名称，再讲第一步、第二步，最后同序回顾；知识讲解不展开已单独录制的操作，不说“某教材里面”。教材引用保留在资料记录。

## 编辑与导出

通过交付目录的本地启动入口进入HTML。修改旁白、声音或素材后，旧音频/成片缓存失效；重新配音、核听、对齐对象/口型/字幕/运镜，再导出。不要只改文字后下载旧视频。

内嵌HTML可离线预览、编辑、导入音频、保存HTML/JSON；MP4重渲染及自动配音需要本地服务。含当前成片缓存的具体工程可下载未改版本，缓存能力以实际工程为准。

模板初始化只产生创作起点。人物未配置时`characterEnabled=false`，合成未实现时`allowComposite=false`；这些保护不是交付标准，也不能直接改true来代替制作。智能体需按分镜完成教学动画、角色口型、首尾及布局切换，并实测下载。

```text
课程入口/
  知识点选择.html                 # 首屏选择并导出当前知识点
  01-知识点名称/
    知识点名称-合成版.mp4         # 每点主交付
    知识点名称-知识动画.mp4
    启动编辑器.command            # 按系统提供入口
    可编辑工程/编辑器.html 工程数据.json 动画代码/ 图片/ 配音/
    剪映素材/正文字幕.srt 合成字幕.srt 透明人物/ 分镜配音/ 分镜画面参考/
    资料与来源/讲稿 分镜 教材依据 来源清单 核验记录 交付清单
  02-知识点名称/...
```

目录表示制作合同，不能把尚未生成的文件列为已交付。详见[交付与清理](references/07-delivery-and-cleanup.md)。

## 测试案例与旧版本整理

沐曦课程已完成的第五课知识点3合成用于本次核查：曦曦/CC、Serena、课程底图、短字幕及双栏/知识主体切换。公共页面展示其无机构底图和标识的**纯知识轨**，完整合成保留在本地课程交付中；公开纯知识样例不冒充完整合成。

此次读取工程及既有渲染记录、核对文件指纹并抽查五个代表时刻，不声称重新完整试听或已有跨学科效果实验。记录见[本次验证](tests/evidence/v1.9-generic-skill.json)。五个旧展示视频、重复的旧可执行示例及过期说明已从当前版本移除，独有PNG/SVG移至[风格参考](assets/style-reference/notice-training/README.md)。历史Git记录保留，不改本地已交付课程。

## 验证与限制

```sh
python3 -m unittest discover -s tests -p 'test_*.py'
python3 tests/run_checks.py --out ../knowledge-to-video-check --browser --video
python3 tests/check_export.py --out ../knowledge-to-video-export-check
```

技术测试音不代表教学配音。完整成片仍需正常观看、试听、核对知识、首定义、动作、遮挡、静音闭嘴与下载版本。Apple Silicon/MLX已实测，其他平台实际推理与渲染需实机验证。旧证据按版本保留：[v1.8技术回归](tests/evidence/v1.8-production-contract.json)，不与本次检查混写。

## 上游参考与声音定制

- [Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar)：Mid-century Cartoon与代码驱动影片方法，使用Codex适配，不调用Claude CLI。
- [huashu-art-motion](https://github.com/alchaincyf/huashu-art-motion)：分镜、解释动画和画面检查。
- [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS)与[MLX Audio](https://github.com/Neywa-Labs/mlx-audio)：本地配音；模型及许可单独处理。
- [huashu-design](https://github.com/alchaincyf/huashu-design)：早期README展示组织参考，非课程画风默认。
- [Breeze声音教程](docs/breeze/README.md)：设计、克隆、本地化和自选Voice ID；可选方案，不是默认Serena来源。

用途与依赖边界详见[配置说明](references/15-defaults-and-examples.md)。沐曦课程使用现有Canvas与FFmpeg，其他项目按宿主和现有工程选框架。感谢沐曦公司及团队对课程测试的支持；测试使用不代表机构资产授权给所有使用者。

原创代码与Skill文档采用[MIT](LICENSE)，教材、模型、角色及标识遵循各自许可，见[NOTICE](NOTICE.md)。

## 保留的历史图片与可选画风

以下是沐曦课程早期画面及动图，保留用于素材和风格参考，不是通用默认模板。新项目不自动继承机构、角色或旧白底风格。

### 把抽象概念变成看得见的关系

| 01 · 文字怎样变成模型的输入 | 02 · Transformer 怎样利用上下文 |
|---|---|
| [![Token切分示意：同一句话可以采用不同切分方式](docs/readme/01-token.png)](docs/readme/01-token.png) | [![注意力教学示意：问题与通知内容建立不同强度的关联](docs/readme/02-context.png)](docs/readme/02-context.png) |
| 用同一句话演示切分差异，并说明具体切法由配套分词器决定。 | 从读书会通知进入上下文，再解释关联计算及比喻边界。 |

### 把程序分工变成有顺序的流程

| 03 · 用提示词和消息组织一次对话 | 04 · 从模型权重到可调用的服务 |
|---|---|
| [![消息角色示意：system、user和assistant分别放入角色信封](docs/readme/03-messages.png)](docs/readme/03-messages.png) | [![运行链路示意：模型权重、推理程序、API服务和应用](docs/readme/04-service.png)](docs/readme/04-service.png) |
| 用角色信封帮助理解消息分工，同时补充真实聊天模板的作用。 | 沿着请求经过的环节，分清文件、执行计算的程序、服务和应用。 |

### 把调用过程与检查依据连起来

| 05 · 读懂 API 请求与返回 | 06 · 保存无资料基线并检查回答 |
|---|---|
| [![API课程画面：漫画传送装置、地址模型凭证和结果核查](docs/readme/05-api.png)](docs/readme/05-api.png) | [![基线课程画面：固定题集、原始回答与核查档案](docs/readme/06-baseline.png)](docs/readme/06-baseline.png) |
| 说明地址、模型、凭证，以及服务探测、回答内容和实际返回方式。 | 保留可比较的原始回答，核对题目覆盖、内容依据和交接记录。 |

### 让对象在画面里完成动作

<p align="center">
  <img src="docs/readme/service-flow.gif" alt="第二课服务链路动画片段：请求与返回沿模型权重、推理程序、API服务和应用之间移动" width="100%">
</p>

<p align="center"><sub>从知识点 04 成片截取的 6 秒无声动图。正式视频可包含统一女性旁白；GIF 仅展示画面动作。</sub></p>

---
