# ContextForge v0.1 初版开发工程规格

**执行对象：开发工具 或其他具备本地文件编辑、终端和测试能力的编程代理。**
**文档日期：2026-09-21。交付性质：开发规格，不是已实现产品或测试报告。**
**目标仓库：`hardwork-xu/cs5351-team-project`。**
**已核对的 main 快照：`5b96a256a3e21c55a2ff5786b3d807204ea1a63d`。**

> 用途：把 Week 3 的《ContextForge 待确认落实方案》转成能够直接实施的 v0.1 规格。开发工具 是编写产品的开发工具，不是产品运行时依赖。本文为初版实现补充的格式、接口和默认值属于工程选择，不代表教授批准、小组最终定题或成员已接受分工。
>
> 阅读顺序：先读本文，再读同目录的 `CONTEXTFORGE_IMPLEMENTATION_PLAN.md`，按任务逐个实现。尚未运行的测试、尚未创建的 Issue/PR、尚未开展的人工评估，一律如实标记。

## 1. 仓库事实与本次边界

### 1.1 已核对的事实

- README 明确：推荐选题为 Task-Aware Agent Instruction Compiler，暂定，等待 Week 3 教授交流；当前没有产品代码或可执行测试。[R1]
- Zheng Shitao 的 Week 3 文档要求本地 Python CLI、两类说明文件、显式任务与变更列表、保守保留、预算选择、引用/结构化冲突检查、Markdown/JSON 输出。[R2]
- PR #3 已合并，但其说明明确“合并文档不等于批准方案”。[R3]
- PR #4 在核对时仍开放；当前 head 为 `eb40e1b4edc3aff4f463ccedf3e7496e0d5bef66`。其最新正文已列出两类文件，刘博表示“计划认领 B”，不是已确认分工。两个早先的 Copilot 线程仍未 resolved，但已 outdated；不能直接把旧评论当作当前正文仍遗漏格式的证明。[R4]
- 仓库要求 Issue → Branch → Commit/Test → PR → Review → Merge → Weekly Record；保留组员原材料，不重排周记录，不编造进度。[R1、R5]

本轮任务是准备开发交接文件，没有向 GitHub 写入代码、创建任务、提交评审或合并 PR。执行代理必须再次检查实际工作区；新代码或新决议出现时保留并做差异说明，不拿本文旧快照覆盖它们。

### 1.2 产品一句话

把仓库中分散的项目说明，整理为“当前任务应参考的、具有来源与选择理由的说明包”；**不能为了变短而删除必选或无法确定是否适用的内容。**

### 1.3 初版完成的含义

一条命令能在本地读取示例仓库，产出 `bundle.md` 和 `report.json`；规则的包含、排除、不确定、预算溢出及明确问题都有可验证行为。完整 v0.1 包含规则检查、可选预算、离线基线和评估脚本，不是只有 CLI 空壳。

内部里程碑 M1 允许先实现读取与报告的端到端切片，但不得将 M1 标成完整 MVP。只有本规格的必需验收完成后，才能称为 v0.1 功能完成。

## 2. 不能改变的产品约束

| 编号 | 硬约束 |
| --- | --- |
| H01 | 只做本地确定性 Python CLI，不做 Web 后端、数据库、聊天界面或服务部署。 |
| H02 | 不依赖 LLM、Embedding、RAG、网络检索、模型 API Key 或付费服务。 |
| H03 | 产品不执行输入说明中的命令，不安装被分析仓库的依赖，不导入或运行其 Python 代码。开发者在隔离环境安装本工具依赖不在此禁令内。 |
| H04 | 同时支持 `AGENTS.md` 和 `.github/instructions/` 下的 `*.instructions.md`；不能先漏掉第二类却声称完成 MVP。 |
| H05 | 已知适用的规则默认必选。只有配置显式 `optional = true` 的块才可因任务或预算排除。 |
| H06 | 作用域未知或解析不确定时保守保留；此保护优先于 optional、任务相关性与优先级。 |
| H07 | 父目录和子目录规则同时适用时都保留，不自动覆盖、去重、改写或合并原文。 |
| H08 | 预算计入最终 bundle 的所有字节，包括标题、来源、包装和分隔符。 |
| H09 | 必须保留的内容超预算时完整输出并报告 overflow；不截句子、不截列表、不截代码。 |
| H10 | 只检查明确结构化的约束冲突；不宣称理解或解决自然语言矛盾。 |
| H11 | 不在确定性产物中写时间戳、耗时、本机绝对路径、随机数或输出目录。 |
| H12 | 输入或写出失败不得留下看似完整的新产物；不得覆盖原始输入、历史结果或成员材料。 |
| H13 | 文件更短不等于实际 token 更少、费用降低或编程任务成功率提高。 |
| H14 | 当前分工、NFR 与课题批准状态必须据实描述；不得替组员补写贡献、会议、教授意见或实验结果。 |

延后：token 计量适配器、真实编程助手接入、业务级 GitHub Actions 集成、自然语言任务理解、语义去重、自动修复、网页界面和模型效果实验。v0.1 可以编写本工具的开发测试，但不必先接 CI 才能验收本地功能。

## 3. 为开工明确的工程默认值

下列是本规格新增的实现选择，不冒充 Week 3 已确认决定。

| 项目 | v0.1 选择 | 理由 |
| --- | --- | --- |
| Python | 3.11+；首轮至少实测一个版本 | 使用标准库 `tomllib`，避免另加 TOML 解析依赖。[T3] |
| 运行入口 | `contextforge build` 与 `python -m contextforge build` | 易于本地演示和自动测试。 |
| 任务枚举 | `feature`, `fix`, `refactor`, `test`, `docs` | 不猜测自然语言任务类别。 |
| 预算 | 非负整数，单位只支持 `bytes` | `len(bundle_bytes)`；不用字符数伪装 token。 |
| 配置 | 仓库根目录 `.contextforge.toml` | 与工具自身的 pyproject 配置分开。 |
| 格式解析 | `markdown-it-py` 的 CommonMark 模式 + 受限安全 YAML frontmatter | 用源码行映射切原文，不用正则模拟整个 Markdown。[T2、T4] |
| 数据模型 | `dataclasses`、`Enum`、类型标注 | 不引入 Pydantic、插件系统或抽象工厂。 |
| 其他库 | 标准库；测试使用 pytest | 不加入 LangChain、FastAPI、向量数据库等。 |
| instructions 发现 | 递归读取 `.github/instructions/` 下文件，含直接子文件 | 细化“目录下”的含义，仍是同一种格式；官方支持子目录，但本工具只实现本规格的语法子集。[T1] |
| 输出 | 两份 UTF-8 文件；新输出目录，不覆盖已有目录 | 方便验证成对输出和失败行为。 |
| 协作 | A–F 只作为模块边界；开发工具 顺序完成技术切片 | 不将代理生成代码登记为已确认的个人分工。 |

