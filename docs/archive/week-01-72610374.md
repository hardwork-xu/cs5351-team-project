CS5351：Technical Debt Prioritizer 项目企划书

项目名称：Technical Debt Prioritizer（技术债务优先级分析工具）

项目类型：Software Engineering Tool

团队规模：6 人
在软件开发过程中，开发者经常会因为时间压力、需求变化或人员变动而采用临时性的实现方式，例如：

使用 TODO、FIXME、HACK 标记暂时未解决的问题；
保留复杂且难以维护的代码；
重复实现相似功能；
某些文件频繁修改，却一直没有进行重构；
已经出现过 bug 的模块仍然具有较高维护风险；
某些技术债长期存在，却没有明确的偿还计划。

这些问题并不意味着代码一定存在功能错误，但会不断增加未来开发和维护成本。

现有静态分析工具通常可以发现代码复杂度、代码异味、重复代码等问题，但**“发现问题”并不等于“知道应该先解决哪个问题”**。

例如：

File A：复杂度 25，最近修改过 2 次
File B：复杂度 15，过去一年修改 40 次，并且与多个 bug 修复有关

如果团队只有 4 个小时进行技术债偿还，仅根据复杂度排序，很可能会优先选择 File A。

因此，本项目希望解决的问题是：

如何综合代码质量指标与 Git 历史信息，为开发团队识别并排序最值得优先偿还的技术债务？

工具不试图自动完成重构，而是帮助开发者回答：

“现在有限的开发时间，最应该先处理哪一个技术债？”

2. 项目目标
本项目的核心目标不是重新开发一个完整的静态代码分析器，而是：

利用现有代码分析工具和 Git 仓库历史信息，对检测到的潜在技术债进行风险评估和优先级排序。
Git Repository
       ↓
代码分析
       ↓
技术债候选收集
       ↓
Git 历史分析
       ↓
风险特征计算
       ↓
Technical Debt Score
       ↓
Priority Ranking
       ↓
HTML / CLI Report

3. 最小版本与结构
3.1 项目范围

为了控制六人团队在 12 周内的工作量，第一版不追求支持所有编程语言和所有类型的技术债。

MVP 范围：

支持 Git repository；
首先支持 Python 项目；
使用一个成熟的静态分析工具获取代码质量指标；
分析 Git commit history；
识别有限类型的技术债；
计算 Technical Debt Score；
输出排序结果；
提供 CLI + 静态 HTML 报告。

第一版建议控制在：

1–3 个公开 GitHub repository；
100–500 个源代码文件；
10–50 个技术债候选；
3–5 类核心指标。

暂时不实现：

自动代码重构；
大语言模型代码生成；
全语言支持；
IDE 插件；
自动修改 Git repository；
自动决定是否应该偿还技术债。

4. 技术债评分模型
4.1 基础模型

项目第一版可以采用一个简单、可解释的加权评分：

$$ DebtScore = w_1C+ w_2A+ w_3F+ w_4B+ w_5D $$

其中：

\(C\)：Complexity，代码复杂度；
\(A\)：Age，技术债存在时间；
\(F\)：Change Frequency，修改频率；
\(B\)：Bug History，历史 bug 修复情况；
\(D\)：Debt Evidence，TODO/FIXME/重复代码等技术债证据。


5. 对应基础知识

Technical Debt	当前开发决策给未来维护带来的额外成本
Code Smell	可能提示维护问题的代码结构信号
Static Analysis	不执行程序，通过代码结构发现潜在问题
Cyclomatic Complexity	衡量代码控制流复杂程度
Git History	分析代码过去如何变化
Code Churn	一段时间内代码发生的修改量
Commit	Git 中记录一次代码变化
Diff	两个版本之间的代码差异
Blame	查看某段代码的历史修改信息
Weighted Score	将多个指标按照权重组合
Ranking	按风险或优先级对候选问题进行排序
Baseline	与 proposed method 进行比较的简单方法
Ablation	移除一个特征观察性能变化
Precision / Recall	衡量识别结果中的正确性与覆盖程度
