#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""prompt_lint.py — 检查长时程任务 prompt 的结构完整性。

只查“缺没缺槽位”，不判断好坏。缺关键槽位时退出码为 1。

用法:
    python3 prompt_lint.py draft.md
    python3 prompt_lint.py draft.md --domain code
    cat draft.txt | python3 prompt_lint.py - --domain docs
"""

import argparse
import pathlib
import re
import sys
import unicodedata

# ---------- 域 ----------

DOMAIN_PACKS = {
    "visual": dict(
        name="视觉 / 3D",
        detect=r"(Blender|Unreal|UE ?5|Houdini|C4D|Maya|Octane|Cycles|渲染|建模|材质|镜头|画面|动画)",
        stack=r"(Blender|Unreal|UE ?5|Houdini|Cinema ?4D|C4D|Maya|Octane|Cycles|Substance|USD)",
        spec=r"((\d+\s*(秒|s\b|sec|分钟|min)|1分半|分半).*(4K|8K|2K|1080p|3840|2160|DCI|fps|帧))|((4K|8K|1080p).*(\d+\s*(秒|分钟)))",
        anticheat=r"(假透视|二维|matte|拼接|单镜头|贴图|背景板|billboard|强制透视)",
        quality=r"(空气透视|反射|折射|景深|散射|体积光|色偏|粗糙度|材质)",
        deliverable=r"(工程|\.blend|project).*(视频|成片|render|mp4)|(视频|成片).*(工程|\.blend)",
    ),
    "code": dict(
        name="代码",
        detect=r"(代码|函数|接口|重构|测试|bug|报错|编译|依赖|仓库|迁移|API|SQL|脚本)",
        stack=r"(Python|TypeScript|JavaScript|Java|Kotlin|Swift|Go|Rust|C\+\+|C#|Node|React|Vue|Django|FastAPI|Spring|SQL|Postgres|MySQL|Redis)",
        spec=r"((\d+\s*(个)?(文件|模块|函数|接口|行|处)|测试|覆盖率|迁移|重构|版本|依赖).*)",
        anticheat=r"(mock|硬编码|假数据|改测试|吞异常|happy path|TODO|占位)",
        quality=r"(边界|空值|null|超时|并发|错误处理|日志|异常|幂等|幂等性|回滚|校验)",
        deliverable=r"(代码|patch|diff|\.py|\.ts|\.go|\.rs).*(测试|test|说明)|(测试|test).*(代码|patch|diff)",
    ),
    "research": dict(
        name="研究 / 咨询",
        detect=r"(报告|结论|数据|调研|竞品|尽调|市场|财务|决策|测算|分析)",
        stack=r"(Excel|SQL|Tableau|PowerBI|Notion|公开数据|财报|访谈|数据库)",
        spec=r"(\d+\s*(页|字|p\b|页)|幻灯片|报告|备忘录|测算|一页纸)",
        anticheat=r"(编数据|行业均值|无出处|空话|赋能|抓手|闭环|套模板)",
        quality=r"(口径|时点|出处|来源|复算|反方|一手|可执行)",
        deliverable=r"(报告|备忘录|测算|来源清单|一页纸)",
    ),
    "docs": dict(
        name="文档 / 写作",
        detect=r"(文档|文章|稿子|方案|讲稿|PRD|README|公众号|写作|读者|章节)",
        stack=r"(Notion|Word|markdown|飞书|Google Docs|公众号|讲稿|PPT)",
        spec=r"(\d+\s*(字|页|分钟)|篇幅|章节|讲稿|提纲|一页)",
        anticheat=r"(形容词|排比|空话|套话|总的来说|赋能|升华|三段式)",
        quality=r"(具体|场景|例子|数字|对话|读者|案例)",
        deliverable=r"(成稿|提纲|事实清单|文档|讲稿|PRD)",
    ),
}

MATERIALS = ["木", "石", "瓦", "布", "水", "金属", "钢", "玻璃", "砖", "泥", "纸", "漆", "苔", "锈", "草", "土", "皮"]
SUBAGENT = r"(子\s*[Aa]gent|sub-?agent|多智能体|多个\s*agent)"
JUDGE_TEST = r"(实拍|真实摄影|人写|真人|是真是假|还是\s*(AI|CG|模型|机器)|(人|顾问|工程师|编辑).{0,4}写的还是|判断.{0,10}(真实|渲染|假|CG|AI)|plate or|human or|real or)"
EXPLAIN = r"(解释|说明原因|给出原因|说明理由|依据|reason|explain)"
STOP_UNTIL = r"(直到|until|之前|通过.{0,8}(测试|盲测|检查)|tests? pass)"
STOP_BAN = r"(不要.{0,4}(停止|结束|收工|收尾|停手)|不要停|don't stop|do not stop)"
BUDGET = r"(充分利用|持续模式|算力|compute|as long as it takes|时间和计算资源)"

VAGUE = ["震撼", "极致", "完美", "高级感", "电影感", "大片", "史诗", "惊艳", "绝美", "赋能", "抓手", "闭环"]


def has(t, pat):
    return bool(re.search(pat, t, re.I))


def detect_domain(text):
    best, score = "visual", 0
    for key, pack in DOMAIN_PACKS.items():
        n = len(re.findall(pack["detect"], text, re.I))
        if n > score:
            best, score = key, n
    return best


def rule_negpos(text):
    neg = re.search(r"(不需要出现|不要出现|不能出现|不要有人|没有人|无人物|不含|no people|without (any )?people|nobody)", text, re.I)
    if not neg:
        return "na", "未使用负向约束"
    if re.search(r"(但|而是|必须保留|要留下|痕迹|证据|用过|instead|but the|evidence)", text):
        return "ok", ""
    return "bad", "有“不要 X”，但没有“但要留下 X 的痕迹”"


def build_rules(pack):
    return [
        dict(id="stack", label="工具 / 技术栈", level="should",
             pred=lambda t: has(t, pack["stack"]),
             hint="开头 20 字内写清用什么做，以及关键版本或环境。"),
        dict(id="reference", label="参照出处", level="should",
             pred=lambda t: has(t, r"(仿佛|就像|像是|如同|看起来像|视觉水准|水准|对标|以.{0,8}为准|as if|shot on|looks like|reference)"),
             hint="用一个出处或对标代替一堆属性：实拍参照 / 对标某产品的公开做法 / 以某份文档为准。"),
        dict(id="evidence", label="证据来源", level="should",
             pred=lambda t: has(t, r"(文献|图纸|史料|档案|学术|设定|资料|参考|研究|测绘|文档|官方|访谈|财报|reference|archive|source)"),
             hint="点名来源类型，并指定冲突时以谁为准，要求先交依据清单。"),
        dict(id="spec", label="交付规格", level="must",
             pred=lambda t: has(t, pack["spec"]),
             hint="补：规模与形态（时长+分辨率 / 文件与范围 / 页数与格式 / 字数与载体）。"),
        dict(id="negpos", label="负向约束 + 正向替代", level="must", pred=lambda t: True,
             hint="有“不要 X”，但没有“必须保留 X 的痕迹”。"),
        dict(id="quality", label="质量轴", level="should",
             pred=lambda t: has(t, pack["quality"]),
             hint="按域点名质量轴：视觉看材质与光学；代码看边界与错误处理；研究看口径与出处；文档看具体与可删。"),
        dict(id="anticheat", label="反作弊条款", level="must",
             pred=lambda t: has(t, pack["anticheat"]),
             hint="补：明确禁止最省力的那条捷径（假透视 / mock 冒充 / 编数据 / 空话套话），并要求建立在真实之上。"),
        dict(id="orchestration", label="多子Agent 编排", level="should",
             pred=lambda t: has(t, SUBAGENT),
             hint="补：启动多个子Agent，按轴分工。"),
        dict(id="judge", label="判别式验收", level="must",
             pred=lambda t: (has(t, SUBAGENT) and has(t, JUDGE_TEST) and has(t, EXPLAIN)),
             hint="补：切成 N 段交给不同子Agent，只问“人做的还是 AI 做的 / 实拍还是 CG”，并要求说明原因。"),
        dict(id="stop", label="停止条件", level="must",
             pred=lambda t: (has(t, STOP_UNTIL) and has(t, STOP_BAN)),
             hint="补：直到〔测试〕通过；在通过之前不要主动结束任务。"),
        dict(id="budget", label="资源授权", level="should", domains=("visual", "code", "research"),
             pred=lambda t: has(t, BUDGET),
             hint="补：充分利用持续模式所提供的时间和计算资源。"),
        dict(id="asset", label="依赖来源", level="should", domains=("visual", "code"),
             pred=lambda t: has(t, r"(素材库|素材市场|Quixel|Megascans|Sketchfab|Mixamo|下载|外部资产|现有代码|现有模块|一手数据|程序化|手做|asset library)"),
             hint="补：依赖从哪来（素材库 / 生成 / 现有代码 / 一手数据 / 手做）。精细活儿不该让模型硬做。"),
        dict(id="honesty", label="允许失败", level="should",
             pred=lambda t: has(t, r"(允许失败|做不到|能力边界|不要假装|承认.{0,4}边界|cannot achieve|if you can)"),
             hint="补：受工具或算力限制做不到的部分，明确说出来并给替代方案，不要用廉价手段假装完成。"),
        dict(id="deliverable", label="交付物", level="must",
             pred=lambda t: has(t, pack["deliverable"]),
             hint="补：最终交付什么，三件套（源文件 + 成品 + 迭代记录）。"),
        dict(id="log", label="迭代记录", level="should",
             pred=lambda t: has(t, r"(迭代记录|改进记录|变更记录|修改记录|iteration log|change ?log)"),
             hint="补：每轮迭代的关键改进记录（改了什么、为什么改、效果如何）。"),
    ]


def build_rules_followup(pack):
    return [
        dict(id="locator", label="缺陷定位", level="must",
             pred=lambda t: has(t, r"(室内|室外|周边|整体|远景|近景|前景|材质|光照|水面|天空|墙面|地面|边缘|阴影|云|植被|建筑|道具|镜头|色彩|函数|模块|接口|测试|报告|段落|结构|数据)"),
             hint="补：错在哪个区域 / 哪个环节。只说“整体不行”没法改。"),
        dict(id="detail", label="缺陷证据", level="should",
             pred=lambda t: has(t, r"(均匀|没方向|无方向|投影|粗糙|磨损|积尘|发灰|过锐|过硬|过平|饱和|重复|太亮|太暗|缺失|空白|空荡|呆板|塑料|死黑|过曝|噪点|闪烁|happy path|没有分支|无出处|无口径|空话)"),
             hint="补：给 2–3 个可指认的证据（部位 + 现象）。"),
        dict(id="method", label="方法三段式", level="must",
             pred=lambda t: (has(t, r"(研究|搞清|查清|搞明白|查文档)") and has(t, r"(实践|落地|落实到|应用|重新渲染|重渲|重做|重写|re-?render)")),
             hint="补：研究 → 实践 → 重做；并明确“不要只调参数”。"),
        dict(id="judge", label="判别式验收", level="must",
             pred=lambda t: (has(t, SUBAGENT) and has(t, JUDGE_TEST) and has(t, EXPLAIN)),
             hint="补：分段盲测，判“人做的还是 AI 做的”，并说明原因。"),
        dict(id="stop", label="停止条件", level="must",
             pred=lambda t: (has(t, STOP_UNTIL) and has(t, STOP_BAN)),
             hint="补：直到测试通过；在通过之前不要停止。"),
        dict(id="protect", label="保护清单", level="should",
             pred=lambda t: has(t, r"(保留|不要动|保持|别动|keep|leave .* alone)"),
             hint="补：保留现有的构图 / 已通过的测试 / 已达标的部分，只改〔X〕。"),
    ]


def dwidth(s):
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)


def pad(s, w):
    return s + " " * max(0, w - dwidth(s))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--mode", choices=["oneshot", "followup", "auto"], default="auto")
    ap.add_argument("--domain", choices=list(DOMAIN_PACKS) + ["auto"], default="auto")
    args = ap.parse_args()

    if args.path == "-":
        text, name = sys.stdin.read(), "<stdin>"
    else:
        p = pathlib.Path(args.path)
        if not p.exists():
            print(f"找不到文件：{p}", file=sys.stderr)
            return 2
        text, name = p.read_text(encoding="utf-8"), str(p)

    mode = ("followup" if len(text) < 320 and re.search(r"(还是|继续|这一版|上一轮|看起来|假|像游戏|像 CG|不敢合)", text)
            else "oneshot") if args.mode == "auto" else args.mode
    domain = detect_domain(text) if args.domain == "auto" else args.domain
    pack = DOMAIN_PACKS[domain]
    rules = build_rules(pack) if mode == "oneshot" else build_rules_followup(pack)

    rows, failures = [], []
    body = re.sub(r"【[^】]*(目标|约束|聚焦|机制|承诺|审查|考据|留白)[^】]*】", "", text)
    unfilled = re.findall(r"【[^】\n]{1,30}】", body)
    if unfilled:
        uniq = list(dict.fromkeys(unfilled))
        detail = f"还有 {len(unfilled)} 处未填：" + "、".join(uniq[:5])
        rows.append(("bad", "未填括号", detail, "must"))
        failures.append(("未填括号", detail, "must"))

    for r in rules:
        if domain not in r.get("domains", DOMAIN_PACKS):
            continue
        if r["id"] == "negpos":
            status, detail = rule_negpos(text)
        else:
            ok = r["pred"](text)
            status, detail = ("ok" if ok else "bad"), ("" if ok else r["hint"])
        if status == "bad":
            failures.append((r["label"], detail, r["level"]))
        rows.append((status, r["label"], detail, r["level"]))

    vague_hits = [w for w in VAGUE if w in body]
    n_chars = len(re.sub(r"\s", "", text))

    print(f"文件：{name}")
    print(f"模式：{'追加 follow-up' if mode == 'followup' else '一次性 one-shot'}    "
          f"域：{pack['name']}    字数：{n_chars}")
    print("─" * 52)
    w = max(dwidth(r[1]) for r in rows) + 2
    for status, label, detail, level in rows:
        mark = {"ok": "✓", "bad": ("✗" if level == "must" else "!"), "na": "·"}[status]
        print(f" {mark} {pad(label, w)}{detail if status != 'ok' else ''}")
    print("─" * 52)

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