依赖版本要求：开发代理先检查仓库已有锁文件；没有时，在干净虚拟环境中解析并实际安装依赖，生成含传递依赖的精确版本锁文件 `requirements-dev.lock`，随后重新安装验证。不要猜测最新版本，不提交整个开发机的无关 `pip freeze`。记录实际测试的 Python 与依赖版本；“3.11+”是支持目标，不等于所有版本均已实测。

## 4. CLI 契约

### 4.1 正常调用

```bash
python -m contextforge build --repo examples/login_demo --task fix --changed src/auth/login.py --budget 4096 --budget-unit bytes --out-dir .contextforge-output/login-demo
```

输出目录相对当前工作目录解释；以上命令在项目根目录运行。`--repo` 指向待分析仓库根目录，不需要该目录真的含有 `.git`。

多文件：重复 `--changed`。大量文件：改用 `--changed-files changes.json`，文件内容是 JSON 字符串数组，例如：

```json
["src/auth/login.py", "tests/test_login.py"]
```

`--changed` 与 `--changed-files` 必须且只能选择一种；显式 JSON `[]` 是允许的边界输入，未提供两种参数是输入错误。不自动执行 `git diff`，不把缺少参数理解为“所有文件”。

### 4.2 参数表

| 参数 | 规则 |
| --- | --- |
| `--repo` | 必填，可读取的目录；可用绝对路径，但产物不保存该绝对路径。 |
| `--task` | 必填，五个枚举值之一；不接受未定义别名。 |
| `--changed` | 每次一个仓库相对文件路径，可重复。 |
| `--changed-files` | JSON 文件路径，相对当前工作目录；只读取其路径数组，不执行内容。 |
| `--budget` | 必填，整数且 ≥ 0；负数、小数和非数值退出 2。 |
| `--budget-unit` | 默认 `bytes`；传入 `tokens` 等未支持单位退出 2，不能静默换算。 |
| `--config` | 可选，仓库相对的 TOML 配置路径；默认 `.contextforge.toml`。默认文件不存在时用保守默认值；显式指定文件不存在时退出 2。 |
| `--out-dir` | 必填；必须不存在。位于输入仓库内时，只允许处于根目录 `.contextforge-output/` 下；也允许明确指定仓库外目录。 |

`--help`、`--version` 应可用且不扫描仓库。未知参数退出 2。

### 4.3 退出码

| 退出码 | 意义 | 产物 |
| --- | --- | --- |
| 0 | 完整成功，没有 warning/error，预算未溢出 | 两份均存在。远程链接未检查等 info 不阻止成功。 |
| 1 | 完整输出，但有人工复核事项或预算溢出 | 两份均存在；顶层状态为 `needs_review` 或 `overflow`。 |
| 2 | 参数、配置、读取、安全检查或写入失败 | 不发布新的目标目录；已有文件不变；stderr 给出诊断。 |

退出码不能只由“有没有写出文件”决定；`overflow` 的正确行为是产物完整但退出 1。

## 5. 输入发现、路径和安全

### 5.1 发现规则

1. 从输入根目录递归寻找名称严格为 `AGENTS.md` 的文件。
2. 从输入根目录 `.github/instructions/` 递归寻找名称以 `.instructions.md` 结尾的文件。
3. 默认不进入名称为 `.git`、`.venv`、`venv`、`node_modules`、`__pycache__` 的目录，也不进入根目录 `.contextforge-output/`。在报告 `discovery_policy` 中列出完整排除策略，不能暗中继续增加排除目录。
4. 不将任意位置的 `foo.instructions.md`、`.github/copilot-instructions.md`、`CLAUDE.md`、`GEMINI.md`、README 或技能文件当作输入规则。本工具不是任何宿主完整的说明加载器。
5. 不读取其他文件正文来扩展规则。相对引用检查只做路径与存在性检查，不递归展开被引用文件。
6. 按规范化仓库相对 POSIX 路径排序；每个文件只读取一次进入内存快照。
7. 没有发现任何受支持文件：输出空规则包与报告，`NO_INSTRUCTION_FILES` warning，退出 1。空白说明文件记入 files 清单，不凭空生成规则。

### 5.2 路径规范化

用户变更路径允许 `src/auth/login.py` 和 `src\auth\login.py` 表达同一路径；转换 `\` 为 `/` 后去掉开头 `./`，折叠重复分隔符，去重并按 Unicode 码点排序。路径匹配大小写敏感，不因为 Windows 而统一转小写。

拒绝绝对路径、Windows 盘符路径、UNC、空串、NUL/控制字符、任意 `..` 段。文件不存在是允许的：变更可能新增或删除文件；存在时也要检查解析后未逃出仓库。路径按目录段判断，`src/auth` 不匹配 `src/author`。

配置内 source 路径使用同一规范化与安全检查。文件系统中名称真的含反斜杠或控制字符的输入说明，在 v0.1 明确报错，不把它悄悄当作另一个路径。

### 5.3 读取约束

只接受 UTF-8；允许 UTF-8 BOM，移除首个 BOM 后解析。将 CRLF/CR 统一为 LF，不改写其他字符、不 `.strip()` 规则正文。行号基于原始物理行，以 1 开始，两端包含。原始字节 SHA-256 与规范化正文分开记录。

解码失败、权限不足、输入文件读取失败、输入根目录无效为致命错误。v0.1 不追踪符号链接或 Windows junction/reparse-point 目录：发现非排除目录中的此类入口时明确退出 2；说明文件本身是链接也退出 2。不得静默跳过并宣称扫描完整。必须有临时目录安全测试，不访问真实用户敏感路径。

相对引用同样不能沿链接越界。v0.1 对指向链接的本地引用采用“不支持安全验证”的 warning，不读取目标；显式 `..` 解析逃出仓库、绝对本地路径等报告 `REFERENCE_OUTSIDE_REPO`，不访问目标。

内存保护：默认最多 1,000 个说明文件、单文件最多 2 MiB、合计最多 16 MiB、配置最多 256 KiB。超过限制退出 2并说明限制，不截断文件。它们是实现资源上限，不是 Week 3 的性能样例规模。

扫描期间仓库发生并发修改不属于已保证的一致性快照；文档要求对冻结副本评估。保留实际读入文件哈希；不要声称跨进程、对抗性 TOCTOU 防护或全仓库 Git 快照隔离已经实现。

## 6. Markdown 与 frontmatter 解析规范

### 6.1 规则块切分

使用 CommonMark token 的源码行映射确定**文档顶层标题**边界。支持 ATX 标题与 Setext 标题；代码围栏、缩进代码、列表、引用块内部的 `#` 不能作为顶层规则边界。

