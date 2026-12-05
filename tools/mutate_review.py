#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Review harness: mutation table for the capability Loops.

「测试全过」不算 review。每一条 mutation 把某个构件改回**旧样子／错样子**，
重跑 `moon test`，判据必须变红。跑得通的表才有意义，跑不完的表是陷阱。

每条 mutation 是**精确字符串替换**且必须恰好命中一次（命中 0 次或多次即报
ANCHOR-ERROR，不动手）。原文件字节先入内存，`finally` 里逐字节写回，事后
校验 sha256 与开跑前一致——改源码的脚本必须自己证明自己没留下痕迹。

用法：
    python tools/mutate_review.py            # 全部 Loop
    python tools/mutate_review.py loop3      # 只跑某一组
"""

import hashlib
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "tools", "mutation_review_log.md")

# Loop 1：触发粒度。同归组合上 `step` 曾经直接报出迁移表里第一条，等于替环境
# 说了一句它没说过的话；`Same` 与 `step_by_trigger` 是为此而加。
LOOP1 = [
    (
        "A1 step 在同归组合上点名第一条（旧行为）",
        "src/loop.mbt",
        "  if cands.length() > 1 {\n"
        "    // 同归：多条不同的触发句归到同一个目标。报出其中一条就是编造——`Block`\n"
        "    // 存在的全部意义是不许编造下一步，同一条纪律不许编造上一步的触发。\n"
        "    let named : Array[Trigger] = []\n"
        "    for entry in cands {\n"
        "      named.push(entry.0)\n"
        "    }\n"
        "    return Same(slot, named, first.1)\n"
        "  }\n",
        "  if cands.length() > 1 {\n"
        "    if first.1 == state {\n"
        "      return Held(first.0, state)\n"
        "    } else {\n"
        "      return Moved(first.0, first.1)\n"
        "    }\n"
        "  }\n",
    ),
    (
        "A2 Same 不给落点（回执不再推进行程）",
        "src/loop.mbt",
        "    Same(_, _, to) => Some(to)",
        "    Same(_, _, _) => None",
    ),
    (
        "A3 有歧义时替表挑一条（不猜→猜）",
        "src/loop.mbt",
        "  if hits.length() > 1 {\n"
        "    return Block(\n"
        "      \"「\\{trigger.label()}」从「\\{state.designation()}」出发有多条出边——表有歧义，不猜\",\n"
        "    )\n  }\n",
        "  if hits.length() > 1 {\n    return Moved(trigger, hits[0])\n  }\n",
    ),
    (
        "A4 去重检查恒真（表有歧义也不报）",
        "src/loop.mbt",
        "    if dup {\n      return false\n    }",
        "    if dup {\n      ()\n    }",
    ),
    (
        "A5 same_target_pairs 把未定也算成同归",
        "src/loop.mbt",
        "      if targets.length() == 1 {",
        "      if targets.length() >= 1 {",
    ),
]

# Loop 2：group/society 的执行契约。「纯新增」曾让 `Open` 不可达，判据没有牙齿。
LOOP2 = [
    (
        "B1 group::step 去掉并列分支（一句触发两个去处被抹平）",
        "group/loop.mbt",
        "  if to.length() > 1 {\n    return Open(trigger, to)\n  }\n",
        "",
    ),
    (
        "B2 group::step 给缺口编造一条出边",
        "group/loop.mbt",
        "  if to.length() == 0 {\n"
        "    return Block(\n"
        "      \"「\\{state.designation()}」处没有「\\{trigger.label()}」的边\",\n"
        "    )\n  }\n",
        "  if to.length() == 0 {\n    return Moved(trigger, initial())\n  }\n",
    ),
    (
        "B3 group::open_pairs 返回空（那句数据问题被藏起来）",
        "group/loop.mbt",
        "      if to.length() > 1 {\n        out.push((s, k, to))\n      }",
        "      if to.length() > 99 {\n        out.push((s, k, to))\n      }",
    ),
    (
        # 打在**纯函数**上，不是包一层取料的那层。真表上 `no_dead_end` 恒为
        # true，所以只把 `no_dead_end()` 改成恒真，真表照样通过——牙齿在
        # `no_dead_end_of` 上，测试用造出来的「有位置没出边」驱动它。
        "B4 group::no_dead_end_of 恒真（不封闭的检查不再跑）",
        "group/loop.mbt",
        "for s in states {\n    if !froms.contains(s) {",
        "if true {\n    return true\n  }\n  for s in states {\n    if !froms.contains(s) {",
    ),
    (
        "B5 society::one_edge_each 去掉去重（触发粒度的确定性不再被锁）",
        "society/loop.mbt",
        "    if dup {\n      return false\n    }\n    seen.push(p)",
        "    if dup {\n      ()\n    }\n    seen.push(p)",
    ),
    (
        "B6 society::no_dead_end_of 恒真（不封闭的检查不再跑）",
        "society/loop.mbt",
        "for s in states {\n    if !froms.contains(s) {",
        "if true {\n    return true\n  }\n  for s in states {\n    if !froms.contains(s) {",
    ),
]

# P 组：空判据普查。
#
# B4 那次抓到的是一个**形状**而不是一条变异：零参数的性质谓词在真表上恒为
# true，它那条 `return false` 臂不可达，而唯一的判据是 `assert_true(那个调用)`
# ——于是把函数改成恒真，一条测试都不会红。修好 B4/B5/B6 之后我按这个形状把
# 全仓的谓词扫了一遍，又查出六处同形的空判据（详见 P1~P6 的注释）。这六条的
# 锚点一律打在**有牙齿的那一层**（纯函数），不打只包一层取料的外壳。
PROPS = [
    (
        "P1 src::exitable 恒真（缺口那侧不再被认出来）",
        "src/loop.mbt",
        "pub fn exitable(state : SubjectState, slot : Slot) -> Bool {\n  let mut found = false",
        "pub fn exitable(state : SubjectState, slot : Slot) -> Bool {\n  if true {\n    return true\n  }\n  let mut found = false",
    ),
    (
        "P2 src::every_phase_has_non_act_of 恒真",
        "src/loop.mbt",
        "  for p in phases {\n    if !covered.contains(p) {",
        "  if true {\n    return true\n  }\n  for p in phases {\n    if !covered.contains(p) {",
    ),
    (
        "P3 src::any_returns_to 恒真（非空性不再被检查）",
        "src/buchi.mbt",
        "  for u in reachable {\n    if back.contains(u) {",
        "  if true {\n    return true\n  }\n  for u in reachable {\n    if back.contains(u) {",
    ),
    (
        "P4 src::all_covered 恒真（活性潜势不再被检查）",
        "src/buchi.mbt",
        "  for s in states {\n    if !covered.contains(s) {",
        "  if true {\n    return true\n  }\n  for s in states {\n    if !covered.contains(s) {",
    ),
    (
        # 这条与别处不同：委托之后**恒真反而是等价的**（表本来就确定），恒真变异
        # 会存活。所以打**反相**：答案必须真来自那次检查，不能是写死的。
        "P5 src::is_deterministic 反相（答案不是来自那次检查）",
        "src/paths.mbt",
        "pub fn is_deterministic() -> Bool {\n  one_edge_per_trigger()",
        "pub fn is_deterministic() -> Bool {\n  !one_edge_per_trigger()",
    ),
    (
        "P6 society::no_final_closure_of 恒真（两条 false 臂都不再跑）",
        "society/state.mbt",
        "  if terminal.length() > 0 {\r\n    return false\r\n  }",
        "  if true {\r\n    return true\r\n  }\r\n  if terminal.length() > 0 {\r\n    return false\r\n  }",
    ),
    (
        "P7 group::resolve_open 两种偏向取同一条（能耗原则不成立）",
        "group/loop.mbt",
        "      let to = match lean {\n        Supra => cands[0]\n        Inter => cands[cands.length() - 1]\n      }",
        "      let to = cands[0]\n      match lean {\n        Supra => ()\n        Inter => ()\n      }",
    ),
    (
        "P8 evolution::group_lean_of 偏向反相（双诚之比读反了）",
        "evolution/cycle.mbt",
        "  if toward_other > toward_self {\n    @g.Inter",
        "  if toward_self >= toward_other {\n    @g.Inter",
    ),
    (
        "P9 震荡边只剩单向（共语上不再冒出有效性主张）",
        "group/machine.mbt",
        "    { from: CommonTongue, trigger: RaiseClaims, to: Discourse, },\r\n    { from: Discourse, trigger: SharedMedium, to: CommonTongue, },\r\n",
        "",
    ),
    (
        "P10 震荡边接反（超体与间体倒置）",
        "group/machine.mbt",
        "    { from: CommonTongue, trigger: RaiseClaims, to: Discourse, },\r\n    { from: Discourse, trigger: SharedMedium, to: CommonTongue, },",
        "    { from: CommonTongue, trigger: SharedMedium, to: Discourse, },\r\n    { from: Discourse, trigger: RaiseClaims, to: CommonTongue, },",
    ),
    (
        "P11 社会两相震荡只剩单向（超体上不再冒出有效性主张）",
        "society/state.mbt",
        "    { from: Suprasubjective, trigger: RaiseClaims, to: Intersubjective, },\r\n    { from: Intersubjective, trigger: SpeakLanguage, to: Suprasubjective, },\r\n",
        "",
    ),
    (
        "P12 社会两相震荡边接反（超体与间体倒置）",
        "society/state.mbt",
        "    { from: Suprasubjective, trigger: RaiseClaims, to: Intersubjective, },\r\n    { from: Intersubjective, trigger: SpeakLanguage, to: Suprasubjective, },",
        "    { from: Suprasubjective, trigger: SpeakLanguage, to: Intersubjective, },\r\n    { from: Intersubjective, trigger: RaiseClaims, to: Suprasubjective, },",
    ),
    (
        "P13 society::ambiguous 恒假（并列永远看不见）",
        "society/loop.mbt",
        "pub fn ambiguous(tos : Array[State]) -> Bool {\n  tos.length() > 1\n}",
        "pub fn ambiguous(tos : Array[State]) -> Bool {\n  tos.length() == 99\n}",
    ),
    # **不入表的一条**，记在这里免得下一个人重新发现：
    # 「`one_edge_per_trigger` 改成恒真」是个**等价变异**——本表真表上它本来就恒真，
    # 包装层恒真给出同一个答案。它分不出「检查在跑」与「检查恒真」，而逻辑本身
    # 已被 B5（`one_edge_each` 的造重复对判据）覆盖。同 `src::is_deterministic`
    # 那条 P5：不靠给包装层加变异来制造「抓到了」的假象。
]

LOOP3 = [
    (
        "M1 缺口被编造出一条边",
        "src/loop.mbt",
        "    Block(_) => ()\n  }\n  out\n}",
        "    Block(_) => out.push(Moved(TakeStand, at))\n  }\n  out\n}",
    ),
    (
        "M2 同归只点名第一条",
        "src/loop.mbt",
        "    Same(_, named, to) =>\n"
        "      for tr in named {\n"
        "        out.push(resolved(tr, to, at))\n"
        "      }\n",
        "    Same(_, _, to) => out.push(resolved(TakeStand, to, at))\n",
    ),
    (
        "M3 同归被当成未定展开",
        "src/loop.mbt",
        "  let slot = slots[i]\n  let out = step(at, slot)\n  match out {\n",
        "  let slot = slots[i]\n"
        "  let raw = step(at, slot)\n"
        "  let out = match raw {\n"
        "    Same(_, named, to) => {\n"
        "      let cands : Array[(Trigger, SubjectState)] = []\n"
        "      for tr in named {\n"
        "        cands.push((tr, to))\n"
        "      }\n"
        "      Open(cands)\n"
        "    }\n"
        "    other => other\n"
        "  }\n"
        "  match out {\n",
    ),
    (
        "M4 缺口处终止分支",
        "src/loop.mbt",
        "        None => at\n      }\n"
        "      expand_from(origin, next, advanced, slots, i + 1, budget)\n",
        "        None => return ([{ start: origin, steps: advanced, }], false)\n      }\n"
        "      expand_from(origin, next, advanced, slots, i + 1, budget)\n",
    ),
    (
        "M5 after_open 起点步数偏一",
        "src/loop.mbt",
        "      dist[c.1.designation()] = 1\n",
        "      dist[c.1.designation()] = 2\n",
    ),
    (
        "M6 after_open 去掉深度闸",
        "src/loop.mbt",
        "    if d >= depth {\n      continue\n    }",
        "    if d >= depth && depth < 0 {\n      continue\n    }",
    ),
    (
        "M7 push_step 共用同一份行程（别名）",
        "src/loop.mbt",
        "  let out : Array[(Slot, Outcome)] = []\n"
        "  for entry in steps {\n"
        "    out.push(entry)\n"
        "  }\n"
        "  out.push((slot, outcome))\n  out\n}",
        "  steps.push((slot, outcome))\n  steps\n}",
    ),
    (
        "M8 撞界不报",
        "src/loop.mbt",
        "  { leaves, truncated, }\n}",
        "  { leaves, truncated: false, }\n}",
    ),
    (
        "M9 open_points 把同归也算成未定点",
        "src/loop.mbt",
        "        Open(cands) => out.push((s, k, cands.length()))\n        _ => ()\n",
        "        Open(cands) => out.push((s, k, cands.length()))\n"
        "        Same(_, named, _) => out.push((s, k, named.length()))\n"
        "        _ => ()\n",
    ),
]

# Loop 4 审的是「规格漂移会不会被抓到」：每条把 spec_json 弄成有损／错值，
# 往返判据必须变红。
#
# 纪律：变异必须**编译得过**。编译期就被拒的替换不是 review——它证明的是
# 语法错，不是判据有牙齿。首版四条用 `arr[..n]` 切片，全部死在编译期，
# 已改为计数器 + continue 的等价写法。
LOOP4 = [
    (
        "S1 状态少导出一个",
        "src/spec.mbt",
        "  for s in all_states() {\n    st_lines.push(",
        "  let mut st_n = 0\n"
        "  for s in all_states() {\n"
        "    st_n += 1\n"
        "    if st_n > 33 {\n"
        "      continue\n"
        "    }\n"
        "    st_lines.push(",
    ),
    (
        "S2 迁移少导出一条",
        "src/spec.mbt",
        "  for t in transitions() {\n    tr_lines.push(",
        "  let mut tr_n = 0\n"
        "  for t in transitions() {\n"
        "    tr_n += 1\n"
        "    if tr_n > 52 {\n"
        "      continue\n"
        "    }\n"
        "    tr_lines.push(",
    ),
    (
        "S3 迁移的 from 写成 to",
        "src/spec.mbt",
        '      "    {\\"from\\": \\"\\{t.from.designation()}\\", \\"event\\": \\"\\{t.trigger.label()}\\", \\"target\\": \\"\\{t.to.designation()}\\", \\"slot\\": \\"\\{t.trigger.slot().designation()}\\"}",',
        '      "    {\\"from\\": \\"\\{t.to.designation()}\\", \\"event\\": \\"\\{t.trigger.label()}\\", \\"target\\": \\"\\{t.to.designation()}\\", \\"slot\\": \\"\\{t.trigger.slot().designation()}\\"}",',
    ),
    (
        "S4 原文名写成定名",
        "src/spec.mbt",
        '      "    {\\"id\\": \\"\\{s.designation()}\\", \\"original\\": \\"\\{s.label()}\\", \\"phase\\": \\"\\{s.phase().designation()}\\"}",',
        '      "    {\\"id\\": \\"\\{s.designation()}\\", \\"original\\": \\"\\{s.designation()}\\", \\"phase\\": \\"\\{s.phase().designation()}\\"}",',
    ),
    (
        "S5 阶段成员漏一个",
        "src/spec.mbt",
        "    for s in all_states() {\n      if s.phase() == p {",
        "    let mut mb_n = 0\n"
        "    for s in all_states() {\n"
        "      mb_n += 1\n"
        "      if mb_n > 10 {\n"
        "        continue\n"
        "      }\n"
        "      if s.phase() == p {",
    ),
    (
        "S6 槽少导出一个",
        "src/spec.mbt",
        "  for k in all_slots() {\n    sl.push(",
        "  let mut sl_n = 0\n"
        "  for k in all_slots() {\n"
        "    sl_n += 1\n"
        "    if sl_n > 7 {\n"
        "      continue\n"
        "    }\n"
        "    sl.push(",
    ),
]

# Loop 5 审的是「验证面扩出去之后，它还站得住吗」。群体机与社会机的真表上
# 三鉴报 0 条——那正是最需要证据的时候，故这组变异全部冲这条 0 去。
LOOP5 = [
    (
        "L1 群体规格少导一条迁移",
        "audit/fleet.mbt",
        "  let transitions : Array[(String, String, String)] = []\n"
        "  for t in @g.transitions() {\n",
        "  let transitions : Array[(String, String, String)] = []\n"
        "  let mut sk_n = 0\n"
        "  for t in @g.transitions() {\n"
        "    sk_n += 1\n"
        "    if sk_n > 41 {\n"
        "      continue\n"
        "    }\n",
    ),
    (
        "L2 群体规格起点写错",
        "audit/fleet.mbt",
        "    initial: @g.initial().designation(),",
        '    initial: "孤岛",',
    ),
    (
        "L3 三鉴发现不分层（全部塞进已知设计）",
        "audit/fleet.mbt",
        "    if is_known_fleet(machine, f) {\n      known.push(f)",
        "    if true {\n      known.push(f)",
    ),
    (
        "L4 变异网少一族",
        "audit/mutants.mbt",
        "    for kind = 0; kind < 6; kind = kind + 1 {",
        "    for kind = 0; kind < 5; kind = kind + 1 {",
    ),
    (
        "L5 「填一个不可达终点」这一族变成空操作",
        "audit/mutants.mbt",
        '    terminal = "查无此位"\n    expect = "方法错"',
        '    terminal = spec.terminal\n    expect = "方法错"',
    ),
    (
        "L6 变异网期望家族写错（条件布尔 → 方法错）",
        "audit/mutants.mbt",
        '      expect = "条件布尔"',
        '      expect = "方法错"',
    ),
    (
        "L7 「删掉一条迁移」这一族不再删",
        "audit/mutants.mbt",
        "  } else if transitions.length() < 2 {\n"
        "    // 删掉一条迁移：某处位置可能因此不再被绑定／进入／可达\n"
        "    skip = true\n"
        "  } else {\n",
        "  } else if transitions.length() < 2 {\n"
        "    // 删掉一条迁移：某处位置可能因此不再被绑定／进入／可达\n"
        "    skip = true\n"
        "  } else if false {\n",
    ),
    (
        "L8 设计图少一条接口",
        "ml/design.mbt",
        '    ("9. 与 Python 生态对接（本包已实现）", "已实现"),\n',
        "",
    ),
    (
        "L9 着色声明去掉「不实现」",
        "src/petri.mbt",
        "；本面不实现着色。",
        "；本面有颜色。",
    ),
]

# Loop 6 审的是英文对照层。这一层曾只查**形状**——ASCII、非空、不等于中文、
# 互异——于是把每一个词改回旧样子，整套判据依然全绿。「测试全过」不是 review，
# 而「形状合格」连测试都算不上。E1–E7 冲 `src/en_test.mbt` 里钉死的 34 位置／
# 8 槽／11 阶段／5 回执，E8–E10 冲群体机那一侧（那一层曾整层没有任何判据）。
# 这些词是**决定**，不是中文的直译，所以每个决定都得有牙齿。
LOOP6 = [
    (
        "E1 修习 读回 Discipline（与群体规训 Disciplined 撞车）",
        "src/en.mbt",
        '    Discipline => "Cultivation"',
        '    Discipline => "Discipline"',
    ),
    (
        "E2 交织 读回 Weaving（丢掉「互」）",
        "src/en.mbt",
        '    Weaving => "Interweaving"',
        '    Weaving => "Weaving"',
    ),
    (
        "E3 自缚 读回 Binding（丢掉「自」）",
        "src/en.mbt",
        '    Binding => "Self-binding"',
        '    Binding => "Binding"',
    ),
    (
        "E4 处境 读回 Occasion（occasion 是特定场合，不是境况）",
        "src/en.mbt",
        '    Occasion => "Situation"',
        '    Occasion => "Occasion"',
    ),
    (
        "E5 先行 读回 Anticipation（说的是心态，不是结构关系）",
        "src/en.mbt",
        '    Antecedent => "Antecedent"',
        '    Antecedent => "Anticipation"',
    ),
    (
        "E6 阶段 读回描述短语（会随成员变化悄悄过期）",
        "src/en.mbt",
        '    Release => "Release"',
        '    Release => "The Arising of Freedom"',
    ),
    (
        "E7 无路 读回 No Edge（edge 与「界域 frontier」撞车）",
        "src/en.mbt",
        '    Block(_) => "No-way"',
        '    Block(_) => "No Edge"',
    ),
    (
        "E8 群体修习阶段 读回 Cultivating（一个定名两个英文词）",
        "group/en.mbt",
        '    Cultivating => "Cultivation"',
        '    Cultivating => "Cultivating"',
    ),
    (
        "E9 成体 读回 Coming to a Body（阶段名里唯一的长句）",
        "group/en.mbt",
        '    Bodied => "Bodied"',
        '    Bodied => "Coming to a Body"',
    ),
    (
        "E10 群体自缚 读回 Self-bound（与主体侧 Self-binding 不同源）",
        "group/en.mbt",
        '    SelfBound => "Self-binding"',
        '    SelfBound => "Self-bound"',
    ),
    # gloss 是散文而不是名字，所以这一层整体漏检过一次：把状态改名为 Cultivation
    # 的那次提交里，位置 gloss 和触发句两处已经改了，位置 gloss 却仍然写着
    # discipline。E11／E12 就是冲这个来的。
    (
        "E11 修习位置 gloss 退回 discipline（与本次改名自相矛盾）",
        "src/en.mbt",
        "those reefs is cultivation.",
        "those reefs is discipline.",
    ),
    (
        "E12 群体修习 gloss 退回 discipline（与 group/en.mbt 的规则相矛盾）",
        "group/en.mbt",
        "-- cultivation, reenacted at group scale.",
        "-- discipline, reenacted at group scale.",
    ),
]

# 闸门审计组。审的是「重裁出来的判词」这一层：账本记了判词，记了尺子的指纹，
# 审计时重裁一遍并比对。这一层如果没牙齿，闸门就是「记了一句话」而不是「跑过一次」。
#
# 锚点一律打在**有牙齿的那一层**：打在 `audit_summary` 这种只读字段的包装层没用，
# 恒真变异会活着。所以下面五条分别冲：指纹本身、尺子比较、判词比对、失败闭合、
# 以及最终那个 `ok` 判定。
AUDIT = [
    (
        "A1 闸门指纹恒定（两条不同的尺子算出同一串）",
        "evolution/audit.mbt",
        '    Weighted(o) =>\n      "W|\\{o.name}|\\{o.w_consensus}|\\{o.w_stability}|\\{o.w_residue}|\\{o.w_cost}"',
        '    Weighted(o) =>\n      "W|constant"',
    ),
    (
        "A2 尺子比较恒不成立（尺子动过也看不见）",
        "evolution/audit.mbt",
        "    } else if t.gate != bar {\n      moved += 1",
        "    } else if false {\n      moved += 1",
    ),
    (
        "A3 重裁不比对判词（重裁结果从不与账本对照）",
        "evolution/audit.mbt",
        "    if again.verdict == t.verdict {\n      agreed += 1",
        "    if true {\n      agreed += 1",
    ),
    (
        "A4 没记尺子不算失败（缺输入按通过处理）",
        "evolution/audit.mbt",
        "    if t.gate.length() == 0 {\n      unbarred += 1",
        "    if false {\n      unbarred += 1",
    ),
    (
        "A5 审计结论恒真（永远判通过）",
        "evolution/audit.mbt",
        "pub fn GateAudit::ok(self : GateAudit) -> Bool {\n"
        "  self.disagreed == 0 && self.moved_bar == 0 && self.unbarred == 0\n}",
        "pub fn GateAudit::ok(self : GateAudit) -> Bool {\n  true\n}",
    ),
]

# 规范推理层。审的是「优先 ≠ 击败」这条区分，以及规则库与遭遇层这两份副本
# 是否还对得上。五条分别冲：优先序、击败关系、让位关系、两者的记账口径、以及
# 「十四条 R 编号每一条都被归了类」这条完整性。
DEONTIC = [
    (
        "N1 优先序反了（相位越界那条被排到最后）",
        "multi/deontic.mbt",
        '  ["D1", "D2", "D3", "D7", "D8", "D5", "D4", "D6"]',
        '  ["D2", "D3", "D7", "D8", "D5", "D4", "D6", "D1"]',
    ),
    (
        "N2 击败关系被抹掉（例外退化成普通优先）",
        "multi/deontic.mbt",
        "  [{ by: \"D5\", target: \"D4\", when: FaithDiscourse, }]",
        "  []",
    ),
    (
        "N3 让位关系被抹掉（被压过的规范不再让位）",
        "multi/deontic.mbt",
        "      outranked.push({ loser: id, winner, loser_verdict: n.verdict, })",
        "      ()",
    ),
    (
        "N4 击败被记成让位（硬关系与软关系混成一笔账）",
        "multi/deontic.mbt",
        "      defeated.push({ target: d.target, by: d.by, })",
        "      ()",
    ),
    (
        "N5 少一条背景规则（有一条 R 编号没被归类）",
        "multi/deontic.mbt",
        '    (\n      "R14", "共识即建议：共识只能以建议形式发布，不得替对方作结",\n    ),\n',
        "",
    ),
]

# 契约层。审的是「契约有没有牙齿」：恒真、恒假、以及把判据取料与判定分开之后
# 那些纯函数版的判据是不是还在真的判。
CONTRACT = [
    (
        "C1 回执核验恒真（回执说什么都算相符）",
        "src/contract.mbt",
        "pub fn receipt_matches(\n"
        "  state : SubjectState,\n"
        "  slot : Slot,\n"
        "  out : Outcome,\n"
        ") -> Bool {\n"
        "  same_edges(receipt_edges(out), candidates(state, slot))\n"
        "}",
        "pub fn receipt_matches(\n"
        "  state : SubjectState,\n"
        "  slot : Slot,\n"
        "  out : Outcome,\n"
        ") -> Bool {\n"
        "  true\n"
        "}",
    ),
    (
        "C2 回执核验恒假（一切回执都被判违约）",
        "src/contract.mbt",
        "pub fn receipt_matches(\n"
        "  state : SubjectState,\n"
        "  slot : Slot,\n"
        "  out : Outcome,\n"
        ") -> Bool {\n"
        "  same_edges(receipt_edges(out), candidates(state, slot))\n"
        "}",
        "pub fn receipt_matches(\n"
        "  state : SubjectState,\n"
        "  slot : Slot,\n"
        "  out : Outcome,\n"
        ") -> Bool {\n"
        "  false\n"
        "}",
    ),
    (
        "C3 孤立位置判据恒空（有来路却到不了，不再被点出来）",
        "src/contract.mbt",
        "  for d in sources {\n    if !reachable.contains(d) {\n      out.push(d)\n    }\n  }\n  out\n}",
        "  for d in sources {\n    if false {\n      out.push(d)\n    }\n  }\n  out\n}",
    ),
    (
        "C4 覆盖统计把走过的行算少一行",
        "src/contract.mbt",
        "  { total: transitions().length(), exercised, missing, }",
        "  { total: transitions().length(), exercised: exercised - 1, missing, }",
    ),
    (
        "C5 契约表少一条（判据清单与契约表不再吻合）",
        "src/contract.mbt",
        "    {\n      kind: AfterStep,\n      check: ReceiptExact,\n      text: \"回执点名的边与迁移表完全相符：多一条、少一条、把缺口说成出路，都是违约\",\n    },\n",
        "",
    ),
]

# 确定性回放层。审的是「恢复失败时会不会说自己失败」：指纹、指纹核验、降级账的
# 三处记账，任何一处被吞掉，恢复就又变成无声的。
REPLAY = [
    (
        "Y1 指纹不读内容（只按长度变化）",
        "coordinator/replay.mbt",
        "    h = h ^ ch.to_int().to_uint64()\n    h = h * 0x100000001b3",
        "    h = h ^ (ch.to_int().to_uint64() & 0)\n    h = h * 0x100000001b3",
    ),
    (
        "Y2 指纹核验被去掉（内容被改过也看不出来）",
        "coordinator/runtime.mbt",
        "  } else if claimed != rebuilt {\n    repairs.push(\n      \"指纹对不上：记的是「\\{claimed}」，重建出来的是「\\{rebuilt}」——内容在恢复途中变了\",\n    )\n  }",
        "  } else if false {\n    repairs.push(\n      \"指纹对不上：记的是「\\{claimed}」，重建出来的是「\\{rebuilt}」——内容在恢复途中变了\",\n    )\n  }",
    ),
    (
        "Y3 坏数字不记降级（猜出来的值悄悄留下）",
        "coordinator/runtime.mbt",
        "      repairs.push(\"无法解析成数字：「\\{s.to_owned()}」→ 记为 0\")\n      0",
        "      0",
    ),
    (
        "Y4 未知的商谈类型码不记降级",
        "coordinator/runtime.mbt",
        "    repairs.push(\"未知的商谈类型码：「\\{t}」→ 记为理论商谈\")\n    @multi.Theoretical",
        "    @multi.Theoretical",
    ),
    (
        "Y5 被整行丢掉的发现不再说话",
        "coordinator/memory.mbt",
        "      repairs.push(\n        \"字段不足的发现行（\\{f.length()} 列），被整行丢掉\",\n      )\n      continue",
        "      continue",
    ),
    (
        "Y6 重放闸门恒真（内容不同也判为一致）",
        "coordinator/replay.mbt",
        "pub fn replay_agrees(a : Runtime, b : Runtime) -> Bool {\n  a.digest() == b.digest() && a.body() == b.body()\n}",
        "pub fn replay_agrees(a : Runtime, b : Runtime) -> Bool {\n  true\n}",
    ),
]

# 内容记忆层。审的是「读一个坏掉的结构会不会挂住」：`supersedes` 是**文件里带来的**
# 指针，一份手改坏或旧版写坏的检查点可以让它指回自己，而没有闸时走这条链就是死循环。
# `Notebook::history` 因此有**两道闸**：一道认出「这个 id 走过了」（环即止），一道是
# 步数上限（一条合法的链里每条发现至多出现一次，所以链长不过笔记本的条数）。
#
# 两条都必须能**红**，而不能是「跑不完」：变异表跑的是全量测试，harness **没有超时**
# ——一条把闸拆得只剩一道的变异如果让测试挂住，harness 自己就挂住了，那不叫抓取，
# 那叫把门禁带进死循环。所以下面两条各自只拆**一道**闸：拆掉环闸时步数上限还在
# （链被截成 [0,1,0]，判据看得见重复的 id），拆掉步数上限时环闸还在（合法的世系被
# 拦腰截断，判据看得见少掉的那一环）。
#
# 编号用 H（history），不与别的组撞：loop 组已经占了 M1–M9，而一个编号在留档里指两件
# 事，审计的人按编号去查就会拿到两个答案——判据看起来清楚，其实读不出来。
MEMORY = [
    (
        "H1 取代链的环没被认出来（同一个 id 走两遍也不停）",
        "coordinator/memory.mbt",
        "        if seen.contains(c) {",
        "        if false {",
    ),
    (
        "H2 取代链的步数上限太紧（合法的世系被拦腰截断）",
        "coordinator/memory.mbt",
        "  while go && steps <= self.findings.length() {",
        "  while go && steps <= self.findings.length() / 2 {",
    ),
]

# 「另一根轴」组。审的是 `exitable_slots`／`moving_slots`／`undecided_at` 这三条
# 新查询：它们答的是**表的事实**，而下游（`riantr/MAKED`）曾经把这三件事在自
# 己的数据副本上重建了一遍。判据是拿**独立枚举**对着核的，所以这里每一条都要
# 把答案改坏——恒空、恒真、把「有边」与「会挪动」混作一谈、把「未定」与「同归」
# 混作一谈——而判据必须变红。
AXIS = [
    (
        "X1 可推动的槽恒空（下游拿到一份空清单）",
        "src/loop.mbt",
        'pub fn exitable_slots(state : SubjectState) -> Array[Slot] {\n  let out : Array[Slot] = []\n  for k in all_slots() {\n    if exitable(state, k) {\n      out.push(k)\n    }\n  }\n  out\n}',
        'pub fn exitable_slots(state : SubjectState) -> Array[Slot] {\n  let out : Array[Slot] = []\n  out\n}',
    ),
    (
        "X2 可推动的槽恒真（八槽全给，缺口被抹平）",
        "src/loop.mbt",
        'pub fn exitable_slots(state : SubjectState) -> Array[Slot] {\n  let out : Array[Slot] = []\n  for k in all_slots() {\n    if exitable(state, k) {\n      out.push(k)\n    }\n  }\n  out\n}',
        'pub fn exitable_slots(state : SubjectState) -> Array[Slot] {\n  let out : Array[Slot] = []\n  for k in all_slots() {\n    out.push(k)\n  }\n  out\n}',
    ),
    (
        "X3 可挪动的槽恒空（位置永远不动）",
        "src/loop.mbt",
        'pub fn moving_slots(state : SubjectState) -> Array[Slot] {\n  let out : Array[Slot] = []\n  for k in all_slots() {\n    match step(state, k) {\n      Moved(_, _) => out.push(k)\n      _ => ()\n    }\n  }\n  out\n}',
        'pub fn moving_slots(state : SubjectState) -> Array[Slot] {\n  let out : Array[Slot] = []\n  out\n}',
    ),
    (
        "X4 把未定也算成挪动（位置其实挪不动）",
        "src/loop.mbt",
        'pub fn moving_slots(state : SubjectState) -> Array[Slot] {\n  let out : Array[Slot] = []\n  for k in all_slots() {\n    match step(state, k) {\n      Moved(_, _) => out.push(k)\n      _ => ()\n    }\n  }\n  out\n}',
        'pub fn moving_slots(state : SubjectState) -> Array[Slot] {\n  let out : Array[Slot] = []\n  for k in all_slots() {\n    match step(state, k) {\n      Moved(_, _) => out.push(k)\n      Open(_) => out.push(k)\n      _ => ()\n    }\n  }\n  out\n}',
    ),
    (
        "X5 是否未定恒假（五处未定点不再被点名）",
        "src/loop.mbt",
        'pub fn undecided_at(state : SubjectState) -> Bool {\n  for k in all_slots() {\n    match step(state, k) {\n      Open(_) => return true\n      _ => ()\n    }\n  }\n  false\n}',
        'pub fn undecided_at(state : SubjectState) -> Bool {\n  for k in all_slots() {\n    match step(state, k) {\n      Open(_) => return false\n      _ => ()\n    }\n  }\n  false\n}',
    ),
    (
        "X6 把同归也算成未定（两个维度混成一种不确定）",
        "src/loop.mbt",
        'pub fn undecided_at(state : SubjectState) -> Bool {\n  for k in all_slots() {\n    match step(state, k) {\n      Open(_) => return true\n      _ => ()\n    }\n  }\n  false\n}',
        'pub fn undecided_at(state : SubjectState) -> Bool {\n  for k in all_slots() {\n    match step(state, k) {\n      Open(_) => return true\n      Same(_, _, _) => return true\n      _ => ()\n    }\n  }\n  false\n}',
    ),
    (
        "X7 有边与挪动混为一谈（可推动的槽只给会挪动的那几根）",
        "src/loop.mbt",
        'pub fn exitable_slots(state : SubjectState) -> Array[Slot] {\n  let out : Array[Slot] = []\n  for k in all_slots() {\n    if exitable(state, k) {\n      out.push(k)\n    }\n  }\n  out\n}',
        'pub fn exitable_slots(state : SubjectState) -> Array[Slot] {\n  moving_slots(state)\n}',
    ),
]

GROUPS = {
    "loop1": LOOP1,
    "loop2": LOOP2,
    "loop3": LOOP3,
    "loop4": LOOP4,
    "loop5": LOOP5,
    "loop6": LOOP6,
    "props": PROPS,
    "audit": AUDIT,
    "deontic": DEONTIC,
    "contract": CONTRACT,
    "replay": REPLAY,
    "memory": MEMORY,
    "axis": AXIS,
    # 单条复查用的别名，**不进默认跑**：它与 loop5 里的一条重复，默认跑带上
    # 就会在留档里出现两行同名的判定，看起来像跑了两次。
    "l3": [LOOP5[2]],
}
# 默认跑只取真正的一组一 Loop，别名要显式点名。
DEFAULT_GROUPS = [
    "loop1",
    "loop2",
    "loop3",
    "loop4",
    "loop5",
    "loop6",
    "props",
    "audit",
    "deontic",
    "contract",
    "replay",
    "memory",
    "axis",
]

# 变异条数**由表算出来**，不写死。我在这份头部里写死过「30 条」，而表里其实
# 是 34 条（A5+B5+M9+S6+L9）——写死的数字在表增长时不会跟着动，漂了也没人知道。
# 硬写的计数本身就是一处会骗人的判据。
MUT_COUNT = sum(len(GROUPS[n]) for n in DEFAULT_GROUPS)

SUMMARY = re.compile(r"Total tests:\s*(\d+),\s*passed:\s*(\d+),\s*failed:\s*(\d+)")

LOG_HEADER = """# 变异表判定记录（生成物，勿手改）

