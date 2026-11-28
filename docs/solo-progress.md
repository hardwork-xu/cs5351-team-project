# solo-progress（72610903 / cloudwallker 个人续作进度）

本文件只记录真实完成状态，供跨会话续作使用；不包含本机私密信息。所有结论来自实际运行，未经运行的检查标注"未验证"。

## 工作目录与分支

- 本地工作目录：本机的仓库独立 checkout（路径不记录；材料目录不是 Git 仓库，也不作为工作目录）。
- 分支：`feature/cloudwallker-contextforge-followup`，起点为 PR #7 head `3e8fef826c84479495530218d3de77ab90e9375e`（PR #7 截至 2026-10-06 尚未合并，head 不在 `origin/main`）。
- 提交身份：`cloudwallker <130576116+cloudwallker@users.noreply.github.com>`，取自本仓库该账号既有提交使用的已验证 noreply 地址，仅设置在本仓库范围。

## 阶段一 Windows 复现基线并修复真实失败

状态：完成

被测提交或源文件哈希：`3e8fef826c84479495530218d3de77ab90e9375e` + 一处测试修复（`tests/test_remediation_r1.py`，见下）；运行时源清单哈希见证据目录 `source-manifest.json`。

本次改动文件：

- `contextforge/tests/test_remediation_r1.py`：`_make_link_dir` 中 `mklink` 子进程调用去掉 `text=True`。原因：中文 Windows 上 `cmd /c mklink` 输出 GBK 控制台文本，Astral 版 Python（UTF-8 模式默认开启）按 UTF-8 解码导致读取线程 `UnicodeDecodeError`，产生 2 个未处理线程异常警告（测试本身仍通过）。该函数只消费 `returncode` 与 `link.exists()`，按字节捕获即修复，全部区域设置下稳健。产品源码 `src/` 不生成子进程，无同类问题；其余 `subprocess` 调用（`tools/validate.py`、`evaluation/run.py` 等）或已带 `encoding="utf-8"`，或父子同为 `sys.executable` 编码一致，核实无需改动。

实际运行的命令与退出码：

- `py -V:Astral/CPython3.12.12 -m venv .venv` → 0（Python 3.12.12；本机无 `py -3.12` 别名，使用 Astral 管理的同版本解释器）
- `python -m pip install -r requirements-dev.lock` → 0（需经本机代理访问 PyPI；直连与镜像均 SSL 失败，属本机网络环境，不记为产品缺陷）
- `python -m pip install -e .` → 0
- `python -m pytest -q` → 0：**346 passed, 6 skipped, 0 warnings**（修复后）。6 个跳过均有原因：3 个 POSIX named-pipe fixture、2 个 POSIX symlink fixture、1 个 symlink 特权不足；与 macOS 历史记录（351+1）总数 352 一致。
- `python tools/validate.py --output .contextforge-output/windows-20261006-01` → 0：14 项检查全部通过（源导入、全量测试、依赖一致性、合成评估+NFR、选择器基准、10 个 CLI 演示、quickstart、verify、wheel/sdist 构建、干净环境安装与编译验证、verify）。

关键结果：

- NFR 1 性能合同（本机 Windows 11，AMD64，20 逻辑 CPU，Python 3.12.12）：p50 684.758 ms，**p95 722.018 ms ≤ 1000 ms 合同通过**，min 658.824 / max 755.932 ms。
- NFR 2 确定性：35 次调用（5 预热 + 30 正式）bundle 哈希唯一、report 哈希唯一。
- 源清单运行前后一致。

日志和结果路径：本地 `contextforge/.contextforge-output/windows-20261006-setup-01/`（install.log、pytest.log、validate.log）与 `contextforge/.contextforge-output/windows-20261006-01/`（summary.json、commands.json、source-manifest.json、evaluation/、demos/、dist/ 等）。该目录被 `.gitignore` 排除，保留在本机；如需归档为仓库证据另行提交清理后的摘录。

已确认的限制：

- 本结果为单台 Windows 11 桌面机结果，不代表其他平台；性能 p95 通过仅对该测量环境有效。
- 合成评估基线数字（bundle 字节）与历史 macOS 运行可能有差异，以当前运行输出为准。

## 阶段二 跨平台 CI workflow

状态：配置完成，运行未验证（等待用户授权推送后才能获得真实运行链接）