块区间：一个顶层标题的开始行，到下一个顶层标题的前一行；不把整个父章节连同子章节重复复制。第一标题之前的非空内容是 `heading_path = []` 的前言块。全文无标题但非空时是一个 `[]` 块。

维护标题栈：遇到等级 h 时弹出等级 ≥ h 的项，再加入当前标题。例如：

```markdown
# Project rules
General requirements.
## Testing
Run tests before review.
## UI
Use the existing color palette.
```

得到三个不重叠块，路径依次为 `["Project rules"]`、`["Project rules", "Testing"]`、`["Project rules", "UI"]`。父标题块与子标题块分别保存各自原文。标题路径使用去掉标题定界符及两侧空白后的**原始标题内容**，保留大小写与内部 Markdown 标记；不做语义归一化。

原文必须来自规范化文本的行切片，不能由 token 重新渲染生成。所有正常块拼回后应与被解析的 body 相同，包括空白行；纯空白文件例外，不生成规则但保留文件记录。

### 6.2 `.instructions.md` frontmatter

官方格式以文件开头 YAML frontmatter 的 `applyTo` 描述路径，可用逗号分隔多个 glob。[T1] v0.1 只解释这个字段，不模拟宿主的全部选择行为。

```yaml
---
applyTo: "src/**/*.py,tests/**/*.py"
---
```

- 只认文件开头、独立一行的 `---` 开始及结束标记；先剥离这两条Markdown frontmatter定界行，仅将中间文本交给YAML解析器，支持一个YAML映射文档。不得把末尾定界行当第二个YAML文档加载。
- 使用基于 SafeLoader 的受限加载器；重复键、YAML anchor/alias、merge key、自定义 tag、多文档、嵌套集合或非字符串字段均不接受。不能使用不安全的 Loader。[T4]
- 只含有效字符串 `applyTo` 时，从 body 切块；frontmatter 原文和行号保存在文件元数据，body 原文的行号包含 frontmatter 偏移。
- 没有 frontmatter、缺少/空的 `applyTo`、未闭合/无效 YAML、未支持字段（如 `excludeAgent`）时，整份文件降级为一个 `heading_path=[]` 的 `needs_review` 块，完整保留原文。记录具体原因，不擅自忽略可能改变适用性的元数据。
- 有效 `applyTo` 中出现不支持的 glob 时，作用域为 unknown；body 可以正常切块，但全部受保护。
- `AGENTS.md` 不解释 YAML frontmatter；其内容按普通 Markdown 原文处理。

### 6.3 非局部 Markdown 结构

引用式链接定义可能出现在另一个章节；直接裁掉定义会破坏保留内容。v0.1 采用保守而非复杂依赖图：发现 CommonMark 引用式链接定义/使用时，该文件整体作为一个 `[]` 块，标为 `needs_review`，记录 `MARKDOWN_REFERENCE_STYLE_FALLBACK`。继续用完整文件解析出的链接检查存在性。

这是有意缩减能力，不是完整 Markdown 依赖分析。代码围栏内看似链接定义的文本不触发降级。无法可靠解析来源区间的结构也整文件保留并报告，不静默损失正文。降级后原先指向子标题的配置定位失败，按配置错误处理，不将其错误应用到整文件。

### 6.4 稳定规则 ID

`id` 使用以下对象的 canonical JSON（UTF-8、键排序、紧凑分隔符）的 SHA-256，取完整十六进制值：

```text
{source_path, start_line, end_line, text}
```

不使用 Python 内置 `hash()`、绝对路径、随机 UUID、处理顺序或仅标题。相同快照稳定；插入行或改正文导致 ID 改变是预期行为，不承诺跨版本身份不变。配置依靠 source+heading_path 定位，不绑定易变化的 ID。

## 7. 作用域与 glob 子集

### 7.1 AGENTS 规则

根 `AGENTS.md` 为 global。嵌套 `src/auth/AGENTS.md` 只关联 `src/auth/` 及其后代变更文件；全局与嵌套同时保留。**这是一种保守汇集语义，不声称完全复现 Copilot 或其他代理的优先级。**

### 7.2 glob 规则

模式相对仓库根目录，按完整文件路径匹配；逗号分隔的 `applyTo` 模式为 OR。去掉每个模式两侧空白，空模式视为 unknown。

| 语法 | v0.1 语义 |
| --- | --- |
| 普通字符、`/` | 字面匹配、目录分隔；大小写敏感。 |
| `*` | 一个路径段内的零个或多个字符，不跨 `/`。 |
| `?` | 一个路径段内恰好一个字符，不跨 `/`。 |
| 独立段 `**` | 零个或多个目录段；位于末尾时允许任意剩余路径。 |
| `[ab]`、`{a,b}`、`!`、extglob、反斜杠转义 | 不支持，返回 unknown，不当作未匹配。 |

必须测试：`**/*.py` 匹配根目录 `app.py` 和 `src/app.py`；`src/**/*.py` 同时匹配 `src/app.py` 与 `src/a/app.py`；`*.py` 不匹配 `src/app.py`；`src/*` 不匹配 `src/a/b.py`。

不要未经测试直接用 `fnmatch` 或 `Path.match` 代替这份语义。实现一个小的分段 matcher，或者选择并锁定现成库后证明其在支持子集上完全通过上述测试；优先不增加依赖。

作用域结果为 `matched | not_matched | unknown`。多个模式中任意模式语法未知时，整个模式集合为 unknown，即使另一个模式匹配，也保留复核标记；避免把未解释内容当作已验证。

### 7.3 空变更列表

全局 AGENTS 仍确定适用。其余依赖路径的说明统一为 unknown，并保守保留，包括 `applyTo="**"`。报告 `EMPTY_CHANGED_FILES`。不把缺少信息解释为无规则适用。

### 7.4 optional 的额外过滤

只对显式 optional 且来源作用域确定 matched 的块应用配置 `task_types` 和 `paths`。两者与原作用域是 AND；各自列表内部是 OR。

