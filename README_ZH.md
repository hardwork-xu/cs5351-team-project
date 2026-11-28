# ContextForge

为编程助手整理任务相关指令的本地工具。

**根据任务类型、修改路径和字节预算，保留必需及不确定的规则，生成可追溯的指令包和解释报告。编译过程无需模型 API。**

[English](README.md) | 中文

![离线查看器的真实演示结果](docs/final/viewer.png)

使用合成登录案例运行后的真实界面。

## 运行

需要 Python 3.11 或以上。在仓库根目录执行：

```powershell
cd contextforge
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e ".[dev]"
.venv\Scripts\python.exe -m contextforge build --repo examples/login_demo --task fix --changed src/auth/login.py --budget 4096 --out-dir .contextforge-output/demo
.venv\Scripts\python.exe -m contextforge verify --report .contextforge-output/demo/report.json --bundle .contextforge-output/demo/bundle.md
```

macOS/Linux 使用 `.venv/bin/python`。输出目录必须是新目录；再次运行换一个目录名。用浏览器打开 [离线查看器](contextforge/tools/report_viewer/index.html)，选择生成的 `report.json` 和 `bundle.md`。

```mermaid
flowchart LR
  A[项目指令和显式配置] --> B[解析与路径适用性检查]
  T[任务和修改路径] --> B
  B --> C[保护必需及不确定内容]
  C --> D[按字节预算选择可选规则]
  D --> E[bundle.md 与 report.json]
  E --> F[只读校验与离线查看器]
```

预算单位为 UTF-8 字节，包含输出包装文字。必需内容超预算时保留内容并返回 `overflow`。构建退出码：0 正常，1 需要检查或预算溢出，2 参数或输入错误。哈希校验说明两个产物一致，不证明作者身份或规则语义正确。

## 课程交付入口

- [英文技术报告](docs/final/REPORT.md)、[PDF](docs/final/REPORT.pdf)、[离线展示](docs/final/PRESENTATION.html)、[七分钟讲稿](docs/final/PRESENTATION.md)
- [真实命令演示视频说明及证据](docs/final/DEMO_VIDEO.md)
- [中文提交说明](docs/final/SUBMISSION_ZH.md)、[真实团队材料清单](docs/final/TEAM_INPUTS.md)
- [本轮验证](contextforge/docs/FINAL_VALIDATION.md)、[历史验证](contextforge/docs/VALIDATION.md)
- [源码包生成与验收](docs/SUBMISSION.md)
- [人工评审表及汇总工具](contextforge/evaluation/human_review/README.md)

人工评审表没有预填答案。两位评审应独立填写，再用工具检查完整性并汇总分歧。有分歧时不会生成假定共识。真实组会、三个冲刺的团队数据、贡献比例和个人反思需要成员确认；技术材料不能替代这些课程要求。

本轮 **442 项测试通过，15 项完整验收中 14 项通过**。性能均值为 897.578 ms，但 p95 为 **1126.808 ms**，尚未达到原定 1000 ms。报告保留全部原始样本和这一限制。

## 测试

参见[双语测试指南](tests/README.md)，了解 GitHub Actions 的验证范围及如何复现本地性能验收。

在 `contextforge/` 运行：

```bash
python -m pytest -q
python -m evaluation.run --cases evaluation/cases.json --output .contextforge-output/synthetic
python -m evaluation.run --cases evaluation/real_cases/real_cases.cases.json --output .contextforge-output/real
python tools/validate.py --output .contextforge-output/acceptance
python tools/package_submission.py --output .contextforge-output/submission
```

完整验收包含包构建与干净环境安装，需要下载依赖。基准测量必须连同机器和环境说明解释；不能将字节减少直接解释为 token 节省或代码质量提高。

## 团队与来源

成员：72610767、72610903、72610270、72610374、72610560、72610640。`contextforge/` 是唯一活跃代码入口，继承 `week4_初版方案/` 原型；见 [来源说明](contextforge/docs/PROVENANCE.md)。本轮由 72610903 / `cloudwallker` 使用 AI 辅助整理与实现，不代替其他组员署名，也不替他们声称完成新工作。

项目未授予新的开源许可证。第三方案例保留各自的 [许可证及来源](contextforge/evaluation/real_cases/third_party/README.md)。[组员指南](GITHUB-GUIDE.md) 要求通过 PR 人工审核后合并。[个人材料](docs/members/) 和 [周记录](docs/weekly/) 保留实际历史。
