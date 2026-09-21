# ContextForge 修复与验收实施计划

> 执行者：开发工具。若环境提供 superpowers 技能，使用 executing-plans 按任务执行；否则按本文逐项完成。每项遵循“复现失败 → 最小修复 → 验证 → 记录”。本文是后续工作计划，不是已完成记录。

**目标：**修复现有 ContextForge v0.1 的已知规格偏差，补齐真实验收证据，再制作独立的离线结果查看页用于演示和手工测试。

**架构：**保留 Python CLI 及现有模块接口，集中修复路径安全、读取解析、规则决策、报告和评估。前端作为开发辅助工具，读取 CLI 产物；不进入 Python 产品执行链。

**技术：**Python 3.11+、现有 markdown-it-py / PyYAML / pytest；查看页使用原生 HTML/CSS/JavaScript，无新增前端框架。

**依据：**`docs/engineering/CONTEXTFORGE_MVP_SPEC.md`、`CONTEXTFORGE_IMPLEMENTATION_PLAN.md`；查看页详见 `docs/engineering/CONTEXTFORGE_VIEWER_TEST_PLAN.md`。

**执行状态（2026-09-21，修复轮结束后回填）：**本文所有 49 项均已勾选，依据是每项都对应到真实存在并通过的测试或真实产出的产物，而不是计划本身。证据位置：`docs/VALIDATION_REPORT.md`（§2 测试统计、§3 演示、§4 评估、§5 性能、§6 确定性、§7 H01–H14、§8 A01–A46、§9 查看页、§10 缺口）与 `docs/DEVELOPMENT_PROGRESS.md` 的 R1–R7 小节。各阶段测试子集在当前树上重跑通过：R1 组 36 passed + 1 skipped、R2 组 51 passed、R3 组 30 passed、R4 组 19 passed、R5 组 29 passed，`python -m pip check` 无破损依赖。勾选不等于无条件成立，以下三项带明确限制：第 48 项的真实 symlink 子例在本机 skip（POSIX/权限不足），第 163 项的“≤1 秒”只是待确认目标且最新一次实测 p50 为 1537.140 ms（未达标，如实保留，未删样本），第 183 项的离线 wheel 检查因当时无法访问包索引只验证了元数据与入口点。

## 范围和工作约定

- 当前是已有实现的修复，沿用代码；不要重做 T1–T8 或新建另一套项目。
- 先检查实际 Git 状态和 AGENTS.md，保留用户修改。不自动提交、推送、创建远程 Issue/PR 或合并。
- 保持产品离线、不执行说明命令、不导入被分析项目、不调用模型；两种输入格式都必须继续可用。
- 必选及不确定规则完整保留；预算按最终 UTF-8 bundle 字节计算；退出码保持 0/1/2 契约。
- 原规格 H01 不增加 Web 后端。新增查看页是本次提出的测试辅助工具，须在文档中明确这一补充范围，不能声称原规格原本要求前端。
- 当前检查基线：提交 `7e8bd9296f436719a6bd7dcb0ee3a7569878b740`，Windows/Python 3.11.14；100 passed、1 skipped。这些是历史结果，修改后必须重新测量。
- 原检查报告在 `.contextforge-output/audit-20260921/REVIEW.md`，探针脚本在同目录 `reproduce.py`。该目录被 Git 忽略；本文已独立列出必要反例，不得因换机器缺少该目录而跳过修复。
- 原探针脚本只记录 expected/actual，退出 0 不代表行为合格；将反例转换成带断言的 pytest 测试。
- 所有目录、链接、权限和越界测试只使用临时合成仓库。不要访问真实敏感文件，不要用跨 shell 的递归删除命令清理 junction。
- 每项独立验收后再进入下一项；合理实现选择自行完成，不反复索要已经明确的任务确认。真实权限或环境阻塞单独记录。

## 文件职责

| 文件 | 修改目的 |
| --- | --- |
| `src/contextforge/paths.py` | 共用路径、边界和链接检查 |
| `readers.py`、`models.py` | 有界读取、原始哈希、正文切片、frontmatter 元数据 |
| `scope.py`、`config.py` | 同一 glob 子集校验，不确定输入与非法配置分开处理 |
| `checks.py` | 安全引用检查、完整冲突诊断 |
| `report.py`、`service.py` | 状态、计数、稳定去重、产物核验 |
| `cli.py`、`output.py` | 输出位置限制及失败不发布 |
| `evaluation/run.py`、`baselines.py`、`cases.json`、`labels.schema.json` | 真实评估、标签加载和指标 |
| `tests/test_*.py` | 在相应模块添加反例，不靠修改预期掩盖失败 |
| `tools/report_viewer/` | 独立离线查看页及演示资料，见前端方案 |