必选规则不得带任务/路径过滤配置。配置了过滤但没有 `optional=true` 是错误，不是“隐式 optional”。不确定标记优先于过滤：unknown 块即使任务类别不在列表，也必须保留。

即使来源是global，optional配置了paths而变更数组为空时，也不能用空集合判定不相关：候选资格为needs_review并保留。共用 `classify_candidate` 返回有效变更路径 `effective_files`；约束冲突比较使用这个经过optional路径过滤的集合，而不是仅来源作用域的 `matched_files`。global-global的确定重叠特判仅适用于双方都没有路径过滤的global规则。

## 8. 项目配置契约

默认配置相当于：`schema_version=1`、没有规则覆盖、全部适用内容必选。示例：

```toml
schema_version = 1

[[rules]]
source = "AGENTS.md"
heading_path = ["Project rules", "UI"]
optional = true
task_types = ["feature", "refactor"]
paths = ["src/ui/**"]
priority = 10

[[rules]]
source = "src/auth/AGENTS.md"
heading_path = ["Authentication", "Security"]
constraints = { "auth.password_storage" = "argon2id" }
```

顶层只接受 `schema_version` 和 `rules`。v0.1 不支持通过配置关闭必选保护、禁用诊断、额外读取任意文件或执行命令。

每条覆盖必须有 `source` 与字符串数组 `heading_path`；其余属性：`optional` 默认 false；`priority` 默认 0，范围 0–100 的整数；`task_types`、`paths` 不出现表示不过滤；出现时必须是非空字符串数组；`constraints` 为字符串键到非空字符串值的映射。不接受 bool 冒充整数，不接受未知字段或未定义任务枚举。

定位必须恰好匹配一个规则。零个匹配、重复标题造成多个匹配、重复配置同一块、source 不属于已发现输入、schema 版本不支持、非法模式，均退出 2。输入文件 frontmatter 的未知模式是可复核数据；用户配置的非法模式是配置错误，两者不能混淆。

未配置重复标题时，原文块可继续存在，靠行号和 ID 区分；不因为标题同名自动合并。`heading_path=[]` 明确表示前言块或唯一的无标题/降级全文块，不代表“整个文件全部子块”。

## 9. 规则状态与处理顺序

每个规则必须且只能有一个最终状态；被排除规则也写进报告。

| state | included | 触发条件 |
| --- | --- | --- |
| `included_required` | true | 确定适用，未显式 optional，且无需升级为人工复核。 |
| `included_optional` | true | 显式 optional、相关、确定适用，并在预算内被选择。 |
| `excluded_optional` | false | 确定适用的 optional 块因任务/配置路径不相关或预算不足排除。 |
| `out_of_scope` | false | 来源作用域确定不匹配；与“optional 不相关”区别开。 |
| `needs_review` | true | 解析/作用域不确定，或当前候选块有需人工处理的检查警告。 |

固定顺序：

1. 校验所有参数、路径、配置类型；发现并读取全部支持输入。
2. 解析原文与 frontmatter；精确绑定配置。致命错误立即结束，不发布产物。
3. 判定来源作用域。unknown 或解析降级先进入保护集合；确定不匹配记 out_of_scope。
4. 对剩余 optional 做显式任务/路径过滤。无关内容记 excluded_optional。
5. 对仍有资格进入 bundle 的规则执行引用与结构化检查；不检查已确定排除规则的正文，避免无关目录的问题阻塞当前任务。报告写明 `checks_scope="eligible_rules_before_budget"`。
6. 检查产生的 warning 使对应候选块升级为 needs_review；保护优先于预算。
7. 按预算选择剩余 optional；确定全部状态后统一渲染与发布。

排除原因至少区分 `source_scope_mismatch`、`optional_task_mismatch`、`optional_path_mismatch`、`optional_budget_exceeded`、`optional_skipped_required_overflow`。每条原因使用稳定机器码与简明解释。诊断由信息变为 warning 时，不可遗漏退出码更新。

## 10. 检查规则

### 10.1 本地引用

对候选规则的 CommonMark inline link、image、可解析的引用式链接进行检查；忽略代码块和行内代码中的伪链接，不扫描任意裸字符串来猜文件路径。链接位置允许定位到包含该链接的规则行区间，不伪造精确字符列。

| 引用类型 | 行为 |
| --- | --- |
| `docs/testing.md`、`../CONTRIBUTING.md#tests` | 相对**原说明文件所在目录**解析；去掉 fragment 和 query，对路径做一次 URL 解码，验证仓库内存在性。 |
| `#section`、空路径加 fragment | `ANCHOR_NOT_CHECKED` info；不验证锚点内容。 |
| `https://...`、`http://...` | `REMOTE_REFERENCE_UNCHECKED` info；不发网络请求。 |
| `mailto:` 等非本地 scheme | `NONLOCAL_REFERENCE_UNCHECKED` info；不执行、不跟随。 |
| 本地不存在 | `REFERENCE_MISSING` warning，关联来源规则，退出 1。 |
| 绝对本地路径、`file:`、解析后越界 | `REFERENCE_OUTSIDE_REPO` warning，不读取目标。 |
| 链接/目录无法安全检查或权限异常 | `REFERENCE_UNCHECKED` warning，不把无法验证写成缺失或正常。 |

正常存在的目录可视为存在，但记录 `target_kind=directory`。存在性不代表指向内容正确或新鲜。引用被保留为原文，不为输出目录重写链接；报告中的 resolved_target 是仓库相对路径。

### 10.2 结构化约束冲突

不从自然语言提取键值；只读取配置 `constraints`。例如两个候选块都约束 `test.runner`，值分别为 `pytest` 与 `unittest`。

只有**相同键、不同值、确定作用于同一个变更文件**时，产生 `STRUCTURED_CONFLICT` warning。两个没有路径过滤的 global 块也视为确定共同适用，即使变更数组为空。路径不相交、不同键或相同值不构成冲突。

考虑 optional 的显式任务/路径过滤：已经排除的块不参与冲突；对同一键值对无法确定作用域是否重叠时，报告 `CONSTRAINT_SCOPE_UNKNOWN`，而不是确定冲突。不要只比较 glob 字符串是否相等来判断重叠。

冲突双方保留原文与来源，升级为 needs_review，哪怕一方此前是 optional。诊断写出约束键、双方值、规则来源、对应配置位置和能证明重叠的变更路径。去重使用稳定的规则 ID 对排序；不为每个相同文件重复报一对冲突。

## 11. 预算算法与渲染

### 11.1 保留集合

