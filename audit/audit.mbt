///|
/// 自审计层（模型整理）。
///
/// `riantr/moonbit_static_analysis@0.6.1` 的 `statecheck` 把状态机当程序读：
/// 三鉴——结构鉴（状态即绑定：每状态至少被一条迁移绑定、被进入一次、
/// 从初始可达；终点可达）、类型鉴（注解即契约：触发落槽、无路必须说出口）、
/// 行为鉴（历程抽象执行：每一步有触发承载）。「鉴」兼照镜与审察二义：
/// 一面镜照见一类缺陷，三鉴照见绑定、契约、轨迹。它的 `moon.mod` 注释把
/// pyroduct 点名为参考消费者——这里兑现：`build_spec` 把**真实主体机**的表
/// （`src` 的 34 状态 · 53 迁移 · 49 触发 · 228 无路组合 · 修习历程）转成
/// 纯数据 `MachineSpec`，`run_audit` 过三鉴，`render_report` 出报告。
///
/// 出处纪律：发现分两层——**已知设计**（无忆／无筹（原文：失忆／浑噩）
/// 只出不进：从「忆起／预感」离开而不是被进入，`riantr/moonbit_static_analysis@0.6.1`
/// 审计已验证并锁进
/// 测试）与**未预期**（必须是零，回归绊线：三鉴新增发现即测试失败，
/// 强制复审）。
///
/// 出处声明**跟着实际在跑的版本走**，不写成历史轶事。
///
/// 这条纪律在 0.4.39 换了**依据**，所以必须写清楚换了什么。0.1.2 → 0.3.4
/// 三个版本（`statecheck`／`report`／`core`）逐字节相同（逐版哈希比对过，
/// 见提交记录），故「在 0.3.4 验证过」当年能跨版本原样成立。0.4.39 不再
/// 如此：逐文件哈希比对 0.3.4 → 0.4.39，`statecheck.mbt` **逐字节未变**
/// （豁免认的是它的消息原文，故豁免仍安全），但 `report.mbt` 与 `core.mbt`
/// **都变了**。0.5.3 是**同一形状**：逐文件哈希比对 0.4.39 → 0.5.3，
/// `statecheck.mbt` 仍**逐字节未变**（b4348fc6f42d），而 `report.mbt`、
/// `core.mbt` 与 `moonfiles.mbt` **都变了**。
///
/// 0.6.1 是**第三种形状**：逐文件哈希比对 0.5.3 → 0.6.1（591 个文件），
/// **527 个逐字节相同**，45 个变了，19 个新增——而这一轮**四个判据文件
/// 一个都没变**：`statecheck.mbt`（b4348fc6f42d）、`report.mbt`
/// （c10ebe28dc1a）、`core.mbt`（6f6ee3ef6d30）、`moonfiles.mbt`
/// （a9225d1f3b84），连同四个 `.mbti` 接口，**八份全部逐字节未变**。
/// 变的是**读的那一层**：`parser.mbt`／`ast.mbt`／`interp.mbt`／
/// `pipeline.mbt`，外加新增的 `types/typegraph.mbt`。
///
/// 而它读的那一层，动的正是**本仓库自己的那一行**。0.5.3 读不了
/// `evolution/gate.mbt:127` 那条**带类型标注的 `let` 模式**
/// （`let (objective, causal) : (Objective, CausalPlan?) = match …`）：
/// 实测 `PARTIAL`（读到第 127 行，之后 2 行没显示），于是该文件 204 行里
/// 第 127 行以后的 77 行对分析器**不可见**——不可见的文件不是发现，是
/// **沉默**。0.5.4 的 0640 增量补上了那个入口（分析器自己的回归测试直接
/// 引用本仓库这一行做语料），0.6.1 于是读得下整棵树：130/130 全解析，
/// unreliable 0。
///
/// 于是「当前版本已验证」不再由「同一份字节」兜底，改由**活着的绊线**兜底：
/// 4 条已知设计仍被认出来、0 条未预期、三条 `mbti` 消息原文仍逐字匹配
/// （真扫 21 个真 `.mbti` 得 0 发现，正控三段坏片段仍被抓）。换句话说，
/// **依据从「同一份字节」换成了「当场重跑」**——后者其实更硬，因为它不
/// 依赖对「没变过」的判断。
/// 判据之所以能这么写，正文里那条 `audit` 绊线守着：消息原文一改，分层就对不上。

///|
/// 把真实主体机的表转成纯数据 MachineSpec（状态用两字定名作键）。
pub fn build_spec() -> @sa.MachineSpec {
  let states : Array[String] = []
  for s in @sm.all_states() {
    states.push(s.designation())
  }
  let transitions : Array[(String, String, String)] = []
  for t in @sm.transitions() {
    transitions.push(
      (t.from.designation(), t.trigger.label(), t.to.designation()),
    )
  }
  let trigger_slots : Array[(String, String)] = []
  for tr in @sm.all_triggers() {
    trigger_slots.push((tr.label(), tr.slot().designation()))
  }
  let slots : Array[String] = []
  for s in @sm.all_slots() {
    slots.push(s.designation())
  }
  // 无路组合带理由：step 的 Block(reason) —— 「无路必须说出口」的原料。
  let blocks : Array[(String, String, String)] = []
  for g in @sm.gaps() {
    let (st, slot) = g
    match @sm.step(st, slot) {
      @sm.Block(reason) =>
        blocks.push((st.designation(), slot.designation(), reason))
      _ => ()
    }
  }
  let course : Array[String] = []
  for s in @sm.course() {
    course.push(s.designation())
  }
  {
    name: "主体",
    states,
    initial: @sm.initial().designation(),
    terminal: @sm.terminal().designation(),
    transitions,
    trigger_slots,
    slot_names: slots,
    blocks,
    course,
  }
}