表中省略目录的 Python 产品文件均位于 `src/contextforge/`。

## R1：先恢复路径与读取安全边界

**修改：**paths、readers、config、checks、cli、output；测试归入 `test_paths.py`、`test_security.py`、`test_cli.py`、`test_report.py`。

**接口：**保持 `compile_repository`、`write_outputs` 公共签名；输出位置相对输入根的检查放在 CLI 调用发布之前，共用帮助函数可放 paths.py。

- [x] 写下列失败测试并实际观察失败：目录 junction、说明文件 symlink、配置路径链接、changed 路径穿过被排除目录中的越界链接、输出祖先链接；未取得创建权限的真实链接测试标 skip，同时保留可执行的单元测试。
- [x] 复现引用 `[x](..%5Coutside%5Cguide.md)`：outside 是临时 repo 的兄弟目录。期待 `REFERENCE_OUTSIDE_REPO`，且对目标的存在性/读取调用未发生。
- [x] 对目录扫描注入 `PermissionError`，期待退出 2 且目标输出目录不存在；不要把它转成 NO_INSTRUCTION_FILES。
- [x] 测试输出在 `repo/src/generated` 被拒绝；`repo/.contextforge-output/new` 与仓库外显式新目录允许；所有失败都保留旧文件。
- [x] 统一检查完整路径组件和 Windows reparse-point；采用 Python 3.11 可用机制，不直接依赖较新 Python 才有的 API。先检测不允许的链接入口，再进行边界与目标检查。
- [x] 引用只解码一次；在 Windows 分隔符解释前完成可靠的越界判定。链接不可安全验证时 warning，不访问其目标。保留合法仓库内 `../` 引用。
- [x] 改为有界读取：单文件至多读取上限+1字节用于判断，配置同理；落实文件数和合计大小限制。扫描异常统一为带诊断的 ContextForgeError。
- [x] 运行 `python -m pytest tests/test_paths.py tests/test_security.py tests/test_cli.py tests/test_report.py -q`。

关键断言示例，放在实际 CLI 测试中，root/out 由 tmp_path 创建：

```python
code = main(["build", "--repo", str(root), "--task", "fix", "--changed", "app.py",
             "--budget", "4096", "--out-dir", str(root / "src/generated")])
assert code == 2
assert not (root / "src/generated").exists()
```

**完成条件：**输入/输出不沿禁止的链接穿越，权限/资源失败不会发布两份产物；原有安全发布测试继续通过。

## R2：修正 YAML、glob、复核状态及配置契约

**修改：**readers、scope、config、service、report；测试归入 readers/scope/config/cli。

**接口：**继续使用 `ScopeStatus`、`CandidateEligibility` 和五种 `RuleState`；不增加相互冲突的第二套分类。

- [x] 参数化测试 `applyTo: null`、数字、布尔、anchor/alias、merge、自定义 tag、重复键、嵌套集合、多文档；要求整文件降级、原文完整、included=true、退出 1。
- [x] 使用 YAML token/event 或真正受限的 SafeLoader 检查不支持的结构；不要再通过 compose 后未保留的 anchor 属性判断。
- [x] 测试 extglob `src/@(auth|api)/**`、混合有效/未知模式：source 为 unknown，保守保留。
- [x] 同一个非法模式出现在 TOML `paths` 时退出 2；glob 支持性校验由一处定义，输入降级和配置报错由调用方决定。
- [x] 未知作用域、解析降级及空变更列表产生对应 warning；空列表包含 EMPTY_CHANGED_FILES，即使只发现全局规则也不能缺失该输入诊断。
- [x] 验证顶层状态 `overflow > needs_review > ok`；存在复核事项时退出 1，规则状态与报告一致。不要只在报告层改状态而遗漏原因诊断。
- [x] 运行 `python -m pytest tests/test_readers.py tests/test_scope.py tests/test_config.py tests/test_cli.py -q`。

关键输入与断言：