本次改动文件：新增 `.github/workflows/contextforge.yml`（改编自 `contextforge/ci/verify.yml.example`，模板保留未动）。

设计要点：

- `tests` job：沿用模板的 Python 3.11/3.12/3.13 版本矩阵（ubuntu），pytest + wheel 构建。
- `compat` job：ubuntu/windows/macos 三平台 × Python 3.12，bash shell 统一，默认工作目录 `contextforge`；每平台执行 pytest、不带 `--performance` 的合成评估（已本地验证退出 0：`--performance` 为可选参数）、wheel 构建、干净 venv 安装 wheel 并运行 build/verify 演示（干净环境导入的是安装的 wheel，非源码树）。
- 功能与性能分离：CI 不断言 p95 合同；完整 NFR 验收只在预先记录的参考环境运行（阶段一已在参考 Windows 机完成，p95 722.018 ms 通过），此决定写入 workflow 头部注释。无 `continue-on-error`。
- artifact：`if: always()` 上传 `contextforge/.contextforge-output/`（`include-hidden-files: true`，路径含 `contextforge/` 前缀）；`if: failure()` 另存 pytest 临时目录。触发 paths 覆盖 `contextforge/**`（含代码、测试、依赖 lock）与 workflow 文件自身。权限 `contents: read`，无 secret。

实际运行的命令与退出码：

- 无性能合成评估本地预检：`python -m evaluation.run --cases evaluation/cases.json --output .contextforge-output/ci-eval-noperf-check-01` → 0（18 例）。
- YAML 结构检查（PyYAML 解析 + job/step 断言）→ 通过。
- `actionlint .github/workflows/contextforge.yml`（v1.7.12）→ 退出 0，无发现。

已确认的限制：三平台真实运行未发生（推送需用户授权）；`actionlint` 的 shellcheck 集成在本机不可用，bash 块仅经 actionlint 内建解析。

## 阶段三 冻结真实案例并运行评估

状态：完成（真实案例 12/12 断言通过；合成评估此前已随 validate.py 通过）

本次改动文件：

- 新增 `contextforge/evaluation/real_cases/real_cases.cases.json`（12 案例内嵌逐字快照内容）
- 新增 `contextforge/evaluation/real_cases/provenance.json`（仓库 URL、完整 commit SHA、每文件 SHA-256、每案例源 commit 及真实变更路径清单）
- 新增 `contextforge/evaluation/real_cases/SOURCES.md`（筛选记录、快照保真说明、任务出处、复跑命令、结果读法）
- 新增 `contextforge/tools/build_real_cases.py`（一次性构建器：从抓取缓存生成案例，changed_files 必须在源 commit 真实清单中，否则拒绝；现有框架可直接消费内嵌 files 格式，无需适配层改动）

案例来源（2026-10-06 钉住）：vercel/next.js `b22e5a29`（MIT）、jaegertracing/jaeger `e4fd10c9`（Apache-2.0）、astral-sh/uv `d9598746`（Apache-2.0）；每仓库 4 案例，任务与变更路径取自各仓库真实 commit（fix/feature/refactor/docs/test 各有覆盖）。筛选记录含排除原因（如 zed 许可证 NOASSERTION、deno/pip 等无受支持指令文件、rust 树截断仅记录）。jaeger 的 `.github/copilot-instructions.md` 为不受支持格式，如实记录而非改造。

实际运行的命令与退出码：

- `python -m evaluation.run --cases evaluation/real_cases/real_cases.cases.json --output .contextforge-output/real-eval-20261006-01` → 0；12/12 案例断言通过（failure_count 0），人工标签指标保持 null（not_collected）。
- 干跑两轮（real-dry-01 等）与逐案例 CLI 物化核验，用于冻结 included_sources 与 bundle 字符串断言（断言字符串唯一性已程序化验证）。

关键结果（固定预算 65536 字节，全部 ok）：

- 三方法字节合计：contextforge 186,870 = baseline_path 186,870 < baseline_all 216,004（对冻结输入约 13.5% 冗余来自超出源作用域的说明文件）。
- 无显式可选策略时 contextforge 与 baseline_path 相同——符合设计，已在 SOURCES.md 说明；jg03（命中嵌套作用域）与 uv 系（仅根文件）三方法一致。
- 字节结论不外推 token、费用或 AI 编程成功率。

