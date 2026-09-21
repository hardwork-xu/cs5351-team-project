Week 3 个人工作成果：开发环境冲突方向分析与选题讨论

- 提交人：Chang Ming
- 周次：Week 3
- 工作性质：个人选题分析与组内讨论准备
- 当前状态：讨论阶段，以下内容不代表小组最终选题
1. 本周工作
这周我的工作还是围绕项目选题和可行性分析展开。
前两周我主要考虑过两个方向，一个是针对代码变更和 Code Review 的 RepoGuard，另一个是针对开发环境和依赖冲突的 EnvGuard。这周在继续讨论项目的时候，我主要重新考虑了一个问题：我们最后做的工具到底解决开发者哪一个具体的问题，以及这个问题能不能在课程周期内真正做出来并进行测试，而不是最后只有一个比较大的概念。
因此，我把之前提出的 EnvGuard 进一步整理了一下，同时结合组内目前讨论的 ContextForge 方向进行了比较。
2. 我关注到的开发问题
我在自己配置 Python 和 AI 项目环境的时候遇到过一个比较明显的问题：不同项目经常依赖不同版本的 Python、PyTorch、NumPy 或其他 Package。一个项目能够运行的环境，换到另一个项目以后不一定还能直接使用。
例如：
Project A
Python 3.10
PyTorch 2.1
CUDA 11.8

Project B
Python 3.12
Different PyTorch Version
Different Dependencies

如果两个项目之间存在版本冲突，开发者通常需要重新创建虚拟环境、安装依赖或者自己查找报错原因。尤其是第一次运行 GitHub 上的项目时，经常不是代码本身有问题，而是本地环境和原项目环境不一致。
因此我认为，这个问题本身可以作为一个 Software Engineering Tool 的切入点。
3. EnvGuard 的进一步想法
我暂时把这个方向叫做 **EnvGuard**。
它不是重新开发一个 Conda 或 Docker，而是在已有环境管理工具之前增加一层自动检测和分析。
目前设想的基本过程是：
读取项目
   ↓
识别环境配置
   ↓
读取 Python / Package / PyTorch / CUDA 等版本
   ↓
和当前机器环境进行比较
   ↓
发现潜在冲突
   ↓
给出冲突原因和修改建议
   ↓
生成新的环境配置
   ↓
验证环境是否能够正常运行

例如用户 Clone 一个新的 Python 项目以后，可以执行：
envguard check
工具读取 `requirements.txt`、`environment.yml`、`pyproject.toml` 等配置文件，然后将项目要求与当前开发环境进行比较。
可能的输出形式：
Environment Check
Python: 3.12
Required: >=3.10,<3.12
Status: Conflict
PyTorch: 2.4
Required: 2.1
Status: Conflict
CUDA: 12.4
Recommended: 11.8
Status: Compatibility Risk
我认为比较重要的一点是，工具不能只告诉用户“有冲突”，还应该尽量告诉用户冲突来自哪里。例如：
torch 2.1 requires numpy < 2.0
current environment has numpy 2.1
这样它才真正能够减少开发者排查环境问题的时间。
4. 对项目范围的重新考虑
这周讨论以后，我认为如果真的选择 EnvGuard，范围必须继续缩小。第一版不应该尝试解决所有开发语言和所有操作系统的问题。
比较现实的 MVP 可以只考虑：

- Python 项目；
- `requirements.txt`；
- `pyproject.toml`；
- Conda `environment.yml`；
- Python Package 版本冲突；
- PyTorch / CUDA 兼容性检查；
- 当前环境和项目要求之间的差异。

第一版也不需要真的做到“自动修复所有环境”。
我认为比较合理的思路是：

Detection First, Automatic Fix Later.
也就是先把“环境检测 → 冲突定位 → 原因解释”做好。如果时间允许，再加入“环境配置生成 → 自动创建隔离环境”。
这样项目范围更容易控制。

