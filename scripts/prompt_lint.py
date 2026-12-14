#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""prompt_lint.py — 检查长时程视觉生成 prompt 的结构完整性。

只查"缺没缺槽位"，不判断好坏。缺关键槽位时退出码为 1。

用法:
    python3 prompt_lint.py draft.md
    python3 prompt_lint.py draft.md --mode followup
    cat draft.txt | python3 prompt_lint.py -
"""

import argparse
import re
import sys
import pathlib
import unicodedata

# ---------- 词表 ----------

MATERIALS = ["木", "石", "瓦", "布", "水", "金属", "钢", "玻璃", "砖", "泥", "纸", "漆", "苔", "锈", "草", "土", "皮"]
OPTICAL = r"(空气透视|反射|折射|景深|散射|体积光|色偏|aerial perspective|refraction|reflection|scatter|depth of field)"
SUBAGENT = r"(子\s*[Aa]gent|sub-?agent|多智能体|多个\s*agent)"
JUDGE_TEST = r"(实拍|真实摄影|是真是假|判断.{0,6}(真实|渲染|假|CG)|plate or|real or|real footage|render or)"
EXPLAIN = r"(解释|说明原因|给出原因|说明理由|依据|reason|explain)"
STOP_UNTIL = r"(直到|until)"
STOP_BAN = r"(不要.{0,4}(停止|结束|收工)|不要停|don't stop|do not stop)"
BUDGET = r"(充分利用|持续模式|算力|compute|as long as it takes|时间和计算资源)"

VAGUE = ["震撼", "极致", "完美", "高级感", "电影感", "大片", "史诗", "惊艳", "绝美"]

# ---------- 规则 ----------

# level: must = 缺了算失败；should = 强烈建议；may = 有则加分
RULES = [
    dict(id="tool", label="工具与质量基准", modes=("oneshot",), level="should",
         pred=lambda t: (bool(re.search(r"(Blender|C4D|Cinema ?4D|Maya|Unreal|UE ?5|Houdini|USD|Octane|Cycles)", t, re.I))
                         and bool(re.search(r"(照片级|写实|photoreal|真实)", t, re.I))),
         hint="开头 20 字内写清工具 + 质量基准：使用 Blender，以照片级真实的质量……"),
    dict(id="reference", label="参照出处", modes=("oneshot",), level="should",
         pred=lambda t: bool(re.search(r"(仿佛|就像|像是|如同|看起来像|视觉水准|水准|as if|shot on|film quality|looks like (real )?footage|plate)", t, re.I)),
         hint="用一个出处代替一堆属性：仿佛有人带着现代电影摄影机穿越回……拍下这段影像。"),
    dict(id="evidence", label="研究 / 证据来源", modes=("oneshot",), level="should",
         pred=lambda t: bool(re.search(r"(文献|图纸|史料|档案|学术|设定|资料|参考|研究|测绘|reference|archive|source)", t)),
         hint="点名资料类型（文献/图纸/地图/绘画/学术复原），并指定冲突时以谁为准。"),
    dict(id="spec", label="交付规格", modes=("oneshot",), level="must",
         pred=lambda t: (bool(re.search(r"(\d+\s*(秒|s\b|sec|分钟|min)|1分半|分半)", t, re.I))
                         and bool(re.search(r"(4K|8K|2K|1080p|3840|2160|杜比|DCI)", t, re.I))),
         hint="补：时长 + 分辨率（+ 帧率 + 镜头形态：连续 / 漫游 / 定场）。"),
    dict(id="negpos", label="负向约束 + 正向替代", modes=("oneshot", "followup"), level="must",
         pred=lambda t: True,  # 由 custom_negpos 处理
         hint="有“不要 X”，但没有“必须保留 X 的痕迹”。"),
    dict(id="quality", label="材质与光学轴", modes=("oneshot",), level="should",
         pred=lambda t: (len({m for m in MATERIALS if m in t}) >= 3 and bool(re.search(OPTICAL, t, re.I))),
         hint="逐材质点名（木/石/瓦/布/水…，至少 3 类）+ 至少一个光学项（空气透视/反射/折射）。"),
    dict(id="anticheat", label="反作弊条款", modes=("oneshot",), level="must",
         pred=lambda t: bool(re.search(r"(假透视|二维|2D|matte|拼接|单镜头|贴图|背景板|billboard|强制透视|forced perspective)", t, re.I)),
         hint="补：不要依赖只服务于单一机位的假透视或二维拼接；场景必须建立在真实三维空间之上。"),
    dict(id="orchestration", label="多子Agent 编排", modes=("oneshot", "followup"), level="should",
         pred=lambda t: bool(re.search(SUBAGENT, t, re.I)),
         hint="补：启动多个子Agent，按轴分工（结构/材质/光照/环境动态/镜头语言/整体真实感）。"),
    dict(id="judge", label="判别式验收", modes=("oneshot", "followup"), level="must",
         pred=lambda t: (bool(re.search(SUBAGENT, t, re.I))
                         and bool(re.search(JUDGE_TEST, t, re.I))
                         and bool(re.search(EXPLAIN, t, re.I))),
         hint="补：切成 N 段交给不同子Agent，只问“实拍还是 CG”，并要求说明原因。"),
    dict(id="stop", label="停止条件", modes=("oneshot", "followup"), level="must",
         pred=lambda t: (bool(re.search(r"(直到|until|之前|通过.{0,8}(测试|盲测|检查)|tests? pass)", t, re.I))
                         and bool(re.search(STOP_BAN, t, re.I))),
         hint="补：直到〔测试〕通过；在通过之前不要主动结束任务。"),
    dict(id="budget", label="资源授权", modes=("oneshot",), level="should",
         pred=lambda t: bool(re.search(BUDGET, t, re.I)),
         hint="补：充分利用持续模式所提供的时间和计算资源。"),
    dict(id="asset", label="资产来源", modes=("oneshot",), level="should",
         pred=lambda t: bool(re.search(r"(素材库|素材市场|Quixel|Megascans|Sketchfab|Mixamo|Poly ?Haven|下载|外部资产|程序化|手做|asset library)", t, re.I)),
         hint="补：资产从哪来（下载 / 生成 / 程序化 / 手做）。精细资产不该让模型硬做。"),
    dict(id="honesty", label="允许失败", modes=("oneshot",), level="should",
         pred=lambda t: bool(re.search(r"(允许失败|做不到|能力边界|不要假装|承认.{0,4}边界|cannot achieve|if you can)", t, re.I)),
         hint="补：受工具或算力限制做不到的部分，明确说出来并给替代方案，不要用廉价手段假装完成。"),
    dict(id="deliverable", label="交付物", modes=("oneshot",), level="must",
         pred=lambda t: (bool(re.search(r"(工程|\.blend|project file|工程文件)", t, re.I))
                         and bool(re.search(r"(视频|成片|render|mp4|视频文件|cut)", t, re.I))),
         hint="补：最终交付完整的工程、成片，以及每轮迭代的关键改进记录。"),
    dict(id="log", label="迭代记录", modes=("oneshot",), level="should",
         pred=lambda t: bool(re.search(r"(迭代记录|改进记录|变更记录|iteration log|change ?log)", t, re.I)),
         hint="补：每轮迭代的关键改进记录（改了什么、为什么改、效果如何）。"),
    dict(id="locator", label="缺陷定位", modes=("followup",), level="must",
         pred=lambda t: bool(re.search(r"(室内|室外|周边|整体|远景|近景|前景|材质|光照|水面|天空|墙面|地面|边缘|阴影|云|植被|建筑|道具|镜头|色彩)", t)),
         hint="补：假在哪个区域 / 哪个环节。只说“整体假”没法改。"),
    dict(id="detail", label="缺陷证据", modes=("followup",), level="should",
         pred=lambda t: bool(re.search(r"(均匀|没方向|无方向|投影|粗糙|磨损|积尘|发灰|过锐|过硬|过平|饱和|重复|太亮|太暗|缺失|空白|空荡|呆板|塑料|死黑|过曝|噪点|闪烁)", t)),
         hint="补：给 2–3 个可指认的证据（表面 + 现象）：墙面高光整片均匀、窗光没有方向、地面没有磨损。"),
    dict(id="method", label="方法三段式", modes=("followup",), level="must",
         pred=lambda t: (bool(re.search(r"(研究|搞清|查清|搞明白)", t))
                         and bool(re.search(r"(实践|落地|落实到|应用|重新渲染|重渲|re-?render)", t))),
         hint="补：研究 → 实践 → 重渲染；并明确“不要只调曝光和对比度”。"),
    dict(id="protect", label="保护清单", modes=("followup",), level="should",
         pred=lambda t: bool(re.search(r"(保留|不要动|保持|别动|keep|leave .* alone)", t, re.I)),
         hint="补：保留现有的构图、镜头运动与已达标的部分，只改〔X〕。"),
]


def custom_negpos(text):
    neg = re.search(r"(不需要出现|不要出现|不能出现|不要有人|没有人|无人物|不含|no people|without (any )?people|nobody)", text, re.I)
    if not neg:
        return "na", "未使用负向约束"
    sub = re.search(r"(但|而是|必须保留|要留下|痕迹|证据|用过|instead|but the|evidence)", text)
    if sub:
        return "ok", ""
    return "bad", "有“不要 X”，但没有“但要留下 X 的痕迹”"


def dwidth(s):
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)


def pad(s, w):
    return s + " " * max(0, w - dwidth(s))


def detect_mode(text):
    if len(text) < 320 and re.search(r"(还是|继续|这一版|上一轮|看起来|假|像游戏|像 CG)", text):
        return "followup"
    return "oneshot"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--mode", choices=["oneshot", "followup", "auto"], default="auto")
    args = ap.parse_args()

    if args.path == "-":
        text = sys.stdin.read()
        name = "<stdin>"
    else:
        p = pathlib.Path(args.path)
        if not p.exists():
            print(f"找不到文件：{p}", file=sys.stderr)
            return 2
        text = p.read_text(encoding="utf-8")
        name = str(p)

    mode = detect_mode(text) if args.mode == "auto" else args.mode
    n_chars = len(re.sub(r"\s", "", text))

    rows, failures = [], []
    body = re.sub(r"【[^】]*(目标|约束|聚焦|机制|承诺|考据|留白|审查)[^】]*】", "", text)
    unfilled = re.findall(r"【[^】\n]{1,30}】", body)
    if unfilled:
        uniq = list(dict.fromkeys(unfilled))
        detail = f"还有 {len(unfilled)} 处未填：" + "、".join(uniq[:5])
        rows.append(("bad", "未填括号", detail, "must"))
        failures.append(("未填括号", detail, "must"))

    for r in RULES:
        if mode not in r["modes"]:
            continue
        if r["id"] == "negpos":
            status, detail = custom_negpos(text)
        else:
            ok = r["pred"](text)
            status, detail = ("ok" if ok else "bad"), ("" if ok else r["hint"])
        if status == "bad":
            failures.append((r["label"], detail, r["level"]))
        rows.append((status, r["label"], detail, r["level"]))

    vague_hits = [w for w in VAGUE if w in text]

    print(f"文件：{name}")
    print(f"模式：{'冷启动 one-shot' if mode == 'oneshot' else '追加 follow-up'}    字数：{n_chars}")
    print("─" * 46)
    w = max(dwidth(r[1]) for r in rows) + 2
    for status, label, detail, level in rows:
        mark = {"ok": "✓", "bad": ("✗" if level == "must" else "!"), "na": "·"}[status]
        print(f" {mark} {pad(label, w)}{detail if status != 'ok' else ''}")
    print("─" * 46)

    if vague_hits:
        print(f"空话：{'、'.join(vague_hits)} —— 确认它们后面是否跟了可检查的标准。")

    must = [f for f in failures if f[2] == "must"]
    if must:
        print(f"\n关键缺项 {len(must)} 条：")
        for label, detail, _ in must:
            print(f"  - {label}：{detail}")
        return 1

    if failures:
        print(f"\n建议补 {len(failures)} 条（不阻断）：")
        for label, detail, _ in failures:
            print(f"  - {label}：{detail}")
    else:
        print("\n结构完整。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
