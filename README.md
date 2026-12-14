# 一句话想法 → 一条能直接粘走的 prompt

给长时程生成任务用的 prompt 简报机。你说一句"我想做 XX"，它问你十个带选项的问题，然后吐出一条四百字的 prompt，粘到任何 agent 里就能跑几小时。

> **给模型**：先读 [`SKILL.md`](SKILL.md) 的《使用协议》一节；需要题库时读 [`references/interview-form.md`](references/interview-form.md)。这两个文件够用，其余按需。

## 它解决什么

大多数 prompt 只在描述画面，不描述验收。所以模型给你一个"看起来还行"的版本就收工了——它没有说谎，是 brief 里本来就没写什么叫做完。

这个项目把 prompt 当成**给剧组下的 brief**：目标、证据、验收、资源、交付，一条不缺。

**第一版就按能直接用的标准来。** 不是先出个 v0 试水——brief 一次写全，画面才值得反复重渲。什么时候进第二轮，由你说了算：你说不行，它才走追加流程。

三个判断：

1. **真实感来自可检查的条款，不来自形容词。**"照片级"没有信息，"远景色偏变冷、对比度下降"才有。
2. **验收必须外置。**让子 Agent 做"实拍还是 CG"的二选一，比让它打分管用；打分会漂移，二分类不会。
3. **不给它说"做不到"的出路，它会假装做到。**加雾、贴图、把镜头切走——都是"完成"的一种。

## 怎么用

**方式一：让模型读仓库**（推荐）

把仓库地址丢给模型，说一句：

> 读这个仓库的 SKILL.md，按《使用协议》跟我做。

然后你只说想法，它提问，你选，它出 prompt。

**方式二：装成本地 skill**

```bash
cp -R cinematic-3d-prompting ~/.agents/skills/
```

之后在支持 skill 的客户端里直接说"帮我写个 XX 的 prompt"，它会自动走问答。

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
| [`SKILL.md`](SKILL.md) | 使用协议、两条路线、两套骨架、失败模式对照表、自检 |
| [`references/interview-form.md`](references/interview-form.md) | 五段输出壳、16 槽题库、选项→条款翻译表 |
| [`references/one-shot-template.md`](references/one-shot-template.md) | 冷启动十段模板 + 填满的示例 |
| [`references/followup-playbook.md`](references/followup-playbook.md) | 追加 prompt、12 种症状处方、升级阶梯 |
| [`references/case-notes.md`](references/case-notes.md) | 四条真实 prompt 的逐句拆解 |
| [`references/vibe-coding-notes.md`](references/vibe-coding-notes.md) | 分诊表、五层流水线、规划型 prompt |
| [`references/phrase-bank.md`](references/phrase-bank.md) | 中英双语句式库 |
| [`examples/`](examples/) | 生成结果长什么样 |
| [`scripts/prompt_lint.py`](scripts/prompt_lint.py) | 查结构缺项、空话、没填的括号 |

## 三条取舍

- **为什么是五段**：少了不成契约，多了人就不填了。五段正好覆盖"要什么、凭什么、怎么躲、谁验收、什么时候停"。
- **为什么是三问而不是三十问**：一次问超过四个问题，用户就开始敷衍。剩下的槽位给默认值，交付时标出来。
- **为什么只输出一个代码块**：你要的是能粘走的东西，不是设计说明。解释放在仓库里，不放在结果旁边。

## 不适合什么

单轮问答、小改动、不需要跑几小时的活儿——直接说就行，走这套流程反而慢。

## 许可

MIT。
