# 句式库

按槽位取用。中文可直接粘贴；英文用于以英文为工作语言的 Agent 或视频模型。英文列不是直译，是按英文 prompt 习惯重写的。

## A. 质量基准与参照出处

| 中文 | English |
|---|---|
| 使用 Blender，以照片级真实的质量重建…… | In Blender, rebuild … at plate-photography quality. |
| 仿佛有人带着现代电影摄影机穿越回……拍下这段影像。 | As if a modern cinema camera and crew were transported back to … and rolled on it. |
| 画面要经得起"这是实拍还是 CG"这一问。 | It has to survive the question: is this a plate or a render? |
| 目标不是"高精度模型"，是"一段可信的影像"。 | The target is not a high-poly asset; it is footage you would believe. |
| 参照〔某部电影 / 某位摄影师 / 某组实拍照片〕的质感。 | Match the texture of 〔film / photographer / photo set〕. |
| 追求纪录片摄影，不是概念图。 | Documentary photography, not concept art. |

## B. 世界与对象（可验证属性）

| 中文 | English |
|---|---|
| 重建为一个完整、可信、可从不同机位拍摄的三维世界。 | Rebuild it as a complete, plausible 3D world that holds from any camera position. |
| 镜头能到的地方都要建，镜头到不了的地方也要建。 | Build what the camera reaches and what it doesn't. |
| 空间关系必须自洽：桥的高度、河宽、街宽与人的尺度能对上。 | Spatial relationships must close: bridge clearance, river width, street width and human scale must agree. |
| 每一处都要能回答"它为什么在这里"。 | Every element must answer why it is there. |

## C. 证据与研究

| 中文 | English |
|---|---|
| 尽可能搜集相关历史文献、建筑图纸、地图、绘画和学术复原资料。 | Gather period documents, architectural drawings, maps, paintings and scholarly reconstructions. |
| 尊重史实，不能有任何史实错误。 | Stay historically accurate; no factual errors. |
| 两者冲突时，以〔学术复原 / 工程约束〕为准。 | Where sources conflict, defer to 〔scholarly reconstruction / engineering constraints〕. |
| 先把研究结论写成参数表，后续建模都从它推。 | Write the findings up as a parameter sheet first; derive the build from it. |
| 逐项列出依据：这一处参照了哪份资料。 | Cite the source for each element. |
| 研究真实〔材质 / 光照 / 结构〕在物理上是怎么成立的，再动手。 | Research how the 〔material / light / structure〕 actually works physically before modelling it. |

## D. 负向约束 + 正向替代

负向约束单独出现会让画面变死。必须配一条"痕迹"。

| 中文 | English |
|---|---|
| 场景中不需要出现任何人，但必须保留强烈的生活痕迹与刚刚有人活动过的证据。 | No people on screen — but the place must carry fresh evidence of them. |
| 例如开着的店门、摆好的货物、停靠且轻微晃动的船、被风吹动的旗布、用过的器物、还亮着的灯、烟火的痕迹。 | A door left ajar, goods laid out, a moored boat rocking slightly, cloth lifting in the wind, used vessels, lamps still lit, smoke stains. |
| 没有人，但每一处都像人刚走开。 | Empty, but as if everyone just stepped out. |
| 不要干净的模型感，要有使用过的痕迹。 | Not a clean asset — a used one. |

写例子时带状态词：开着的、摆好的、轻微晃动的、被风吹动的、用过的、还亮着的。名词只是清单，状态才是可执行的指令。

## E. 材质与光学

| 中文 | English |
|---|---|
| 逐项做到：木材的纹理与开裂、石材的苔痕与风化、瓦片的哑光与磕碰、布料的垂坠与透光、水面的涟漪与反射。 | Per-material: grain and checking in timber, moss and weathering on stone, matte glaze and chipped edges on tile, the way cloth hangs and transmits light, ripple and reflection on water. |
| 污渍集中在接缝、阴面、积水处和手会碰到的地方。 | Grime collects at seams, in shade, where water pools, and where hands land. |
| 全程使用空气透视：距离越远，对比度越低、色偏越冷。 | Aerial perspective throughout: contrast falls and colour shifts cool with distance. |
| 反射要有来源，不能是无源的亮。 | Every reflection needs a source; no sourceless highlights. |
| 强逆光下曝光会收缩，高光会溢出。 | Under hard backlight the exposure pulls down and highlights bloom. |
| 镜头有轻微的呼吸感和像差，画面四角比中心软。 | Lens breathing and aberration; corners softer than centre. |

## F. 尺度

| 中文 | English |
|---|---|
| 画面里始终要有已知尺寸的参照物：人、车、窗框、螺栓。 | Keep a known-size reference in frame at all times: a person, a vehicle, a window frame, a bolt. |
| 随距离 / 高度上升，这些参照逐个消失。 | Those references drop out one by one as you climb. |
| 速度用前景物体的掠过频率表达，不要靠镜头晃动。 | Convey speed by how fast foreground passes, not by shaking the camera. |
| 大不等于空：远景要有层次，近景要有细节密度差。 | Big is not empty: depth layers behind, detail density in front. |

## G. 反作弊

| 中文 | English |
|---|---|
| 不要依赖只服务于单一镜头的假透视或二维拼接。 | No camera-specific forced perspective, no 2D comps standing in for set. |
| 整个场景必须建立在真实三维空间之上。 | The set must exist in real 3D. |
| 任何一帧换一个机位都要成立。 | Any frame must survive a camera move. |
| 不要用后期噪点、降饱和、景深虚化掩盖几何与材质问题。 | Don't hide weak geometry and shading behind grain, desaturation or fake DOF. |

