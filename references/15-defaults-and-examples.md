# 默认素材与替换方法

## 用户只给知识点时

默认采用曦曦卡通人物、Serena普通话配音、紫色片头正文片尾、Mid-century Cartoon知识动画。无需再次向用户索取这些素材，也不再要求用户确认沿用默认。用户明确要求更换的项目才覆盖，其余保留。

素材入口：`assets/defaults/manifest.json`；默认配置：`assets/profiles/xixi-midcentury-serena.json`。清单列出文件校验值、透明动作帧、五个嘴型、嘴部跟踪位置、人物画布和已验证的合成布局。代码MIT许可不覆盖人物、商标及模板的权利，见默认素材NOTICE。

## 从新知识点到可编辑成片

1. 首次准备环境：`python3 scripts/setup.py --yes`。Serena和声学对齐模型分别下载；Apple Silicon使用MLX，其他平台使用PyTorch，ASR与TTS分开安装以避免版本冲突。不上传模型权重或个人运行配置。安装后运行doctor。
2. `python3 scripts/project.py init --out <知识点目录> --title "<课程或知识点名称>"`。会自动接入角色、模板和合成器；此时只有创作草稿，不是已完成视频。
3. 智能体依据知识点／教材编写新讲稿、教学目标、逐句beats和分镜JSON，创作对象动画。使用`storyboard.py --project <工程数据.json> --storyboard <分镜.json>`导入；默认素材会附加到每个镜头。完整教学合同见02、03、08号参考。图形可以是基础图层，或在本工程renderer.js实现自定义组件，预览与导出共用代码。
4. `voice.py --project <工程数据.json>`生成当前Serena配音并按声学位置校准。`lipsync.py --project <工程数据.json>`按真实音频更新五个嘴型；这是卡通近似口型，不称为音素级或3D骨骼动画。静音闭嘴。
5. 检查首次定义、文字遮挡、镜头完整时长及语义运镜。开场双栏，讲解主体放大知识画面，语义衔接与总结切回双栏。`assembly.camera.cuts`使用sceneId／真实语音锚点，不按固定秒数循环。
6. `render.py --project <工程数据.json>`生成完整合成；`package.py --project <工程数据.json>`整理交付。点击实际HTML导出按钮和保存功能复核版本；核听是否漏读。主片含片头、人物引入、知识动画、总结、片尾；正文字幕与带片头偏移的合成字幕单独交付。

每个知识点独立工程和合成MP4，默认含首尾不超过五分钟。不要复用旧课程旁白、字幕或缓存成片，不把占位方块当成教学动画。旧课程只供构图和教学机制参考。

## 默认文件

| 配置 | 路径或行为 |
|---|---|
| 曦曦动作 | `assets/defaults/xixi/frames/` 透明WebP动作帧 |
| 嘴型 | `assets/defaults/xixi/mouths/` 五个PNG及manifest跟踪位置 |
| 紫色模板 | `assets/defaults/backgrounds/` 片头 正文 片尾 |
| Serena | Qwen3-TTS 12Hz 1.7B CustomVoice seed42 temperature0.65 speed1 |
| 初始排版 | 1280×720 知识区与人物旁区分轨 |
| 字幕 | 纯知识轨默认不烧录 完整合成短句无标点 |
| 模型 | 安装到本机共享缓存 不包含在Git仓库 |

## 更换默认配置

用户只改一项时保留其余项。更改后使受影响配音／字幕／嘴型／成片失效，再生成和验收。

- 人物：导入授权透明PNG、动作帧或Alpha视频，并替换actor和mouth层；单张PNG不是动态口型。`avatar.py --project <工程数据.json> --image <人物.png> --name <名称>`会替换旧人物及嘴型，需另外配置新嘴型和脸部位置。不得保留曦曦嘴型贴在新人物上。人物在avatarCanvas中定位，合成中的大小位置由assembly.actorRect控制。
- 声音：修改工程顶层voice及逐镜delivery，先试听，再重配、对齐并刷新口型。Serena默认不改；可显式采用Azure、Breeze或导入录音，见10、11号参考。
- 模板：替换background-opening、background、background-closing角色图片，保持相对路径。片头知识点标题与固定系列标题分开，不重叠。片尾原图已含谢谢观看，不重复叠字。变更片头时长时同步更新合成SRT偏移。
- 无品牌：显式指定`--profile assets/profiles/generic-midcentury-serena.json`，不会附加曦曦或紫色模板；新增人物和合成需另行配置。

## 复用与交付边界

安装Skill及准备环境后，用户可只给知识点，智能体完成内容和动画创作；初始化命令本身不会理解知识点或自动写好所有讲稿。每点交付带runtime、相对素材、编辑器HTML和跨平台启动入口的完整文件夹。离线HTML可编辑保存副本；自动配音和重新渲染需本地服务。不同电脑首次运行需准备依赖和模型。

本版本实测范围见`tests/evidence/v2.0-default-assets.json`。既有五课保持原状；新素材与合成器是复用其布局和角色，不保证任意新主题无需教学与视觉核验即可达到相同教学效果。

## 上游

[Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar)提供Mid-century Cartoon风格参考；[Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS)提供Serena模型；[Qwen3-ASR](https://github.com/QwenLM/Qwen3-ASR)提供真实声学对齐。当前实现沿用Canvas与FFmpeg，不把可选HyperFrames或Remotion称为已完成课程的实际实现。