这张表是 `python tools/mutate_review.py` 的**输出留档**，为的是让
「每条变异都被判据抓住」这句话不必靠重跑一次破坏工作树的运行来核对。
重跑方式：`python tools/mutate_review.py`（%d 条变异 × 全量测试，约 11-13 分钟）。
本文件**只由全量跑生成**。`python tools/mutate_review.py loop3` 这样的单组跑会
另写 `mutation_review_log.loop3.md`，不会碰这份——单组跑曾经把这份全量记录
覆盖成自己那几行，而我把截断版提交了；工具静默毁掉自己的记录比没有工具更糟。

判读五态：
- `CAUGHT` + 失败数 > 0 —— 判据真的变红了。这是要的结果。
- `COMPILE-ERROR` —— 变异在**编译期**被拒。这**不是**抓取：它证明的是语法，
  不是判据有牙齿。首版四条 `arr[..n]` 切片死在这里，全部重写后才算数。
- `ANCHOR-ERROR` —— 源码形状与表里记的不符（改动导致锚点漂移）。不是抓取，
  得先修表。
- `LEAK-ERROR` —— 施加这条之前工作树就不干净，说明上一条没还原。不是判定，
  是 harness 的错；它存在是为了让那种错当场炸，而不是静默产出假数字。
- `SURVIVED` —— 变异活着。必须归类为「等价」或「具名缺口」，不能悬着。

