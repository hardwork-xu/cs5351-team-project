# ContextForge v0.1 Implementation Plan / 分阶段实施计划

**Goal：**在既有 CS5351 仓库中完成可离线运行、可追溯且不丢弃必选规则的 ContextForge v0.1。
**Architecture：**原文读取 → 配置绑定 → 保守作用域 → 明确检查 → 字节预算 → Markdown/JSON 成对输出；确定性函数与 I/O 分离。
**Tech Stack：**Python 3.11+、标准库、markdown-it-py、受限 PyYAML、pytest。
**Spec：**同目录 `CONTEXTFORGE_MVP_SPEC.md`，完整阅读后执行；契约优先于任务示例。
**Executor：**开发工具；有本地编辑与终端能力时顺序实施。宿主支持 TDD/执行计划技能时可用，但不得把未安装技能或付费服务设为前置条件。

> 本计划中的代码是要放入测试的行为示例，不是已存在或已通过的代码。开始时所有复选框为空。每项功能经过真实测试后再记录结果；不填写虚构执行次数、commit 或 PR。

## Global Constraints / 全局约束

- 保留原有成员目录、README 状态说明、周记录、燃尽图和 PR 模板，不重排仓库。
- 只做本地 CLI，不添加模型调用、Web、数据库、语义去重或任意自然语言冲突解决。
- 两类输入必须同时支持；必选和 needs_review 不可被预算/任务排除。
- 预算仅 `bytes`，最终渲染是唯一真值；必选超限完整保留并退出1。
- 输入说明只作为数据，不执行命令、不安装其依赖、不读取越界目标。
- 无时间戳/绝对路径/随机值的确定性产物；输出必须成对发布，禁止覆盖已有目录。
- 所有同名模型、函数和状态使用规格第12节的契约；不要另建 `RuleV2` 等平行模型。
- 不 push、不建远程 Issue/PR、不自行合并，除非用户另行明确授权对应动作。

## Review Focus / 重点防错

| 条件 | 应有行为 | 测试责任 |
| --- | --- | --- |
| unknown + optional + 不相关任务 | 仍保留，不被后置过滤推翻 | T3、T6 |
| Markdown 引用定义位于被裁剪章节 | 全文保守降级，不产生断裂摘录 | T2、T5 |
| 原文围栏比输出围栏长或未闭合 | 外层自适应围栏，不吞没后续来源 | T4 |
| 正文恰好能放入但来源包装超限 | 以完整输出为准，不谎报 within_budget | T6 |
| 第二份产物写入失败或旧目录存在 | 不发布半成品、不覆盖旧内容 | T4、T7 |

## 执行前检查：并入 T1，不另建空项目

只读运行：

```bash
git status --short
git branch --show-current
git log -1 --format=%H
git remote -v
python --version
```

读取仓库现有 AGENTS（存在时）、README、GITHUB-GUIDE、选题页、Week 3 原方案、现有 src/tests/pyproject/锁文件。检查与本规格的基线差异。

工作区已有未提交修改时保护它们，不 reset/clean/stash；若目标文件与用户改动冲突，完成不冲突部分并明确报告冲突，不擅自覆盖。若已在合适功能分支上就继续；若在 main 且工作区干净，为本地原型创建 `feature/contextforge-v0.1`（同名存在时先检查，不强制覆盖）。没有 Git 时也可在用户提供目录实现，但报告无法核对提交号。

## T1：工程入口、模型、配置与路径契约

**目标：**能导入 contextforge，拥有统一类型，正常/异常配置与路径规则可测试。
**创建：**`pyproject.toml`、`requirements-dev.lock`、`src/contextforge/{__init__,__main__,models,errors,paths,config,cli}.py`、`py.typed`。cli此时仅需 help/version；不伪称 build 完成。
**测试：**`tests/test_config.py`、`tests/test_paths.py`。
**对应：**工作包 A；矩阵 A06、A14、A17–A19、A37 的基础行为。

**Produces：**规格第12节全部模型/异常，以及 `load_config`、`bind_config`、路径规范化帮助函数。`TaskType`、`ScopeStatus`、`RuleState`、`Severity` 均采用字符串枚举；模型不自行读文件。

- [ ] 在干净项目虚拟环境中安装最小开发依赖，确认 pytest 可运行；生成精确依赖锁并验证可重新安装。
- [ ] 先写配置/路径测试，再运行，确认失败是尚缺目标行为，不是外部网络或环境故障。
- [ ] 实现严格字段/类型校验、规则绑定失败、UTF-8/TOML错误、path规范化与拒绝越界。
- [ ] 运行针对性测试、导入检查、`--help/--version`；只在真实通过后记录进度。