日志和结果路径：本地 `contextforge/.contextforge-output/real-eval-20261006-01/`（metrics.json、assertions.json）及干跑目录；被 gitignore 排除，复跑命令见 SOURCES.md。

已确认的限制：案例为真实 commit 派生的设计输入，非观察到的真实用户工作负载；单轮单机运行；无人工相关性标签。

下一步：阶段四，文档同步（README/VALIDATION/TECHNICAL_REPORT/DEMO/COURSE_PROGRESS/PROVENANCE 与根 README、src/tests README）与三类演示（正常/overflow/mismatch）复跑。

## 阶段四 文档同步与三类演示

状态：完成（离线查看页未改动，未重新做浏览器检查，如实标注）

本次改动文件：

- `contextforge/docs/VALIDATION.md`：追加"Follow-up delivery — Windows validation and real-repository cases (2026-10-06)"一节（Windows 14/14、p95 722.018 ms、346+6 跳过原因、mklink 测试修复、真实案例结果、CI 未运行声明、三类演示退出码、查看页未重测说明）；macOS 历史记录原文未动。
- `contextforge/docs/TECHNICAL_REPORT.md`：新增第 7 节 Follow-up delivery（继承 vs 新增、AI 协助方式、各结果注明环境）；原 1–6 节未动。
- `contextforge/docs/DEMO.md`：新增第 5 节 mismatch 演示（独立副本篡改、预期 exit 2、原证据不受影响）；原章节号顺序调整（原 5/6 节顺延为 6/7），演示词未改。
- `contextforge/docs/COURSE_PROGRESS.md`：追加 Follow-up status 一节（已完成项、仍需真人事项、"真实仓库案例≠观察到的用户研究"的定性）。
- `contextforge/docs/PROVENANCE.md`：追加 Follow-up changes 一节（4 项改动、署名规则不变）。
- `contextforge/README.md`：Verify 节加入真实案例命令、两个已记录环境、CI workflow 存在但未运行的声明。
- 根 `README.md`：当前进度追加 2026-10-06 中英文条目（唯一活跃代码入口、双平台验收、真实案例、CI 未运行）。
- `src/README.md`、`tests/README.md`：指向 `contextforge/` 活跃入口并给出最新运行数字。
- `docs/weekly/week-04.md`：追加 2026-10-06 补充记录，未改动原文，未将 9/22 组会标记为已召开。
- 个人任务追踪表即本文件（`docs/solo-progress.md`）；个人进度图可随时由本表生成，本轮未生成图表文件。

实际运行的命令与退出码（演示，日志 `contextforge/.contextforge-output/windows-20261006-setup-01/demos.log`）：

- 正常：`build --budget 4096` → 0；`verify` → 0（`compilation_status: ok`，1234 字节）。
- overflow：`build --budget 1` → 1（有意）；两份产物完整写出，必需内容 1234 字节全保留；`verify` → 0 且如实显示 `compilation_status: overflow`。
- mismatch：`bundle.md` 独立副本做等长替换后 `verify` → 2（`ARTIFACT_MISMATCH: bundle SHA-256 does not match report`）；原配对复验仍 → 0。注：首次尝试因查找字符串不在 bundle 中未生效（ValueError），已作废并重做，重做脚本内先断言副本哈希改变。

已确认的限制：离线查看页本轮零改动，历史 browser-checks.json 仍描述当时版本，本轮未重跑浏览器检查；`docs/`（根）下新增 solo-progress.md 属计划规定的进度文件，不改动任何成员历史材料。

下一步：阶段五，提交材料准备（改动清单、隐私/秘密检查、身份核对、PR 材料、人工事项清单）。

## 阶段五 提交准备与 week6 修复（2026-10-07）

贡献标注：**72610903 week6**（72610903 / `cloudwallker`）。
用户已明确授权修复并推送；个人分支以 PR #7 的固定 head 为基线。

GLM 最初实施产生五个未推送个人提交：`703fba7`、`3d6ad9e`、`2cfd798`、
`a66c73e`、`6019dec`。审查发现早期提交仍含本机路径；仅删除最终文件不足以
清理历史。因此保留本地备份，将这五个未推送提交与本轮修复整理为一个干净的
week6 个人提交，远端已有历史及原成员提交保持不变。备份分支不推送。

本轮实际修复：

