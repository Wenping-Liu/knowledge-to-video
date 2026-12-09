# 通用教学视频工程说明

v1.9.0 · 2026年12月9日

## 目标与数据流

教材与导学单 → 学生和教师视角模拟审稿 → 连续讲稿 → 逐句分镜及教学动作 → 配音与声学对齐 → 对象动画/人物口型/字幕/运镜 → 每知识点完整合成及独立轨。

默认Mid-century Cartoon与Serena，机构身份及素材与方法分离。通用模板不加载沐曦底色、METAX标识或曦曦人物。人物和嘴型由使用者提供，背景可无标识纯色或授权PPT底图。沐曦课程仅为测试案例。

## 工程与执行

| 层次 | 责任 |
|---|---|
| 智能体 | 核验知识 写连续讲稿和分镜 实现对象及合成动画 不切换宿主模型 |
| 教学计划 | 目标 贯穿情景 概念边界 断言来源 beats和真实声音锚点 |
| 工程JSON | scenes layers audio 顶层voice profile export 素材与审查指纹 |
| 渲染 | 已有课程沿用其Canvas渲染器 预览与视频使用同一函数 FFmpeg编码 |
| 人物 | actor/mouth分轨 有效音频驱动近似卡通口型 透明导出需验证Alpha |
| 合成 | 每点片头片尾 双栏/知识主体切换 当前旁白仅一次 短字幕与背景 |
| 检查 | 结构与计时 技术链路 真实观看和试听分别记录 |

`project.py init`使用`generic-midcentury-serena.json`创建待制作工程，尚无人物原图或完整合成实现。`characterEnabled=false`与`allowComposite=false`保护未完成工程；制作合同要求的结果仍须由智能体实现并验证，不能简单切换布尔值冒充完工。

人物导入支持`avatar.py --name`，独立图层角色为`exportRole=actor`。只添加PNG不自动有口型；需要已有嘴型层和当前配音，再执行`lipsync.py`。详细替换方法见[配置说明](../references/15-defaults-and-examples.md)。

## 声音与修改

默认Qwen3-TTS-12Hz-1.7B-CustomVoice Serena，Apple Silicon实际使用MLX；其他平台提供qwen/PyTorch适配，仍需实机测试。Azure和Breeze可选，教程及状态见[提供商](../references/10-providers-and-avatar.md)。

现有工程修改顶层`voice`与逐镜覆盖项；只改profile中的说明不一定改变有效声音。文稿/声音/表达变化后旧音频签名失效，重新生成及核听，更新所有受影响的声学锚点、动作、字幕、嘴型、运镜和成片缓存。同名图片或渲染器变化也需刷新指纹。

## 编辑与交付

每知识点独立工程与完整合成MP4，默认含首尾不超过300秒。入口选择知识点，首屏导出当前知识点，不能只能导出整课。纯知识轨、透明人物轨、正文SRT及合成SRT另交；合成SRT增加片头偏移。无字幕知识轨仍有声音。

HTML可离线预览、导入、编辑及保存；重配音和MP4重渲染需本地服务。已有内嵌当前成片的工程可下载未改版本，改稿后不能沿用旧缓存。任务配置页只生成提示，不是云端生成器。

## 当前样例与素材边界

[公共样例](demo/README.md)为第五课知识点3的纯知识轨，无机构底色及标识。本地沐曦同知识点完整合成作为测试来源；本次读取工程、既有技术记录、核对SHA及抽查代表帧，未宣称重新完整试听。证据见[本次记录](../tests/evidence/v1.9-generic-skill.json)。

旧演示视频及重复旧可执行工程已从当前树移除；[历史PNG/SVG](../assets/style-reference/notice-training/README.md)、`docs/readme/`图片、声音教程及风格配置保留，不作为新项目默认。公开代码MIT不扩展到机构角色、标识和原始教材。

## 验证

运行单元测试、`tests/run_checks.py --browser --video`及`tests/check_export.py`。模拟声音/技术测试音只验证工具链，不是教学效果证明。教学检查还要正常观看、完整试听并核对初中生理解路径、首次定义、动作解释力、遮挡、嘴型及导出内容。

## 上游方法与运行依赖

[Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar)提供具名风格和影片方法；[huashu-art-motion](https://github.com/alchaincyf/huashu-art-motion)提供分镜与动画检查参考；[Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS)与[MLX Audio](https://github.com/Neywa-Labs/mlx-audio)用于本地声音。具体用途和许可边界见[配置说明](../references/15-defaults-and-examples.md)。HyperFrames、Remotion属于按宿主和项目选择的实现，不能称为本测试课程的实际渲染来源。