最小失败测试示例：

```python
import pytest
from contextforge.config import load_config
from contextforge.errors import ContextForgeError


def test_filter_without_explicit_optional_is_error(tmp_path):
    (tmp_path / '.contextforge.toml').write_text(
        'schema_version = 1\n'
        '[[rules]]\n'
        'source = "AGENTS.md"\n'
        'heading_path = ["Rules"]\n'
        'task_types = ["fix"]\n', encoding='utf-8'
    )
    with pytest.raises(ContextForgeError):
        load_config(tmp_path, None)
```

```bash
python -m pytest tests/test_config.py tests/test_paths.py -q
python -m contextforge --help
python -m contextforge --version
```

**停止条件：**配置错误明确失败，路径边界测试通过，类型契约齐全。不要因为还没有 parser 而把配置错误全部吞掉；配置绑定部分可用手工构造 Rule 测试。

## T2：两类读取、Markdown 切片和来源行号

**目标：**读取完整且可追溯；不确定格式保守降级。
**创建：**`readers.py`、`tests/test_readers.py`、`tests/fixtures/`。
**Consumes：**models/errors/paths。
**Produces：**`read_rules(root: Path) -> ReadResult`。
**对应：**B；矩阵 A01–A10、A17、A38。

- [ ] 先写两个输入格式、frontmatter偏移、嵌套、围栏伪标题、Setext/前言和非UTF-8测试。
- [ ] 运行新增测试看到目标失败，再实现扫描、只读快照与源码切片。
- [ ] 加安全frontmatter、重复键/alias/tag、未知字段、引用式Markdown整文件降级测试，再实现对应行为。
- [ ] 测试无重复覆盖、正文拼回、相同快照稳定ID、中文/BOM/CRLF和资源上限。

```python
from contextforge.readers import read_rules


def test_frontmatter_line_numbers_are_original(tmp_path):
    folder = tmp_path / '.github' / 'instructions'
    folder.mkdir(parents=True)
    (folder / 'python.instructions.md').write_text(
        '---\napplyTo: "**/*.py"\n---\n# Tests\nRun pytest.\n',
        encoding='utf-8'
    )
    rules = read_rules(tmp_path).rules
    assert len(rules) == 1
    assert rules[0].source.start_line == 4
    assert rules[0].source.end_line == 5
    assert rules[0].text == '# Tests\nRun pytest.\n'
```

```bash
python -m pytest tests/test_readers.py tests/test_config.py tests/test_paths.py -q
```

**停止条件：**两类格式都有自动测试，行号可以与原文件逐行核对；配置指向降级前子标题时不能错绑整文件。

## T3：保守作用域与 optional 相关性

**目标：**将 matched/not_matched/unknown 分清，并避免 optional 绕过保护。
**创建：**`scope.py`、`tests/test_scope.py`。
**Consumes：**read_rules、load_config、bind_config、TaskSpec/RulePolicy。
**Produces：**`resolve_scope(...) -> tuple[ScopedRule,...]`、`classify_candidate(scoped_rule: ScopedRule, task: TaskSpec) -> CandidateEligibility`；供checks/selector共用候选资格与effective_files。
**对应：**B；矩阵 A01、A03、A09、A11–A16。

- [ ] 先写 glob 表驱动测试，包括 `**` 的零层目录、目录段边界、大小写、未知语法和混合模式。
- [ ] 写根/嵌套父子共存、空变更、已删除路径测试，再实现matcher和来源作用域；空变更时global optional带paths也必须保守保留。
- [ ] 写 optional过滤与unknown优先级测试，再实现共用候选判定；不可影响必选内容。
- [ ] 核对未知来源不是空集合；不使用字符串前缀代替目录边界。

```python
from contextforge.config import load_config, bind_config
from contextforge.models import TaskSpec, TaskType
from contextforge.readers import read_rules
from contextforge.scope import resolve_scope


def test_unsupported_apply_to_is_unknown(tmp_path):
    folder = tmp_path / '.github' / 'instructions'
    folder.mkdir(parents=True)
    (folder / 'rules.instructions.md').write_text(
        '---\napplyTo: "src/{a,b}/**"\n---\n# Rules\nKeep me.\n',
        encoding='utf-8'
    )
    read = read_rules(tmp_path)
    policies = bind_config(read.rules, load_config(tmp_path, None))
    task = TaskSpec(task_type=TaskType.FIX,
                    changed_files=('src/c/app.py',), budget=4096)
    scoped = resolve_scope(read.rules, task, policies)
    assert len(scoped) == 1
    assert scoped[0].scope_status.value == 'unknown'
```