保护集合 R = 所有确定适用的必选块 + 所有 needs_review 块。候选 O = 剩余确定适用且相关的 optional 块。先渲染 R 的完整 bundle 计量，包含固定包头。

- 当 `len(render_bundle(R)) > budget`：只输出 R，所有 O 标为 excluded_optional / optional_skipped_required_overflow；`overflow_bytes = bundle_bytes - budget`。
- 否则：O 按 `(-priority, source_path, start_line, id)` 排序。依次试放一个完整块，以**整个候选集合的最终渲染字节**为准；`<= budget` 则加入，否则标为预算排除并继续尝试后续更小块。
- 输出块最终按 `(source_path, start_line, id)` 排序，不按选择优先级呈现。
- 不进行背包最优求解或声称全局最优；这是确定性优先级贪心算法。
- budget=0 合法；固定包头也计入预算，所以空规则集合仍可能 overflow。

`render_bundle()` 是唯一大小真值。不能使用正文字符数相加、预估开销或事后裁剪。无 token 字段，无 `bytes/4` 换算。

### 11.2 固定 bundle 格式

采用可追溯的原文摘录包：每块正文放在自适应长度的 Markdown 代码围栏中，避免原文的标题、未闭合围栏或 HTML 影响后续来源边界。外层包装不改写内层原文。它是供人/代理读取的文本产物，不是已接入任何宿主的原生配置文件。

以下代码明确包装的逐字节格式；是实现契约示例，不是已经提交的产品代码。`rule.source` 的行号在规则级始终为正整数。

```python
import re

BUNDLE_HEADER = (
    "# ContextForge bundle\n\n"
    "Sources are repository-relative; raw rule excerpts follow.\n\n"
)


def render_bundle(rules):
    parts = [BUNDLE_HEADER]
    ordered = sorted(
        rules, key=lambda r: (r.source.path, r.source.start_line, r.id)
    )
    for rule in ordered:
        longest = max((len(m.group(0)) for m in re.finditer(r"`+", rule.text)), default=0)
        fence = "`" * max(3, longest + 1)
        source = rule.source
        parts.append(
            f"## Rule {rule.id}\n\n"
            f"Source: {source.path}:{source.start_line}-{source.end_line}\n\n"
            f"{fence}markdown\n"
        )
        parts.append(rule.text)
        if not rule.text.endswith("\n"):
            parts.append("\n")
        parts.append(f"{fence}\n\n")
    return "".join(parts).encode("utf-8")
```

外层围栏永远长于正文中的连续反引号；只在原文缺末尾换行时补一个LF。不要把格式说明占位词写进输出。最终产物始终UTF-8、LF、不含BOM。

正文不得为改善格式而 `.strip()`、改写链接、改标题、翻译、摘要或删代码。保护能力是保留文本，不保证下游模型遵守每条规则，也不是 prompt-injection 防火墙。

### 11.3 避免模块循环依赖

`render.py` 只依赖 models，不读取配置、时间或文件。selector 调用纯 `render_bundle(rules)` 来计量。report.py 根据已完成决策生成 JSON，不反过来决定 selector 的预算。

JSON 文件大小在控制台/评估日志单独记录，不放进 report 自身反复求固定点；报告只含准确的 bundle_bytes。

## 12. 数据模型与模块接口

字段和枚举以本文为唯一契约；实现可加私有帮助类型，不得各模块自行改名。`TaskType`、`ScopeStatus`、`RuleState`、`Severity` 采用 `str, Enum`，分别对应第4、7、9、12节的字符串值（例如 `TaskType.FIX.value == "fix"`）。内部集合优先不可变 tuple，序列化为 JSON 数组。

| 类型 | 必需字段 |
| --- | --- |
| `SourceRef` | `path: str`, `start_line: int`, `end_line: int`；文件级诊断可令两行均为 null，并写明 file 级。 |
| `TaskSpec` | `task_type: TaskType`, `changed_files: tuple[str,...]`, `budget: int`, `budget_unit="bytes"`。 |
| `Rule` | `id`, `source: SourceRef`, `heading_path`, `text`, `source_kind`, `scope_spec`, `parse_uncertain`。 |
| `RulePolicy` | `optional: bool`, `task_types`, `paths`, `priority: int`, `constraints`, `config_ref`。 |
| `ScopedRule` | `rule`, `policy`, `scope_status`, `matched_files`, `reason_codes`。 |
| `CandidateEligibility` | `kind`（required/optional/needs_review/excluded_optional/out_of_scope）, `effective_files`, `global_unfiltered: bool`, `reason_codes`。source作用域与optional过滤由同一函数汇总。 |
| `Diagnostic` | `code`, `severity: info|warning|error`, `message`, `source_refs`, `rule_ids`, `details`。 |
| `RuleDecision` | `rule`, `state`, `included`, `reason_codes`, `matched_files`, `priority`。 |
| `SelectionResult` | `decisions`, `included_rules`, `bundle_bytes: int`, `required_bundle_bytes: int`, `overflow_bytes: int`, `budget`, `budget_unit`, `meter_version`。 |
| `ReadResult` | `rules`, `files`（原始哈希、编码与 metadata）, `diagnostics`, `discovery_policy`。 |
| `Config` | 已通过 schema 校验的覆盖列表和配置输入哈希。 |
| `CheckResult` | `diagnostics`, `protected_rule_ids`（检查导致必须保留的 ID）。 |
| `CompileResult` | `task`, `read_result`, `config`, `scoped_rules`, `selection`, `diagnostics`, `bundle: bytes`, `report: bytes`, `exit_code`。 |

核心签名（`Path` 是 pathlib.Path）：

```text
load_config(root: Path, config_relpath: str | None) -> Config
read_rules(root: Path) -> ReadResult
bind_config(rules: tuple[Rule, ...], config: Config) -> dict[str, RulePolicy]
resolve_scope(rules: tuple[Rule, ...], task: TaskSpec,
              policies: dict[str, RulePolicy]) -> tuple[ScopedRule, ...]
classify_candidate(scoped_rule: ScopedRule, task: TaskSpec) -> CandidateEligibility
check_rules(scoped_rules: tuple[ScopedRule, ...], root: Path,
            task: TaskSpec) -> CheckResult
select_rules(scoped_rules: tuple[ScopedRule, ...], task: TaskSpec,
             checks: CheckResult) -> SelectionResult
render_bundle(rules: tuple[Rule, ...]) -> bytes
render_report(task: TaskSpec, read_result: ReadResult, config: Config,
              selection: SelectionResult,
              diagnostics: tuple[Diagnostic, ...]) -> bytes
