# 一句话想法 → 一条能直接粘走的 prompt

给长时程任务用的 prompt 简报机。你说一句"我想做 XX"，它问你十个带选项的问题，然后吐出一条四百字的 prompt，粘到任何 agent 里就能跑几小时。

适用四类活儿：**3D / 视频**、**代码**、**研究 / 咨询**、**文档 / 写作**。

A prompt brief generator: one idea in, ten multiple-choice questions, one paste-ready prompt out.

[![lint](https://github.com/Scarlett9826/prompt-brief/actions/workflows/lint.yml/badge.svg)](https://github.com/Scarlett9826/prompt-brief/actions/workflows/lint.yml)

> **给模型**：先读 [`SKILL.md`](SKILL.md) 的《使用协议》；需要题库读 [`references/interview-form.md`](references/interview-form.md)，需要分域取词读 [`references/domain-profiles.md`](references/domain-profiles.md)。这三个文件够用，其余按需。

<details>
<summary><b>生成出来长什么样（点开看一条完整的）</b></summary>

```
【角色设定与终极目标】
使用 Blender，以电影实拍级的标准，复原 1930 年代上海外滩的夜景。目标产出 60 秒 4K 连续镜头
（南京路路口走到外滩江边）、完整工程、迭代记录。

【考据与法则约束（防作弊）】
研究老照片、公共租界工部局档案、建筑图纸与同期电影胶片，确定楼体立面、招牌字体、路灯形制
与电车线路。冲突时以照片为准，不确定处标注来源。资产从素材库与程序化生成里取，招牌、车体
这类精细件不要让模型硬做。禁止二维拼接与后期滤镜糊弄，街景必须建立在真实三维空间之上。

【留白与细节聚焦（扬长避短）】
不需要出现人物特写与手部动作，但必须通过雨后的湿路面反光、招牌的褪色与缺字、电车轨道的
高光、墙角的积水与烟头、半开的店门，体现"刚有人走过"。

【工作流与多Agent审查机制】
启动多个独立的子 Agent，按历史还原、材质、光照、镜头语言分工。把成片切成 6 段盲测，
判断是实拍还是 CG，并解释原因。

【反早退与闭环承诺】
在子 Agent 全部判成实拍之前，不要主动结束任务，充分利用持续模式的时间与算力。
受工具限制做不到的部分明说，不要假装完成。交付工程、成片、每轮迭代记录。
```

其余三条（研究、代码、视觉）见 [`examples/sample-outputs.md`](examples/sample-outputs.md)。

</details>

## 它解决什么

大多数 prompt 只在描述画面或功能，不描述验收。所以模型给你一个"看起来还行"的版本就收工了——它没有说谎，是 brief 里本来就没写什么叫做完。

这个项目把 prompt 当成**给剧组下的 brief**：目标、证据、验收、资源、交付，一条不缺。

**第一版就按能直接用的标准来。** 不是先出个 v0 试水——brief 一次写全，成品才值得反复重做。什么时候进第二轮，由你说了算：你说不行，它才走追加流程。

三个判断：

1. **"真"在每个域里是具体的东西。** 视觉是摄影物理成立，代码是能跑能改能测，研究是可复算有出处，文档是具体到能指认。写不出这个"具体"，就只有形容词。
2. **验收必须外置。** 让子 Agent 做二选一——"实拍还是 CG""人写的还是 AI 写的"——比让它打分管用；打分会漂移，二分类不会。
3. **不给它说"做不到"的出路，它会假装做到。** 加雾、贴图、mock 数据、漂亮话——都是"完成"的一种。

## 四个域

| 域 | 真实 = | 典型的假 | 审查轴 |
|---|---|---|---|
| 视觉 / 3D | 摄影物理成立 | 像游戏、像模型 | 历史 / 结构 / 材质 / 光照 / 镜头 |
| 代码 | 能跑、能改、能测 | 看起来对，跑不起来 | 能跑 / 边界 / 可维护 / 安全 |
| 研究 / 咨询 | 可复算、有出处 | 听起来很专业 | 口径 / 论证 / 反方 / 可执行 |
| 文档 / 写作 | 具体到能指认 | 正确的废话 | 具体 / 结构 / 语气 / 可删 |

壳不变，词按域换。混合任务取并集，但审查轴不超过五个。

## 快速开始

1. 把仓库地址丢给模型。
2. 说：`读这个仓库的 SKILL.md，按《使用协议》跟我做。`
3. 给它一句想法，回答十道选择题，拿走那个代码块。

完整的会话形状见 [`examples/transcript.md`](examples/transcript.md)——一句想法、十道题、一个代码块，中间没有客套。

## 怎么用

**方式一：让模型读仓库**（推荐）

把仓库地址丢给模型，说一句：

> 读这个仓库的 SKILL.md，按《使用协议》跟我做。

然后你只说想法，它提问，你选，它出 prompt。

**方式二：装成本地 skill**

```bash
cp -R prompt-brief ~/.agents/skills/
```

也可以从 [Releases](https://github.com/Scarlett9826/prompt-brief/releases) 下载打包好的 `prompt-brief.skill` 直接安装。装好之后，在支持 skill 的客户端里说"帮我写个 XX 的 prompt"，它会自动走问答。

**方式三：自己读**

`SKILL.md` 是写给人看的，也是写给模型看的。两百行，读完你就知道那些条款为什么长这样。

## 一次交互长什么样

```
你：想做一个清明上河图的三维重建。

它：Q1 用什么做？
    A. Blender（推荐）—— 重建与电影级渲染
    B. Unreal —— 实时与交互
    C. 其他，我来说

你：A，走电影实拍那条

它：Q2 对标什么水平？ A. 电影实拍（推荐） B. 纪录片 C. 概念设计
    ...
（十题，三轮）

它：已按 Blender / 电影实拍 / 六段盲测生成，可直接粘贴。
    〔四百字的 prompt，一个代码块，粘走就能跑〕
```

## 仓库地图

| 路径 | 内容 |
|---|---|
| [`SKILL.md`](SKILL.md) | 使用协议、认域、两套骨架、失败模式对照表、自检 |
| [`references/interview-form.md`](references/interview-form.md) | 五段输出壳、16 槽题库、选项→条款翻译表 |
| [`references/domain-profiles.md`](references/domain-profiles.md) | 四个域各自的基准、禁令、短板、盲测句、翻车条款 |
| [`references/one-shot-template.md`](references/one-shot-template.md) | 冷启动十段模板 + 填满的示例 |
| [`references/followup-playbook.md`](references/followup-playbook.md) | 追加 prompt、症状处方、升级阶梯 |
| [`references/vibe-coding-notes.md`](references/vibe-coding-notes.md) | 分诊表、五层流水线、规划型 prompt |
| [`references/phrase-bank.md`](references/phrase-bank.md) | 中英双语句式库（视觉 / 代码 / 研究 / 文档） |
| [`references/case-notes.md`](references/case-notes.md) | 四条真实 prompt 的逐句拆解 |
| [`examples/`](examples/) | 一次完整会话（[transcript](examples/transcript.md)）+ 三条成品（[sample-outputs](examples/sample-outputs.md)） |
| [`docs/methodology.md`](docs/methodology.md) | 十二条技巧：做法、案例、原理 |
| [`scripts/prompt_lint.py`](scripts/prompt_lint.py) | 结构检查，支持 `--domain code` 等 |

## 三条取舍

- **为什么是五段**：少了不成契约，多了人就不填了。五段正好覆盖"要什么、凭什么、怎么躲、谁验收、什么时候停"。
- **为什么按域换词而不是按域换模板**：壳一样的 brief 才能复用；真正变的是"什么叫真"，不是结构。
- **为什么只输出一个代码块**：你要的是能粘走的东西，不是设计说明。解释放在仓库里，不放在结果旁边。

## 十二条技巧

[`docs/methodology.md`](docs/methodology.md)：从"先写验收"到"先分诊"，每条给一句做法、一个真实案例、一句原理。四页纸。

## 不适合什么

单轮问答、小改动、不需要跑几小时的活儿——直接说就行，走这套流程反而慢。

## 许可

MIT。