```bash
python -m pytest tests/test_scope.py tests/test_readers.py tests/test_config.py -q
```

**停止条件：**所有来源规则可解释地分类；只删除确定不匹配/明确optional不相关的块，不做语义推断。

## T4：纯渲染、报告构造与成对发布

**目标：**先建立唯一渲染/计量基础，供后续预算调用；I/O失败不会留下半成品。
**创建：**`render.py`、`report.py`、`output.py`、`tests/test_report.py`。
**Consumes：**Rule、SelectionResult、Diagnostic、ReadResult、Config。
**Produces：**`render_bundle`、`render_report`、`write_outputs`。
**对应：**E；矩阵 A33、A34、A41、A42。

- [ ] 先写原文保留、自适应围栏、准确输出bytes、JSON稳定序列化的测试。
- [ ] 用人工构造的 SelectionResult 测报告字段与状态计数；这些是测试数据，不是运行报告。
- [ ] 写新目录成对发布、已有目录不覆盖、第二份写入失败测试，再实现安全发布。
- [ ] 验证不向bundle/report注入当前时间、输出路径、主机或随机值。

```python
import pytest
from contextforge.errors import ContextForgeError
from contextforge.output import write_outputs
from contextforge.readers import read_rules
from contextforge.render import render_bundle


def test_raw_fence_cannot_close_outer_excerpt(tmp_path):
    body = '# Rules\n````python\n# not a section\n````\n'
    (tmp_path / 'AGENTS.md').write_text(body, encoding='utf-8')
    result = render_bundle(read_rules(tmp_path).rules)
    assert body.encode('utf-8') in result
    assert b'`````markdown\n' in result


def test_existing_output_is_never_overwritten(tmp_path):
    out = tmp_path / 'old'
    out.mkdir()
    sentinel = out / 'bundle.md'
    sentinel.write_bytes(b'KEEP')
    with pytest.raises(ContextForgeError):
        write_outputs(out, b'new', b'{}\n')
    assert sentinel.read_bytes() == b'KEEP'
```

```bash
python -m pytest tests/test_report.py -q
```

**停止条件：**渲染是纯函数；输出大小可直接 `len(bytes)`；故障注入证明最终目录不发布。此任务不是“完整CLI已完成”。

## T5：引用与结构化约束检查

**目标：**只检查有资格进入bundle的规则；能定位明确问题，不假装做语义推理。
**创建：**`checks.py`、`tests/test_checks.py`。
**Consumes：**ScopedRule、TaskSpec、scope共用候选资格函数。
**Produces：**`check_rules(...) -> CheckResult`，包括被warning升级保护的规则ID。
**对应：**C；矩阵 A08、A20–A26、A40。

- [ ] 先写原文件相对目录解析、正常/缺失链接、锚点/远程info、代码伪链接和图片测试，再实现引用检查。
- [ ] 加越界/链接目标不读取测试；网络调用被替换为抛错，正常build仍不得触发它。
- [ ] 写同键不同值+实际共同作用域、同值/不相交、unknown等测试，再实现冲突检查。
- [ ] 检查optional任务已排除的块不制造冲突；冲突双方升级保护，不被后续预算隐藏。

```python
from contextforge.checks import check_rules
from contextforge.config import load_config, bind_config
from contextforge.models import TaskSpec, TaskType
from contextforge.readers import read_rules
from contextforge.scope import resolve_scope


def test_missing_link_is_warning_with_source(tmp_path):
    (tmp_path / 'AGENTS.md').write_text(
        '# Rules\nRead [tests](docs/missing.md).\n', encoding='utf-8'
    )
    read = read_rules(tmp_path)
    policies = bind_config(read.rules, load_config(tmp_path, None))
    task = TaskSpec(task_type=TaskType.FIX,
                    changed_files=('src/app.py',), budget=4096)
    scoped = resolve_scope(read.rules, task, policies)
    result = check_rules(scoped, tmp_path, task)
    warning = next(d for d in result.diagnostics if d.code == 'REFERENCE_MISSING')
    assert warning.severity.value == 'warning'
    assert warning.source_refs[0].path == 'AGENTS.md'
    assert read.rules[0].id in result.protected_rule_ids