compile_repository(root: Path, task: TaskSpec,
                   config_relpath: str | None = None) -> CompileResult
write_outputs(out_dir: Path, bundle: bytes, report: bytes) -> None
main(argv: list[str] | None = None) -> int
```

`check_rules` 和 selector 都调用 `scope.classify_candidate` 理解前置过滤，不能各写一套相反规则。policy 没有覆盖时也提供明确默认对象。

致命异常统一为 `ContextForgeError`（含 code、message、source_refs），只在 CLI 边界转换为退出 2。不能在每层 `except Exception: return []`；内部编程错误必须在测试中暴露。CLI 可以做最后的未预期错误兜底，但必须标为 INTERNAL_ERROR、退出 2且不发布产物，不能伪装正常。

## 13. report.json 输出契约

顶层字段固定如下；下例用自然语言类型说明，不是实际运行报告：

| 字段 | 内容 |
| --- | --- |
| `schema_version` | 整数 1。 |
| `tool` | `name="contextforge"`, `version="0.1.0"`, `parser_profile="commonmark-subset-v1"`, `meter_version="utf8-bytes-v1"`, `renderer_version="excerpt-v1"`。 |
| `status` | `overflow` 优先，其次有 warning 为 `needs_review`，否则 `ok`。 |
| `task` | 规范化后的 task_type、changed_files、budget、budget_unit；不含 root 绝对路径。 |
| `inputs` | 排序后的文件 source_path、raw_sha256、metadata；配置是否存在、其相对路径与哈希；discovery_policy。 |
| `budget` | `unit="bytes"`, `limit`, `bundle_bytes`, `required_bundle_bytes`, `overflow_bytes`, `within_budget`。 |
| `summary` | 五种规则状态的数量及 info/warning 数量；状态数之和等于规则总数。 |
| `checks_scope` | 固定 `eligible_rules_before_budget`。 |
| `rules` | 每条规则的 ID、source、heading_path、state、included、reason_codes、matched_files、priority、body_bytes；不需要重复全部正文。 |
| `diagnostics` | 每条诊断的稳定 code、severity、解释、source_refs、rule_ids、details。 |

所有来源路径仓库相对、POSIX 分隔符。无规则来源的全局诊断也必须有明确 target，例如 task/changed_files 或 discovery，而不是伪造某个文件行号。

序列化统一：`json.dumps(..., ensure_ascii=False, sort_keys=True, indent=2)` 加一个 LF，编码 UTF-8。rules 按来源排序；diagnostics 按 `(severity, code, 规范化source_refs, 规范化rule_ids)` 排序并稳定去重；mapping 和集合不能依赖哈希迭代顺序。source_refs先按 `(path, start_line or 0, end_line or 0)` 排序；rule_ids也先排序，避免null与整数直接比较。severity字符串排序是序列化次序，不代表业务严重度。

不写运行耗时、当前时间、主机名、用户目录、随机输出 ID。有效输入相同且工具/依赖锁版本相同，连续运行的两份产物必须分别字节一致。

## 14. 成对输出与错误发布

写出之前在内存得到完整 bundle 与 report，并核验：bundle 实际长度等于报告数值；included ID 集合与正文包装块一致；诊断与退出码一致。

1. 验证 out_dir 不存在、不覆盖输入；其已有父目录不能是符号链接或 junction，禁止并发写入同一输出路径。
2. 在 out_dir 的父目录创建临时兄弟目录，写入两份文件、flush 并关闭，验证内容和大小。
3. 确认目标仍不存在后，以同文件系统目录 rename 发布整个目录；不得先发布 bundle 再写 report。
4. 任一环节失败时，删除本次临时目录；只清理自己创建的路径，不删除已有用户文件。
5. v0.1 没有 `--force` 或覆盖模式；重复实验使用不同的新目标目录。进程崩溃留下的临时目录不能被认作有效结果。

平台的目录发布细节应在实测平台验证；不声称已解决并发竞争或断电持久性。工具禁止同一 out_dir 的并发运行。测试要模拟第二份文件写入失败，确认最终目录未发布。

## 15. 拟新增目录与职责

保留仓库已有文件和成员目录。除 README 的实际运行说明、必要 .gitignore 项目外，不改无关材料。

```text
pyproject.toml
requirements-dev.lock
src/
  README.md                       # 保留
  contextforge/
    __init__.py                   # 版本
    __main__.py                   # 模块入口
    models.py                     # 数据类、枚举
    errors.py                     # 有类型的致命错误
    paths.py                      # 规范化、边界与安全检查
    config.py                     # TOML 读取、绑定、校验
    readers.py                    # 发现、快照、Markdown/frontmatter
    scope.py                      # 作用域与支持子集 glob
    checks.py                     # 引用、结构化冲突
    render.py                     # 纯 bundle 渲染
    selector.py                   # 保护与 optional 预算
    report.py                     # JSON 构造与稳定序列化
    service.py                    # 流程串联
    output.py                     # 成对发布
    cli.py                        # argparse 与退出码
    py.typed
examples/
  login_demo/                     # 可展示、无密钥的小仓库
    AGENTS.md
    .contextforge.toml
    src/auth/AGENTS.md
    src/auth/login.py
    .github/instructions/tests.instructions.md
    docs/testing.md
    tests/test_login.py
  changed-files.example.json
tests/
  README.md                       # 保留，可补充运行方式
  test_config.py
  test_paths.py
  test_readers.py
  test_scope.py
  test_checks.py
  test_selector.py
  test_report.py
  test_cli.py
  test_security.py
  test_reproducibility.py
  fixtures/
evaluation/
  __init__.py
  run.py
  baselines.py
  cases.json
  labels.schema.json
  README.md
docs/
  engineering/                    # 本文和执行计划
  DEVELOPMENT_PROGRESS.md         # 真实执行进度，不是第二份周记录
  VALIDATION_REPORT.md            # 真实命令、结果与未验证项