## H. 运镜

| 中文 | English |
|---|---|
| 一段 60 秒的 4K 连续镜头，全程不切。 | A 60-second 4K single take, no cuts. |
| 轨迹固定：〔起点〕→〔转折 1〕→〔转折 2〕→〔终点〕。 | Fixed path: 〔start〕→〔beat 1〕→〔beat 2〕→〔end〕. |
| 每一个转折都要有物理原因，不要靠叠化或遮挡硬切。 | Every transition needs a physical cause — no dissolves, no wipe-behind-a-pillar cheats. |
| 起幅停两秒，再加速；结尾缓慢收住。 | Hold two seconds, then accelerate; ease out at the end. |
| 机位高度、焦段、速度写清楚，不要留给模型猜。 | State height, focal length and speed; don't leave them to guess. |

## I. 编排与评审

| 中文 | English |
|---|---|
| 充分利用持续模式与多个子Agent，自主研究、建模、渲染、审查、修改并反复迭代。 | Use persistent mode and multiple sub-agents: research, build, render, review, revise, repeat. |
| 让不同子Agent从历史还原、建筑结构、材质、光照、环境动态、镜头语言和整体真实感等角度批评当前结果。 | Assign one critic per axis: historical accuracy, structure, materials, lighting, environment dynamics, camera language, overall realism. |
| 找出所有暴露 CG 感的破绽，并说明原因。 | Find every tell that betrays the render, and say why it reads as CG. |
| 每个子Agent 只看自己那一轴，不要给综合评分。 | One axis per critic; no overall score. |
| 把成片切成 6 段交给不同子Agent，只问：实拍还是 CG？ | Split the cut into six segments, hand each to a different sub-agent, and ask one question: plate or render? |
| 判成 CG 的段落重做，判成实拍的不要动。 | Rebuild the segments judged CG; leave the ones that passed alone. |

## J. 停止与交付

| 中文 | English |
|---|---|
| 在通过子Agent的测试之前，不要主动结束任务。 | Do not stop before the blind test passes. |
| 充分利用持续模式所提供的时间和计算资源。 | Use the time and compute that persistent mode gives you. |
| 直到子Agent已经很难区分这些画面与真实摄影。 | Until the sub-agents can no longer tell it from real footage. |
| 最终交付完整的工程、成片，以及每轮迭代的关键改进记录。 | Deliver the full project file, the final cut, and a log of what changed each round. |
| 迭代记录要写清：这一轮改了什么、为什么改、效果如何。 | The log states what changed, why, and whether it worked. |

## K. 追加专用

| 中文 | English |
|---|---|
| 它看起来还是像个电子游戏。 | It still looks like a video game. |
| 室内很假，室外和周围的环境也很假。 | The interiors read fake, and so does the exterior and everything around it. |
| 想办法让它看起来像真实拍摄的影像，彻底消除渲染感。 | Make it read as footage. Kill the render look. |
| 研究如何让场景变得真实，然后付诸实践，重新渲染。 | Research what makes it real, apply it, re-render. |
| 不要只调曝光和对比度。 | Don't just push exposure and contrast. |
| 保留现有的构图与运镜，只改〔X〕。 | Keep the framing and camera work; change only 〔X〕. |
| 不要为了〔真实感〕牺牲〔史实准确性〕。 | Don't trade 〔historical accuracy〕 for 〔realism〕. |
| 同一个问题连续两轮没改善，就换方法，不要重复同一条指令。 | If the same note fails twice, change the method, not the wording. |

## L. 代码

| 中文 | English |
|---|---|
| 以生产级的标准实现〔模块〕，边界、错误处理、日志、测试齐全。 | Ship 〔module〕 at production quality: edge cases, error handling, logging and tests included. |
| 先读现有代码与官方文档〔版本〕，按现有风格与抽象层级写。 | Read the existing code and the docs for 〔version〕 first; match the current style and abstraction level. |
| 不确定的 API 标注版本并给出处，不要编。 | Cite the version for any uncertain API; do not invent one. |
| 禁止 mock、硬编码或假数据让流程跑通。 | No mocks, hardcoding or fake data to make the path pass. |
| 禁止改测试让它通过，禁止吞异常。 | Don't edit tests to pass, don't swallow exceptions. |
| 只改〔文件 / 模块〕，其他不动；每步可回退。 | Touch only 〔file / module〕; leave the rest alone; every step revertible. |
| 先写失败用例，再写实现。 | Write the failing test first, then the implementation. |

## M. 研究 / 文档

| 中文 | English |
|---|---|
| 每个数字标明来源、口径与时点。 | Every number carries a source, a definition and a date. |
| 每个判断配一个可执行的动作。 | Every claim ends in an action someone could take. |
| 不确定的地方标注不确定性，不要用漂亮话补位。 | Flag uncertainty; don't paper over it with good prose. |
| 用一个具体场景开篇，不要从宏观趋势起手。 | Open on a concrete scene, not on a macro trend. |
| 删掉所有形容词后仍然成立的句子才算数。 | A sentence counts only if it survives deleting every adjective. |
| 目标读者是〔谁〕，他读完会问的第一个问题是〔什么〕。 | The reader is 〔who〕; the first question they'll ask is 〔what〕. |