```

```bash
python -m pytest tests/test_checks.py tests/test_scope.py -q
```

**停止条件：**正常例不误报对应问题；明确区分未检查、未知作用域与确定冲突；无网络/命令执行。

## T6：必选保护与准确字节预算

**目标：**所有必须保留内容完整；可选选择顺序、等号与溢出行为稳定。
**创建：**`selector.py`、`tests/test_selector.py`。
**Consumes：**ScopedRule、TaskSpec、CheckResult、render_bundle。
**Produces：**`select_rules(...) -> SelectionResult`。
**对应：**D；矩阵 A15、A16、A23、A27–A32、A34。

- [ ] 先写必选预算正好相等、少1、多1、0以及中文字节测试，确认失败，再实现保护集合与overflow。
- [ ] 先写optional排序、大块放不下继续小块、unknown及冲突保护测试，再实现贪心选择。
- [ ] 用完整render_bundle重新核算每个试放集合，禁止正文长度相加代替。
- [ ] 断言每条规则恰好一个状态、included集合等于最终bundle、预算原因准确。

```python
from contextforge.checks import check_rules
from contextforge.config import load_config, bind_config
from contextforge.models import TaskSpec, TaskType
from contextforge.readers import read_rules
from contextforge.scope import resolve_scope
from contextforge.selector import select_rules
from contextforge.render import render_bundle


def test_required_content_is_kept_when_one_byte_over(tmp_path):
    (tmp_path / 'AGENTS.md').write_text(
        '# Rules\n必须运行测试。\n', encoding='utf-8'
    )
    read = read_rules(tmp_path)
    full_size = len(render_bundle(read.rules))
    task = TaskSpec(task_type=TaskType.FIX,
                    changed_files=('app.py',), budget=full_size - 1)
    policies = bind_config(read.rules, load_config(tmp_path, None))
    scoped = resolve_scope(read.rules, task, policies)
    checks = check_rules(scoped, tmp_path, task)
    result = select_rules(scoped, task, checks)
    assert result.overflow_bytes == 1
    assert result.bundle_bytes == full_size
    assert {r.id for r in result.included_rules} == {r.id for r in read.rules}
```

```bash
python -m pytest tests/test_selector.py tests/test_checks.py tests/test_report.py -q
```

**停止条件：**超过预算是可解释的正确结果，不是靠删必选把断言做绿；结果的bundle字节值必须重新渲染核对。

## T7：完整CLI、示例、故障与复现验收

**目标：**贯通所有功能；一次命令正确完成，两份产物与退出码一致。
**创建/更新：**`service.py`、`cli.py`、`__main__.py`、`examples/login_demo/`、`tests/test_cli.py`、`tests/test_security.py`、`tests/test_reproducibility.py`、README运行说明。
**Consumes：**T1–T6全部接口。
**Produces：**`compile_repository`、完整 `main`、两个运行入口。
**对应：**E与各模块协作；矩阵 A07、A13、A32、A34–A43。

- [ ] 先写CLI参数、完整正常流程、警告、溢出、致命错误和报告交叉核对测试，再实现service/CLI。
- [ ] 按规格生成可演示的小仓库；示例测试不执行被分析的背景产品代码。
- [ ] 加权限/解码/资源/输出失败、符号链接和“不执行说明命令”测试。
- [ ] 用不同输出目录连续30次；用不同PYTHONHASHSEED再比较字节。检查无时间/绝对路径等污染。
- [ ] 跑完整测试并记录实际平台；其他平台及缺权限测试如实列为未验证/skip。

```python
import json
import subprocess
import sys


def test_cli_overflow_still_publishes_both_files(tmp_path):
    root = tmp_path / 'repo'
    root.mkdir()
    (root / 'AGENTS.md').write_text(
        '# Rules\nDo not remove required content.\n', encoding='utf-8'
    )
    out = tmp_path / 'output'
    proc = subprocess.run([
        sys.executable, '-m', 'contextforge', 'build',
        '--repo', str(root), '--task', 'fix', '--changed', 'app.py',
        '--budget', '1', '--out-dir', str(out)
    ], capture_output=True, text=True, check=False)
    assert proc.returncode == 1
    bundle = (out / 'bundle.md').read_bytes()
    report = json.loads((out / 'report.json').read_text(encoding='utf-8'))
    assert report['status'] == 'overflow'
    assert report['budget']['bundle_bytes'] == len(bundle)
    assert b'Do not remove required content.' in bundle