纪律三条：变异必须**编译得过**（见上）；每条必须在**干净**的工作树上测
（换文件的条目不还原上一条，失败会算到别人头上——B4 曾记着 A5 的 failed=3）；
每条结束时校验 sha256 与开跑前一致——改源码的脚本要自己证明没留痕迹。

""" % MUT_COUNT


def render_log(report, full_run, groups):
    """Render the record to text. Split out from write_log on purpose.

    Anything that needs to reproduce the file must go through HERE, not through
    a second copy of the layout. I once rebuilt the header by hand and produced
    a file that was self-consistent and wrong: one blank line after the header
    where the generator writes three. A hand-rolled reconstruction that checks
    itself against itself proves nothing — only this function defines the truth.
    """
    lines = [LOG_HEADER, ""]
    if not full_run:
        lines.insert(
            1,
            "> **这是单组跑的留档（%s），只覆盖本次跑的那几组。**"
            "全量记录在 `mutation_review_log.md`，本次运行**没有**覆盖它。"
            % ", ".join(groups),
        )
    lines.append("机 | 变异 | 判定 | 详情 |")
    lines.append("|---|---|---|---|")
    for name, verdict, detail in report:
        cells = [c.replace("|", "\\|") for c in (name, verdict, detail)]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def write_log(report, full_run, groups):
    """Write the verdict record — but a PARTIAL run must not clobber the full one.

    I once re-ran `loop1` alone to double-check two mutations after restoring a
    refactor, and it overwrote the committed full record with its own few rows.
    Then I committed that. A tool that silently truncates its own evidence is
    worse than no tool: the record looked authoritative and was wrong.

    So: the full run owns mutation_review_log.md; a partial run writes
    mutation_review_log.<groups>.md instead and says so out loud.
    """
    if full_run:
        path = LOG
    else:
        tag = "-".join(groups)
        path = os.path.join(ROOT, "tools", "mutation_review_log.%s.md" % tag)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(render_log(report, full_run, groups))
    print("wrote " + os.path.relpath(path, ROOT))
    if not full_run:
        print(
            "NOTE: partial run — the full record in mutation_review_log.md was "
            "left untouched (a partial run used to overwrite it; that silently "
            "truncated the committed evidence once already)."
        )


def generated_interfaces():
    """The tracked `pkg.generated.mbti` files, as repo-relative paths.

    `moon test` **rewrites** these in the source tree.  That is invisible until it
    bites: a mutation changes a source file, the build regenerates the interface
    to match the *mutated* source, and the harness restores the source — leaving
    the interface describing code that no longer exists.  The next mutation then
    fails to *build* (rc=1, no summary line), and the harness reports it as
    COMPILE-ERROR — a compile error is explicitly NOT a catch, so the mutation
    looks uncaught when in fact the criteria were never reached.

    It happened for real: the `replay` group's Y4 and Y6 both reported
    COMPILE-ERROR after the `contract` group had touched `src/contract.mbt`.
    Run alone, the very same mutations are CAUGHT.

    So the generated interfaces are snapshotted with the sources and restored
    after every mutation, so each mutation starts from a consistent tree.

    Which files count is decided here, not by the caller.  The walk used to
    take any `pkg.generated.mbti` it could see, and that is how a fetched
    dependency broke the review: `moon fetch` of an OLDER version of the audit
    library drops a tree under `.repos/`, that tree has `pkg.generated.mbti`
    files of its own, and the restore pass -- which walks again at the end of
    every mutation -- tried to write back a snapshot it never took.  KeyError,
    and the whole review died after 80 mutations' work, with the log never
    written.  So: anything under a dotted directory or `_build/` is somebody
    else's tree, not ours.
    """
    out = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [
            d for d in dirnames
            if d != "_build" and not d.startswith(".")
        ]
        for name in filenames:
            if name == "pkg.generated.mbti":
                full = os.path.join(dirpath, name)
                out.append(os.path.relpath(full, ROOT).replace("\\", "/"))
    out.sort()
    return out


def run_tests():
    proc = subprocess.run(["moon", "test"], cwd=ROOT, capture_output=True)
    text = (proc.stdout + proc.stderr).decode("utf-8", errors="replace")
    return proc.returncode, text


def main():
    wanted = sys.argv[1:] or DEFAULT_GROUPS
    table = []
    for name in wanted:
        table.extend(GROUPS[name])

    originals = {}
    hashes = {}
    for _, rel, _, _ in table:
        if rel not in originals:
            path = os.path.join(ROOT, rel)
            with open(path, "rb") as fh:
                originals[rel] = fh.read()
            hashes[rel] = hashlib.sha256(originals[rel]).hexdigest()
    # 生成出来的接口文件同样入账：moon 会就地重写它们，不还原就等于给下一条
    # 变异留下一个「接口描述着已经不存在的代码」的树。
    for rel in generated_interfaces():
        if rel not in originals:
            path = os.path.join(ROOT, rel)
            with open(path, "rb") as fh:
                originals[rel] = fh.read()
            hashes[rel] = hashlib.sha256(originals[rel]).hexdigest()

    report = []
    interfaces_ok = True
    interface_count = 0

    def restore_all():
        for rel, blob in originals.items():
            with open(os.path.join(ROOT, rel), "wb") as fh:
                fh.write(blob)

    def dirty_files():
        """源文件里当前与开跑前不一致的那些——只该是本条变异动过的那一个。"""
        out = []
        for rel, blob in originals.items():
            with open(os.path.join(ROOT, rel), "rb") as fh:
                if fh.read() != blob:
                    out.append(rel)
        return out

    try:
        rc, text = run_tests()
        m = SUMMARY.search(text)
        report.append(
            ("BASELINE (no mutation)", "0" if rc == 0 else "rc=%d" % rc, m.group(0) if m else "no summary")
        )
        for name, rel, old, new in table:
            # 每条都在**干净**的工作树上测。这一条不是洁癖：还原原先只发生在
            # 最外层 finally，于是换文件的条目会带着上一个文件的变异跑。
            # B4 因此记了 failed=3，而那 3 条其实是还挂在 src/loop.mbt 上的
            # A5 留下的——B4 单独跑其实是 failed=0，一条**等价变异**，
            # 却因为别人的失败而记成 CAUGHT。数字对不上，判据却看着有牙齿。
            leaked = dirty_files()
            if leaked:
                report.append(
                    (name, "LEAK-ERROR", "working tree dirty before mutation: %s" % ", ".join(leaked))
                )
                restore_all()
                continue
            src = originals[rel]
            # 两侧都归一到 LF 再匹配。本仓是混的：多数文件 LF，少数
            # （society/state.mbt、group/machine.mbt、group/report.mbt）是 CRLF，
            # 表里的锚点因而两写都有——有的是照着 CRLF 手写 `\r\n` 的，有的是 `\n`。
            # core.autocrlf=true 时一次 `git checkout` 就能把整包翻过来；只归一
            # 被搜索侧会把另一种写法的锚点打断（这个坑本轮真踩过，两次）。
            # 还原走的仍是 originals 里的原始字节，不受此处归一影响。
            hay = src.replace(b"\r\n", b"\n")
            needle = old.encode("utf-8").replace(b"\r\n", b"\n")
            repl = new.encode("utf-8").replace(b"\r\n", b"\n")
            hits = hay.count(needle)
            if hits != 1:
                report.append((name, "ANCHOR-ERROR", "%s occurs %d times" % (rel, hits)))
                continue
            with open(os.path.join(ROOT, rel), "wb") as fh:
                fh.write(hay.replace(needle, repl, 1))
            try:
                rc, text = run_tests()
                m = SUMMARY.search(text)
                if not m and rc != 0:
                    # 构建偶发失败时**重跑一次**再判定。变异引起的编译错两次都会错；
                    # 而与变异无关的构建抖动（moon 会就地重写生成出来的接口文件，
                    # 还原与重写撞车时可能读到半写的文件）只该抖动一次。
                    # 不重跑的话，一条本来能抓住的变异会被记成 COMPILE-ERROR——
                    # 而编译错**不算**抓住，于是它看起来像「没抓住」。
                    rc, text = run_tests()
                    m = SUMMARY.search(text)
                if m:
                    verdict = "CAUGHT" if int(m.group(3)) > 0 else "SURVIVED"
                    detail = m.group(0)
                else:
                    # 编译错**不算**抓住：它证明的是语法，不是判据有牙齿。留成
                    # ANCHOR/COMPILE 两态让人看见，而不是并进 CAUGHT 里好看。
                    # 记下**第一条**错误行：只说「编译错」而不说错在哪，等于把
                    # 「没查到的」和「查了但坏了」混成一类。
                    first = ""
                    for line in text.splitlines():
                        if "rror" in line and "Error" not in line[:1]:
                            pass
                        if "Error" in line:
                            first = line.strip()
                            break
                    verdict = "COMPILE-ERROR" if rc != 0 else "SURVIVED"
                    detail = "compile error rc=%d (NOT a catch)%s" % (
                        rc,
                        (" | " + first) if first else "",
                    )
                report.append((name, verdict, detail))
            finally:
                # 立刻还原，让下一条从干净状态起跑。**生成出来的接口文件也要还原**：
                # moon 在测试期间就地重写了它们，不还原的话，下一条变异会在一棵
                # 「接口描述着旧代码」的树上构建，构建失败被记成 COMPILE-ERROR——
                # 而编译错不算抓住，于是判据其实从没被跑到。
                with open(os.path.join(ROOT, rel), "wb") as fh:
                    fh.write(src)
                for gen in generated_interfaces():
                    # 只还原**开跑前就入过账的**接口文件。还原一份没拍过照的
                    # 文件，等于用空快照覆盖别人的树；而抛 KeyError 则更糟——
                    # 它让整轮 review 在最后一刻死掉，留下一份从没写出的记录。
                    blob = originals.get(gen)
                    if blob is None:
                        continue
                    with open(os.path.join(ROOT, gen), "wb") as fh:
                        fh.write(blob)
    finally:
        restore_all()

    for rel, digest in hashes.items():
        with open(os.path.join(ROOT, rel), "rb") as fh:
            same = hashlib.sha256(fh.read()).hexdigest() == digest
        # 生成出来的接口文件归总成一行：它们有二十几份，逐条列出来只是噪声，
        # 而「接口也被还原了」这件事必须说出来——它正是上面那个坑的封口。
        if rel.endswith("pkg.generated.mbti"):
            interfaces_ok = interfaces_ok and same
            interface_count += 1
            continue
        report.append(("RESTORED " + rel, "OK" if same else "HASH-MISMATCH", digest[:16]))
    report.append(
        (
            "RESTORED generated interfaces",
            "OK" if interfaces_ok else "HASH-MISMATCH",
            "%d files" % interface_count,
        )
    )

    # 「全量」= 没点名任何组。传了组名就是部分跑，留档另写，不覆盖全量记录。
    write_log(report, not sys.argv[1:], wanted)
    for name, verdict, detail in report:
        print("%-46s %-14s %s" % (name, verdict, detail))

    # 退出码：有任何一条不是「判据红了」就算不合格。这样它能进 CI，而不是
    # 只在有人记得看输出时才有意义。
    bad = [n for (n, v, _) in report if v not in ("CAUGHT", "OK") and not n.startswith("BASELINE")]
    survived = [n for (n, v, _) in report if v == "SURVIVED"]
    if survived:
        print("\nSURVIVED (must be classified, not left hanging):")
        for n in survived:
            print("  - " + n)
    if bad:
        print("\nFAIL: %d mutation(s) did not turn the criteria red." % len(bad))
        return 1
    print("\nOK: every mutation turned at least one criterion red; sources restored.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