```python
(root / ".github/instructions").mkdir(parents=True)
(root / ".github/instructions/a.instructions.md").write_text(
    "---\napplyTo: null\n---\n# R\nKeep.\n", encoding="utf-8")
result = compile_repository(root, TaskSpec(TaskType.FIX, ("app.py",), 4096))
report = json.loads(result.report)
assert result.exit_code == 1
assert report["status"] == "needs_review"
assert all(r["included"] for r in report["rules"])
```

**完成条件：**不确定输入不会被误排除；非法配置不会生成成功产物。

## R3：恢复原文、物理行号及 Markdown 完整性

**修改：**readers、models、report、service；测试归入 readers/report/cli。

- [x] 用 BOM+CRLF 原始 bytes 测试 `raw_sha256 == sha256(raw)`；规范化仅用于解析，保存原始摘要与大小。
- [x] 测试首标题前纯空白、U+2028/U+0085、无末尾 LF、ATX/Setext、列表/引用块/多重围栏；拼回等于规范化正文，物理行号以 CRLF/CR→LF 后的 LF 为准。
- [x] 保存有效 frontmatter 原文和原始行号元数据；不改变已有必需字段语义。
- [x] 从完整 CommonMark 解析结果识别引用定义/使用，引用式结构整文件降级；代码中的伪定义不误触发。
- [x] 复现 `# A\nRead [x].\n# B\n> [x]: missing.md\n`，期待整文件保留、降级诊断、缺失引用 warning。
- [x] 正文/代码块包含 `## Rule sample` 必须正常编译；修改 service 的包装核验，避免把摘录正文当包装。仍保留 included 集合、最终字节和报告一致性检查。
- [x] 运行 `python -m pytest tests/test_readers.py tests/test_report.py tests/test_cli.py -q`。

关键断言：

```python
raw = b"\xef\xbb\xbf\r\n# R\r\nKeep.\r\n"
(root / "AGENTS.md").write_bytes(raw)
read = read_rules(root)
assert read.files[0].raw_sha256 == hashlib.sha256(raw).hexdigest()
assert "".join(r.text for r in read.rules) == "\n# R\nKeep.\n"
```

**完成条件：**optional 选择不能因切片错位删错正文；合法摘录内容不再导致内部错误。

## R4：修正诊断身份、数量与配置位置

**修改：**checks、models、report；测试归入 checks/report。

- [x] 同一块 `[a](missing-a.md) [b](missing-b.md)` 保留两个不同目标的诊断；重复同一个问题可去重。
- [x] 同一对规则在 x/y 两个键上值不同，保留两条冲突；同一键覆盖多个共同路径不重复成多条相同冲突。
- [x] 冲突 details 中指向真实配置文件及 rules[1]/rules[2]；保持值、来源与配置位置对应关系。
- [x] 区分“排序键”和“诊断身份”：身份包含问题目标/约束键等必要 details，稳定序列化后去重；summary 由最终诊断列表计算。
- [x] 运行 `python -m pytest tests/test_checks.py tests/test_report.py tests/test_reproducibility.py -q`。

关键断言：

```python
warnings = [d for d in report["diagnostics"] if d["severity"] == "warning"]
assert report["summary"]["warning_count"] == len(warnings)
assert {d["details"]["resolved_target"] for d in warnings} == {
    "missing-a.md", "missing-b.md"}
```

**完成条件：**报告列全独立问题，计数与去重后的列表一致，字节确定性仍成立。

## R5：修正评估与性能测量

**修改：**evaluation 现有文件；新建 `evaluation/performance_case.json`；测试归入 `tests/test_evaluation.py`。

**接口：**保留 `calculate_metrics` 现有调用；添加 `evaluation.run --labels PATH` 可选参数。标签文件建议为 case_id 到已裁决标签对象的映射；更新 schema 和 README。新能力应使用合成标签测试，不能伪造人工标注。

- [x] 无关正文比例分母改为 included 正文总字节；空输出为 null。加入以下失败测试后修复：

```python
metrics = calculate_metrics({"kept"}, {"kept": 10, "dropped": 90}, 100, 200,
                            {"required_rule_ids": [], "irrelevant_rule_ids": ["kept"]})
assert metrics["irrelevant_body_ratio"] == 1.0
```