```

```bash
python -m pytest -q
python -m contextforge build --repo examples/login_demo --task fix --changed src/auth/login.py --budget 4096 --out-dir .contextforge-output/manual-login
```

若正常示例required内容确实超过4096，先检查示例是否过大和是否有误包装；不要改算法偷删内容。使用新的输出目录复跑，不提供自动删除旧结果的命令。

**停止条件：**本地完整产品闭环可演示，功能matrix都有对应测试；此时可以报告“本地功能里程碑”，但评估交付仍需T8。

## T8：三种基线、12例、评估脚本和真实交接

**目标：**不仅交代码，还交可复算的本地验证和明确限制。
**创建：**`evaluation/{__init__,run,baselines}.py`、`cases.json`、`labels.schema.json`、`README.md`、`docs/VALIDATION_REPORT.md`。
**Consumes：**同一ReadResult/ScopedRule/renderer及完整CLI。
**Produces：**三方法运行、指标JSON/CSV、独立性能日志和真实验证报告。
**对应：**F；矩阵 A35、A44–A46。

基线与指标新增明确函数：

```text
select_baseline(method: str, read_result: ReadResult,
                scoped_rules: tuple[ScopedRule, ...]) -> tuple[Rule, ...]
# method只接受all或path；path只看来源作用域，不复用optional任务过滤结果。

calculate_metrics(included_ids: set[str], body_bytes: dict[str, int],
                  bundle_bytes: int, all_bundle_bytes: int,
                  human_labels: dict | None) -> dict
# human_labels=None时人类标注相关指标为None并带not_collected原因。
```

- [ ] 先写all/path计量一致、不截断、human_labels缺失和零分母测试，再实现baselines与指标。
- [ ] 建立12例与独立大样例；程序预期写synthetic_expected，不伪造双人标注或holdout。
- [ ] 运行三方法，并执行固定环境5预热+30测量；p95取排序第29项，超目标如实报告。
- [ ] 记录实际环境、命令、退出码、失败/skip、数据路径；无人工标签指标保持null。
- [ ] 复查所有硬约束与验收matrix；在进度表中映射到真实测试名。
- [ ] 最后完整跑测试、构建安装验证和示例；写交接报告，不自行push/merge。

```python
from evaluation.baselines import calculate_metrics


def test_missing_human_labels_are_not_fabricated():
    metrics = calculate_metrics(
        included_ids=set(), body_bytes={}, bundle_bytes=80,
        all_bundle_bytes=80, human_labels=None
    )
    assert metrics['required_retention'] is None
    assert metrics['irrelevant_body_ratio'] is None
    assert metrics['human_labels_status'] == 'not_collected'
```

```bash
python -m pytest -q
python -m evaluation.run --cases evaluation/cases.json --output .contextforge-output/eval-results
python -m pip check
```

**停止条件：**v0.1必需功能、测试、示例、离线评估脚本均交付；未做的人工标签/平台/CI/助手效果单独列明。性能未达标不得写成达标，功能未完成不得用文档掩盖。

## 每个任务完成后的固定记录

更新 `docs/DEVELOPMENT_PROGRESS.md`，只写本任务的真实事实：

```text
Task: T编号和名称
Status: not_started / in_progress / blocked / complete
Files changed: 实际路径
Behavior tests: 实际测试名称
Commands run: 实际命令
Observed results: 实际退出码及通过/失败/skip
Unverified: 未运行平台或检查
Next: 下一任务
```

没有运行某命令就不把它放进已执行列表。需要提交时，先检查 `git diff --check`，仅stage本任务相关文件，不用 `git add .` 混入用户修改。用户未授权提交时保持本地修改并说明；无论是否提交都不得编造commit链接。

## 开发工具 最终回复格式

1. 实际完成的T1–T8任务及未完成项。
2. 主要文件和入口命令。
3. 实际测试统计与环境，不把skip算通过。
4. 三个可复现演示：正常、缺失引用、必选overflow。
5. 实际评估结果及尚缺人工标签/其他平台的限制。
6. Git状态、是否提交/推送；关联链接不存在则写“尚未创建”。

最终不得声称“教授认可”“成员分工完成”“降低模型费用”或“全部兼容Copilot”，除非有另行取得的直接证据。完成后停止，不自行扩展下一版本。