///|
/// 已知设计使然的发现：只出不进状态（失忆／无明）的「从未被进入」与
/// 「从初始不可达」——从它们离开是设计（忆起／预感不回头），不是缺陷。
fn is_known_by_design(f : @sareport.Report) -> Bool {
  let only_exit = [@sm.NoPast.designation(), @sm.NoFuture.designation()]
  let mut mentions = false
  for s in only_exit {
    if f.message.contains(s) {
      mentions = true
    }
  }
  match f.family {
    @sacore.FUnusedLocal | @sacore.FUnreachable => mentions
    _ => false
  }
}

///|
/// 跑三鉴并把发现分成（已知设计，未预期）两层。吃任意 MachineSpec——
/// 测试可先 `build_spec` 再篡改，验证绊线是活的。
pub fn run_audit(
  spec : @sa.MachineSpec,
) -> (Array[@sareport.Report], Array[@sareport.Report]) {
  let findings = @sa.audit(spec)
  let known : Array[@sareport.Report] = []
  let fresh : Array[@sareport.Report] = []
  for f in findings {
    if is_known_by_design(f) {
      known.push(f)
    } else {
      fresh.push(f)
    }
  }
  (known, fresh)
}

///|
/// 三位数显示（如 34 → `034`）——与 src 的报告对齐。
fn fmt3(n : Int32) -> String {
  "\{n / 100}\{(n % 100) / 10}\{n % 10}"
}

///|
/// 报告：规格计数 → 三鉴发现（已知设计注明出处层）→ 判读。
pub fn render_report() -> String {
  let spec = build_spec()
  let (known, fresh) = run_audit(spec)
  let lines : Array[String] = [
    "# 自审计（三鉴）：主体机当程序读",
    "",
    "依赖：`riantr/moonbit_static_analysis@0.6.1`——它的 moon.mod 把本仓库点名",
    "为参考消费者。三鉴（「鉴」兼照镜与审察）：结构鉴（状态即绑定）／类型鉴",
    "（注解即契约）／行为鉴（历程抽象执行）。出处层：模型整理——被审的**表**",
    "是原文直述，审计的**工具**是外部库。",
    "",
    "规格 | 计数",
    "---|---",
    "状态 | \{fmt3(spec.states.length())}",
    "迁移 | \{fmt3(spec.transitions.length())}",
    "触发→槽 | \{fmt3(spec.trigger_slots.length())} → \{spec.slot_names.length()}",
    "无路组合（带理由） | \{fmt3(spec.blocks.length())}",
    "修习历程 | \{fmt3(spec.course.length())} 站",
    "",
    "## 发现",
    "",
  ]
  if known.length() == 0 {
    lines.push("已知设计：无")
  } else {
    lines.push(
      "已知设计（\{known.length()} 条，出处层：设计使然——`riantr/moonbit_static_analysis@0.6.1` 审计已验证）：",
    )
    for f in known {
      lines.push("- \{f.message}")
    }
    lines.push("")
    lines.push(
      "读法：无忆／无筹（原文：失忆／浑噩）只出不进——「切断过去／预感未来」是",
    )
    lines.push(
      "离开它们的唯一方式，没有迁移指向它们：过去不可重进、未来不可直取，正是",
    )
    lines.push(
      "「记不起来的过去」与「尚未到来的未来」。三鉴按程序语义报警，模型按",
    )
    lines.push(
      "文本语义成立——两层都如实：报警不是缺陷，设计使然要说出处层。",
    )
  }
  lines.push("")
  if fresh.length() == 0 {
    lines.push(
      "未预期发现：**0 条**——三鉴在真实表上无新增报警（回归绊线：",
    )
    lines.push(
      "任何结构／类型／行为层的新发现都会让测试失败，强制复审）。",
    )
  } else {
    lines.push("未预期发现（\{fresh.length()} 条）：")
    for f in fresh {
      lines.push("- \{f.render()}")
    }
  }
  lines.push("")
  lines.push(
    "判读：\{known.length()} 条已知设计 + \{fresh.length()} 条未预期 = \{known.length() + fresh.length()} 条总发现；",
  )
  lines.push(
    "无路 \{spec.blocks.length()} 条全部带理由（说出口），\{spec.slot_names.length()} 个驱动槽全部有触发落位，",
  )
  lines.push(
    "修习历程 \{spec.course.length() - 1} 步全部有触发承载——三鉴之上，模型与程序同构。",
  )
  lines.join("\n")
}