- 添加固定提交的 Next.js MIT、Jaeger Apache-2.0/NOTICE、uv Apache-2.0
  原文与来源哈希，见 `contextforge/evaluation/real_cases/third_party/`。
- 构建器用同一原始字节生成嵌入文本、SHA-256 和长度；核对固定来源清单，
  拒绝换行转换、内容变化、pin 或任务记录漂移。
- 十二案例增加所有非预期指令来源的排除断言，补充八项回归测试。
- 三系统 Python 3.12 的 CI 加入真实案例评估；版本矩阵仍为 Ubuntu
  Python 3.11–3.13，合计六个 jobs。
- 当前 README 与个人 week6 记录使用最新状态，并明确原 Week 4 文字属于历史快照。

实际验证（2026-10-07，Windows / Python 3.12.12）：

- 回归测试修复前：7 failed / 1 passed；修复后：8 passed。
- `python -m pytest -q --basetemp=.contextforge-output/pytest-tmp-real-cases-suite
  -o cache_dir=.contextforge-output/pytest-cache-real-cases --tb=short`
  → 0：**354 passed / 6 skipped / 0 warnings**，20.10 秒；跳过原因与阶段一一致。
- `python -m evaluation.run --cases evaluation/real_cases/real_cases.cases.json
  --output .contextforge-output/real-eval-remediation-20261007-01`
  → 0：**12 cases / failure_count 0**；ContextForge = baseline_path = 186,870，
  baseline_all = 216,004；人工标签仍为 `not_collected`。
- 冻结源字符串、十六个来源文件哈希与任务输入不变，`provenance.json` 无差异。
- 修改后的 workflow 经 actionlint 检查 → 0；`git diff --check` → 0。
- 本轮不把 2026-10-06 的 14/14 验收及 p95 722.018 ms 作为重新测量；
  核心 `src/` 未改动，历史证据保留在阶段一。

提交身份：已通过 GitHub 既有提交归属及本次已认证账户核对，账号为
`cloudwallker`（ID 130576116），作者和提交者使用
`cloudwallker <130576116+cloudwallker@users.noreply.github.com>`，仅配置本仓库。
上游虚构 DCO 示例及依法保留的上游版权信息保留，原始执行日志与本机缓存不提交。

推送前检查候选文件、实际 index 和整理后的待推提交，固定 SHA 推送到个人分支。
PR #7 未合并期间，续作 PR 以 PR #7 的开发分支为目标；
PR 标题和说明标注“72610903 week6”，等待真实组员审核后决定合并。

仍未验证/待人工事项：

- GitHub 三平台 CI 的实际结果以 Actions 运行记录为准，本地静态检查不代替实跑。
- PR #7 与续作 PR 的真实人工 review 和批准。
- 9 月 22 日及本周组会记录、团队燃尽数据、三个真实冲刺、双人独立标注、
  教授对范围的确认、最终 10,000 词报告与个人反思。

## 发布与 CI 实跑记录（2026-10-07）

- 修复代码提交：`2722e5c8cb7e7a1db812f616362555cf45cb3b9d`，
  提交说明标注“72610903 week6”，已推送个人分支。
- 已创建 [PR #8](https://github.com/hardwork-xu/cs5351-team-project/pull/8)，
  标题及说明均标注“72610903 week6”，base 为 PR #7 分支；未自行合并。
- 远端 SHA 与扫描提交一致；GitHub 返回作者和提交者均归属 `cloudwallker`。
- [GitHub CI 实跑](https://github.com/hardwork-xu/cs5351-team-project/actions/runs/37505404589) **六个 jobs 全部 success**：三系统 Python 3.12
  执行全套测试、合成评估、十二个真实案例、wheel 安装及 build/verify；
  Ubuntu Python 3.11–3.13 执行测试和构建。此前“运行未验证”描述的是发布前状态。
- 当前三层完整树扫描对原有旧计划和截图仍报告过程/图像复核项；逐项比较证明
  全部与远端基线完全相同。原报告保留，不改写为 pass；本次二十六个新增或
  改动文件的候选、index、commit 对象均通过检查，全树 Gitleaks 无秘密告警。
- 本节及 README 的 CI 结果以单独文档提交追加；五个旧本地提交仍只在本机备份。
- 仓库简介中英文建议已放入 PR，当前 write 权限无法代替管理员设置 About。