```

不为这个规模建立多层 service/repository/manager 架构，不创建空插件目录。模块较小时保持直观函数；不得为了文件数量拆分一行包装层。

## 16. 示例仓库与人工演示

`examples/login_demo/AGENTS.md` 至少有：全局测试要求、显式 optional 的 UI 样式块。`src/auth/AGENTS.md` 有禁止明文密码和要求补登录测试的规则。`.github/instructions/tests.instructions.md` 使用 `applyTo: "src/auth/**/*.py,tests/**/*.py"`，有测试相关要求及正确的本地相对引用。

配置按真实标题路径把 UI 块设 optional，并限定 feature/refactor 与 `src/ui/**`。示例产品代码只是路径背景，不需要运行它。

依次演示：

1. `fix + src/auth/login.py + 足够预算`：全局与登录规则和适用 instructions 保留，UI optional 因任务不相关排除；无其他问题时退出 0。
2. 在**临时副本**把规则链接改为缺失文件：退出 1，定位到原说明文件，保留问题规则。
3. 预算改为 1 byte：退出 1，说明 overflow，全部必选/needs_review 正文仍存在。
4. 将 applyTo 改为不支持模式：退出 1，needs_review，不当作 out_of_scope。
5. 新建两个共同适用、约束键相同而值不同的块：报告双方来源，不自动解决。

演示脚本不得修改仓库内固定 fixture 后不恢复；使用 pytest tmp_path 或 tempfile 复制再修改。工具在断网条件下、未设置任何模型 Key 时仍完成演示。

## 17. 必需验收矩阵

表中是待实现测试要求，不是声称已经通过。测试名可以补充但不能删掉对应行为。

| ID | 测试输入/动作 | 必须观察到的行为 | 所属任务 |
| --- | --- | --- | --- |
| A01 | root AGENTS + 嵌套 AGENTS | 同时保留，行号正确，无覆盖 | T2/T3 |
| A02 | instructions 直接文件与子目录文件 | 两种均读取；frontmatter 行偏移正确 | T2 |
| A03 | 不相关嵌套目录 | out_of_scope + 来源和理由 | T3 |
| A04 | 标题前言、ATX、Setext、多级标题 | 切片不重叠，拼回等于规范化 body | T2 |
| A05 | fence/list/blockquote 内伪标题 | 不产生错误切块，不截断正文 | T2 |
| A06 | 中文路径、中文正文、LF/CRLF/BOM | 来源可核对，字节数不是字符数 | T1/T2 |
| A07 | 无标题、空文件、无输入文件 | 分别单块、零块记录、warning 退出 1 | T2/T7 |
| A08 | Markdown 引用式定义跨章节 | 整文件保留并提示降级 | T2/T5 |
| A09 | frontmatter 缺失/非法/未知字段 | needs_review，原文完整，不静默丢弃 | T2/T3 |
| A10 | YAML 重复键、tag、alias、merge | 不执行、不扩展；保守降级 | T2 |
| A11 | `**/*.py`、`src/**/*.py` 零层与多层 | 与规定 glob 语义一致 | T3 |
| A12 | 不支持 glob、混合有效/未知模式 | unknown，不是 not_matched | T3 |
| A13 | JSON [] 变更列表，包括global optional的paths过滤 | 全局保留，无法判断路径过滤的内容保守保留，warning | T3/T7 |
| A14 | 重复/混合分隔符路径、已删除路径 | 规范化去重；不存在不导致输入失败 | T1/T3 |
| A15 | optional 未显式标记 | 不因任务或预算删除 | T3/T6 |
| A16 | unknown + optional + task 不相关 | needs_review 且 included=true | T3/T6 |
| A17 | 重复标题被配置定位 | 退出 2，不错绑其他块 | T1/T2 |
| A18 | 配置非法类型/未知键/版本/未命中 | 退出 2，具体错误 | T1 |
| A19 | 配置过滤缺 optional=true | 退出 2，不隐式可选 | T1 |
| A20 | 正常相对引用与合法 `../` | 按来源目录解析，无对应误报 | T5 |
| A21 | 缺失链接、远程链接、锚点 | missing=warning；远程/锚点=info不联网 | T5 |
| A22 | 代码内伪链接、图片链接 | 伪链接忽略；图片正常检查 | T5 |
| A23 | 同键不同值且共同变更路径 | 双方来源、结构化冲突、都保留 | T5/T6 |
| A24 | 同值、不同键、明确不相交 | 不报告确定冲突 | T5 |
| A25 | 约束作用域未知 | 待确认而非确定冲突 | T5 |
| A26 | out_of_scope/optional不相关块有坏链接 | 不阻塞当前任务；报告检查范围 | T5 |
| A27 | 必选预算正好相等/少1/多1 | 等于可容纳；少1 overflow；原文不丢 | T6 |
| A28 | 包装开销导致超过预算 | 不按正文误判能容纳 | T6 |
| A29 | 高优先级 optional 太大、后面较小 | 前者排除，继续选择后者 | T6 |
| A30 | 必选已超预算 | 不追加 optional；排除原因明确 | T6 |
| A31 | 相同优先级/路径排序/稳定ID | 选择稳定，输出来源排序 | T6 |
| A32 | 预算0、负数、小数、未知单位 | 0合法且可能overflow，其余退出2 | T6/T7 |
| A33 | 原文含多重/未闭合反引号围栏 | 外层包装不被原文提前关闭 | T4 |
| A34 | 两份产物交叉核对 | included集合、bundle字节、计数一致 | T4/T6 |
| A35 | 同快照30次、不同新输出目录 | 两份产物分别逐字节一致 | T7/T8 |
| A36 | 不同 PYTHONHASHSEED | JSON和bundle均稳定 | T7 |
| A37 | 输入路径越界、说明文件链接、junction | 退出2，不读仓库外目标 | T1/T2/T7 |
| A38 | UTF-8解码/权限/资源限制失败 | 退出2，无假完整产物 | T2/T7 |
| A39 | 输入说明带写文件/安装依赖命令 | sentinel未生成，不执行命令 | T7 |
| A40 | 本地引用指向链接/越界路径 | warning且不访问越界内容 | T5/T7 |
| A41 | 第二份文件写入失败 | 最终目标目录不发布 | T4/T7 |
| A42 | 输出目录已存在/与输入冲突/链接父目录 | 退出2，不覆盖现有文件 | T4/T7 |
| A43 | build缺参数/help/version/未知参数 | 按CLI契约退出，不无故扫描 | T1/T7 |
| A44 | 三种基线、相同输入与计量器 | 同一包装/原文口径，不裁剪基线 | T8 |
| A45 | 指标分母为0、没有人工标签 | 输出null及原因，不编造0或100% | T8 |
| A46 | 性能运行 | 5次预热+30次测量，真实环境、p50/p95 | T8 |

Windows/Linux 都是验证目标。无法执行的平台必须列为未验证；没有符号链接权限时对应真实平台测试可以显式 skip 并说明原因，同时保留可运行的路径单元测试。不能把 skip 算成通过。

## 18. 基线、样例与评估

### 18.1 三种方法

- A `all`：同一发现/解析快照中的全部规则，不按路径、任务或 optional 裁剪。
- B `path`：只按来源作用域选择 matched/unknown；未知保守保留，不使用 optional任务相关性或预算过滤。
- C `contextforge`：本文完整算法。

三者共用解析、规则 ID、最终 bundle 包装、字节计量。A/B 超限如实记录；不截断以制造优势。B 的引用/冲突诊断质量指标为不适用，不能把没有检测能力写成没有错误。

### 18.2 案例与标签

建立至少 12 个固定的 `仓库快照 + TaskSpec + config` 案例，覆盖正常登录修复、根/嵌套、optional 无关、大/小预算、缺失引用、冲突、不相交约束、未知模式、空变更、中文/编码与 Markdown 降级；性能样例单独创建。

开发代理可以生成用于回归的程序预期标签，但必须标为 `synthetic_expected`。它们不能冒充两名成员独立标注。人工标签流程保留两个原始标签文件、分歧与裁决；没有完成时 `human_labels_status="not_collected"`，人类必要规则保留率和诊断精确率等指标输出 null。

区分 dev 与 holdout 案例。代理已见到并用来调试的 fixture 不能伪称盲测；最终 holdout 需在之后由成员独立准备、冻结快照和标签。评估脚本现在就应支持读取标签，但不预填人为认可。

### 18.3 指标口径

- 必要规则保留率：输出中的人工标注必要规则数 / 人工必要规则总数。零分母为 null/N/A。
- 无关正文占比：输出中人工标注无关规则的正文 bytes / 输出规则正文 bytes。不混入来源包装；空正文为 null。
- 大小：最终 bundle bytes；相对 A 的缩减率 `1-C/A`。A=0 为 null，允许负缩减率，不截成0。
- 诊断 precision/recall：以 `(code, 排序source_refs)` 与裁决标签匹配。无预测或无真实问题时分别记录计数与 null，不人为填1。
- 可复现：两份产物各自的 SHA-256 与30次一致性。
- 性能：冻结环境与 ≤100 说明文件、≤1 MiB 输入文本，预热5次再30次端到端测量，包含CLI启动、读取、编译、写出两份产物；输出日志移到测量循环外。

p50 用30个有序值中间两项均值；p95 用 nearest-rank 第 `ceil(0.95*30)=29` 项。目标 p95 ≤1秒来自待确认方案，不是硬编码结果或所有机器保证；未达到也如实保存结果，不删除较慢样本。时延/环境/日期保存在独立评估日志，不写回 bundle/report。

评估入口建议：

```bash
python -m evaluation.run --cases evaluation/cases.json --output .contextforge-output/eval-results
```

脚本为每次运行创建新的目标目录，捕获退出码；有效的 warning/overflow 运行可参与功能指标，致命失败单独记录且不能当作成功时延。性能测量使用预期退出0的固定大样例。

## 19. 完成定义与交接证据

v0.1 功能完成必须满足：两类文件、原文来源、保守选择、结构化检查、精确字节预算、CLI与退出码、失败不覆盖、完整矩阵测试、可复现示例，以及可运行的三方法评估脚本。12例与性能fixture真实存在且能运行。

人工双人标签、另一平台实测、教授批准、CI和实际助手效果属于单独状态；没有完成就明确列出，不因这些未知伪称功能测试失败，也不能把产品功能通过包装成全部课程要求已完成。

`docs/VALIDATION_REPORT.md` 必须包含：实际基础提交号、实际代码状态（含未提交修改）、Python/依赖版本、每条执行命令、退出码、通过/失败/skip数量、真实示例产物位置、性能是否达到、未测平台、已知限制。测过什么写什么。

代码变更沿原仓库分支和审核流程。若只授权本地开发，不自动创建远程 Issue/PR、不 push、不自合并；报告可提供 PR 描述草稿，链接不存在时写“尚未创建”。维护 `DEVELOPMENT_PROGRESS.md` 只记录技术任务，周记录仍由成员汇总到每周唯一文件。

## 20. 来源与追踪

### 仓库依据（读取于 2026-09-21）

- R1：README，main 快照中的“Current Status”“Team Workflow”。
- R2：`week3_zheng shitao/ContextForge_待确认落实方案.md`，全篇，特别是范围、处理规则、模块、验收与两个NFR。
- R3：PR #3，标题、状态及“合并不代表批准”的说明。
- R4：PR #4 当前正文与 review threads；仅用于掌握模块意向和历史评审问题，不把它当正式分工决定。
- R5：GITHUB-GUIDE.md，分支、PR、真实证据与周记录规则。
- R6：docs/topic-selection.md，离线评估边界与三种基线。

```text
R1 https://github.com/hardwork-xu/cs5351-team-project/blob/5b96a256a3e21c55a2ff5786b3d807204ea1a63d/README.md
R2 https://github.com/hardwork-xu/cs5351-team-project/blob/5b96a256a3e21c55a2ff5786b3d807204ea1a63d/week3_zheng%20shitao/ContextForge_%E5%BE%85%E7%A1%AE%E8%AE%A4%E8%90%BD%E5%AE%9E%E6%96%B9%E6%A1%88.md
R3 https://github.com/hardwork-xu/cs5351-team-project/pull/3
R4 https://github.com/hardwork-xu/cs5351-team-project/pull/4
R5 https://github.com/hardwork-xu/cs5351-team-project/blob/5b96a256a3e21c55a2ff5786b3d807204ea1a63d/GITHUB-GUIDE.md
R6 https://github.com/hardwork-xu/cs5351-team-project/blob/5b96a256a3e21c55a2ff5786b3d807204ea1a63d/docs/topic-selection.md
```

### 技术依据

T1 只支撑官方 frontmatter、applyTo 与目录组织的说明；本文 glob子集、父子同时保留、预算和降级策略是本产品定义，不宣称官方行为。T2 支撑源码行映射选择；T3 支撑标准库TOML；T4 支撑YAML安全加载。本文未依赖任何关于 开发工具 上下文长度、价格、API名称或编程效果的假定。

```text
T1 https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/add-custom-instructions/add-repository-instructions
T2 https://markdown-it-py.readthedocs.io/en/latest/api/markdown_it.token.html
T3 https://docs.python.org/3.11/library/tomllib.html
T4 https://pyyaml.org/wiki/PyYAMLDocumentation
```

**最后提醒：本文件中的命令、测试与评估是待实现/待运行的契约，不是运行证据。按下一份任务计划逐步执行，不扩张范围，也不以“测试应当通过”代替实际验证。**