- [x] 加载标签，校验 case/rule ID 与快照一致；缺标签保持 null/not_collected。按 code+规范化 source_refs 匹配诊断，记录 TP/FP/FN 和 precision/recall 的零分母情况；不适用的基线诊断指标标 N/A。
- [x] 实际断言 synthetic_expected；故意把正常案例退出码写成 2 时，评估进程应非零并明确列出不匹配，保留可检查的失败结果。
- [x] 补齐空变更、不相交约束、中文/编码、引用式降级及预算大小场景；至少 12 个固定案例，不要求恰好 12 个。
- [x] 三方法记录完整 bundle bytes、预算溢出、相对 all 的缩减率 `1-C/A`；不截断基线。
- [x] 用独立固定性能样例（例如 50 个说明文件，总文本 ≤1 MiB、预算足够、预期退出 0）运行 5 次预热后 30 次测量。
- [x] 使用 `subprocess.run([sys.executable, "-m", "contextforge", ...], shell=False)` 测量完整 CLI；每次新输出目录，计时包括启动、读取、编译、成对写出和进程结束。丢弃 5 个预热时长，日志写出移到循环外。
- [x] p50 = 30 个排序样本中第 15/16 项均值；p95 = 第 29 项。测试用已知数列断言计算：`statistics.median(range(1,31)) == 15.5`，p95 为 29。
- [x] 固定输入 30 次比较 bundle/report 各自 SHA-256；记录环境和依赖版本。≤1 秒是待确认目标，如实对比，不删慢样本、不宣称所有机器保证。
- [x] 拒绝已有评估输出目录；完整结果构建好后发布。区分“完成但断言失败的评估”和“意外写出中断的半份结果”。
- [x] 运行 `python -m pytest tests/test_evaluation.py tests/test_reproducibility.py -q`，再用新目录执行完整评估。

**完成条件：**评估能够揭示错误，而不只是复制预期；时间和指标与规格口径一致。

## R6：建立独立的离线查看页

先完成 R1–R5，再按 `docs/engineering/CONTEXTFORGE_VIEWER_TEST_PLAN.md` 实现。页面只能辅助观察，不能替代 CLI 自动化断言。

- [x] 创建 `tools/report_viewer/index.html`、`README.md`、`generate_examples.py`。
- [x] 页面对用户选择的 report/bundle 原始文件进行解析和基本一致性检查；显示五种规则状态、诊断、来源、预算和 bundle 原文。
- [x] 用真实 CLI 从临时副本产生示例，每次新输出根；生成器验证退出码、关键字段及失败不发布行为。
- [x] 完成前端方案 F01–F10，保存真实截图和测试记录；没有浏览器能力时明确列为未验证，不把生成 HTML 算浏览器测试通过。

**完成条件：**离线双击能查看真实产物，恶意内容仅作为文本展示，重新导入不会混淆两次结果。

## R7：完整回归与交接

- [x] 将 A01–A46 映射到实际测试函数与执行结果，逐行标通过/失败/skip/未验证；文件头写了编号不等于已覆盖。
- [x] 运行完整 `python -m pytest -q`、`python -m pip check`；离线 wheel 构建，另建隔离环境从本地可用依赖安装验证两个入口。网络/依赖缺失时准确记录，不能跳过后称通过。
- [x] 使用新目录运行正常、缺失引用、overflow、未知作用域、结构化冲突演示；核对退出码及 bundle/report。
- [x] 重新运行离线评估和 30 次复现；性能数据单独存放。
- [x] 更新 `docs/DEVELOPMENT_PROGRESS.md`、`docs/VALIDATION_REPORT.md`、`docs/engineering/USAGE.md`。保留历史日期/结果并追加修复后的证据，不将旧结果改写成新结果。
- [x] 在原 README_FIRST.md 中增加当前产品入口和文档链接，明确早期交接包说明属于历史，避免仍让读者误以为没有产品代码。
- [x] 最后运行 `git diff --check`、查看 Git 状态；仅汇报本地结果，不自行提交/推送。

最终回复应列：修复了什么、实际通过/失败/skip、真实产物位置、前端打开方式和浏览器实测、未验证项。没有人工标签、其他平台、CI、教授认可或真实助手实验时分别写明。

## 重点复核

1. changed/config/reference/output 四种路径入口不能只有其中一种安全；对应 R1。
2. unknown 与 optional/任务不相关/预算同时出现，仍必须保留并退出 1；对应 R2。
3. Unicode 行分隔、引用定义与原文包装标记不能改变切片或诊断；对应 R3。
4. 两个不同问题不能因来源相同而被去重；对应 R4。
5. 预期故意写错、标签缺失、零分母、已有输出目录应产生可区分结果；对应 R5。