5. 如何验证这个工具有没有作用
这周我也开始考虑这个项目最后应该怎么评价。
如果只是展示工具能够发现 dependency conflict，证据还不够。比较合理的方法是准备一组存在环境问题的 Python 项目或者人工构造案例，然后比较两种情况：
### Baseline
开发者直接根据错误信息和项目配置文件手动解决。
### EnvGuard
使用工具先检测环境，再根据检测结果处理问题。
可以记录：
- 是否正确发现冲突；
- 冲突定位是否正确；
- 环境问题解决时间；
- 人工尝试安装依赖的次数；
- 最终项目是否能够成功运行；
- 是否出现误报。
这样最后可以回答一个比较具体的问题：
EnvGuard 是否能够减少开发者定位 Python 项目环境问题所需要的时间？
这个问题比“我们的工具能不能自动配置环境”更容易测试。
6. 与当前 ContextForge 方向的讨论
目前组内也在进一步讨论 ContextForge。
从目前组内方案来看，ContextForge 主要针对使用 AI 编程助手时，仓库中存在多份规则和项目说明的问题，根据具体任务和修改文件整理需要提供给 Agent 的 Context，同时保留规则来源和选择理由。
从我的理解来看，这两个方向解决的问题不一样：
| 方向 | 主要问题 |
| --- | --- |
| ContextForge | AI Coding Agent 应该读取哪些项目规则 |
| EnvGuard | 当前机器环境能不能正确运行这个项目 |
ContextForge 更接近现在 AI Coding / Agent 的开发流程，EnvGuard 更接近开发环境管理和项目复现问题。
我认为两者都符合“为开发者提供工具”的方向，所以目前我的工作不是直接决定哪一个更好，而是把 EnvGuard 的问题、范围和验证方法进一步整理出来，作为组内讨论最终选题时的一个参考。
7. 本周个人成果
这周我完成的主要工作包括：
1. 继续整理前两周提出的 EnvGuard 方向；
2. 把原本比较大的“一键配置环境”想法缩小为“环境检测和冲突定位”；
3. 初步确定 Python / AI 项目作为目标场景；
4. 梳理 `requirements.txt`、`pyproject.toml`、Conda 等可能需要处理的环境信息；
5. 初步考虑 Python Package、PyTorch 和 CUDA 等版本冲突；
6. 设计从环境读取、冲突检测到结果解释的基本流程；
7. 开始考虑项目的 Baseline 和评价指标；
8. 将 EnvGuard 和组内当前讨论的 ContextForge 进行了初步比较。
本周主要还是选题和需求分析，没有把以上内容写成已经完成的产品功能，也没有进行性能测试。
8. 目前的阶段性结论
经过这周整理，我认为 EnvGuard 如果继续推进，重点不应该是“一键安装所有环境”，因为这个目标太大，而且已经存在 Conda、Docker 等成熟工具。
真正值得继续讨论的问题应该是：
能不能在开发者真正开始修改环境之前，自动发现当前项目和本地环境之间的问题，并把冲突原因解释清楚。
这样 EnvGuard 才有比较明确的边界。
对于组内目前的 ContextForge 方向，也需要继续确认它和现有 AI Coding 工具已有 Context / Instruction 功能之间的区别，避免最后做出的功能和已有工具高度重合。
因此我认为下一步最重要的不是马上开始写大量代码，而是先把两个方向各自最核心的问题和已有工具能力确认清楚。
9. 下一步
下一步准备根据组会和老师的反馈确定最终项目。
如果继续 EnvGuard，我准备进一步：
- 查找现有环境管理和依赖冲突检测工具；
- 确认已有工具能够做到什么；
- 找几个真实 Python 项目作为测试案例；
- 建立最小的 dependency conflict 示例；
- 确定 MVP 输入和输出；
- 再决定是否进入正式开发。
如果小组最终选择 ContextForge，则根据最终分工，把这周形成的问题边界、Baseline 和评价方法转移到正式项目中，不再单独推进 EnvGuard。
