# ContextForge 查看页前端验收报告（R6 / F01–F10）

日期：2026-09-21　执行位置：本机 Windows 11（10.0.26200，x64）
被验收对象：`tools/report_viewer/index.html`（单文件离线页，无第三方依赖）
执行脚本：`tools/report_viewer/browser_acceptance.py`（Chrome DevTools Protocol，仅标准库）
证据：`docs/screenshots/viewer/evidence.json`、`docs/screenshots/viewer/edge-evidence.json`、
同目录 17 张 PNG（Chrome）+ 17 张 `edge-` 前缀 PNG（Edge）

## 1. 实测浏览器环境

| 项 | Chrome 运行 | Edge 运行 |
| --- | --- | --- |
| 产品串 | `Chrome/153.0.8010.50` | `Edg/153.0.4234.48` |
| 可执行文件 | `C:\Program Files\Google\Chrome\Application\chrome.exe` | `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe` |
| V8 | `15.3.76.12` | `15.3.12.7` |
| DevTools 协议 | `1.3` | `1.3` |
| 模式 | headless（`--headless=new`），独立临时 `--user-data-dir`，随机空闲端口 | 同左 |
| 视口 | 1280×900（另跑 390×780） | 同左 |
| 结果 | **13 项断言全通过，脚本退出码 0** | **13 项断言全通过，脚本退出码 0** |

页面通过 `file:///F:/cs5351/tools/report_viewer/index.html` 打开；输入文件由
`DOM.setFileInputFiles` 交给浏览器自己读取，点击与按键通过
`Input.dispatchMouseEvent` / `Input.dispatchKeyEvent` 真实派发。

## 2. 输入数据来源（全部为真实产物或明确标注的合成副本）

* CLI 真实产物：`.contextforge-output/viewer-demo-r6b/results/<场景>/`（由
  `tools/report_viewer/generate_examples.py` 真实调用 `python -m contextforge build` 产生，
  命令、退出码与 SHA-256 记录在同目录 `runs.json`）。
* 预算 0 的真实产物：`.contextforge-output/viewer-ui-negatives/results/budget0/`（CLI `--budget 0`，退出码 1）。
* 合成 UI 输入：`.contextforge-output/viewer-ui-negatives/ui/01..07`（从 `01_login_ok` 复制后各改一处，
  生成器为受版本管理的 `tools/report_viewer/make_ui_negatives.py`）。这些**不是** CLI 输出，
  只用于测试页面的输入校验与注入防护。

## 3. 逐步结果（两个浏览器结果一致；下表为 evidence.json 中的断言）

| 步骤 | 操作 | 断言（observed 见 evidence.json） | Chrome | Edge |
| --- | --- | --- | --- | --- |
| F01 | 打开页面；不选文件点「加载并显示」；只选 `report.json` 再点 | 页面可打开；无文件时报错且不显示结果（`尚未选择文件` 恰好 2 条）；只缺一个文件时只点名 1 条且错误框可见；未显示虚构结果（0 行）；实际文件名可见；截图 | 通过 | 通过 |
| F02 | 导入 `01_login_ok` | 状态 `ok`；来源与行号可见（`src/auth/AGENTS.md | 2-3`）；可选 UI 规则显示 `excluded_optional`；report 记录字节与所选文件原始字节一致且无警告；无错误提示 | 通过 | 通过 |
| F03 | 导入 `02_missing_reference` | 状态 `needs_review`；`REFERENCE_MISSING` 可见；诊断带原来源行号；问题规则 `included=是` | 通过 | 通过 |
| F04 | 导入 `03_overflow_1byte`（预算 1 字节） | 状态 `overflow`；页面显示的超限字节 = 产物 `bundle_bytes - limit`，且「bundle 字节（选中文件原始长度）」与产物记录一致；必选正文完整未被裁剪 | 通过 | 通过 |
| F04b | 导入 `budget0` 真实产物 | 预算 0 时显示文字说明（不画比例条）；无 `NaN` / `Infinity` | 通过 | 通过 |
| F05 | 导入 `04_unknown_glob` / `05_empty_changed` / `06_conflict_two_keys` | 各自诊断码 `SCOPE_UNDECIDED` / `EMPTY_CHANGED_FILES` / `STRUCTURED_CONFLICT` 可见；状态 `needs_review`；冲突场景出现 **2 条** 不同约束键的诊断且两条都能看到来源 | 通过 | 通过 |
| F06 | 状态筛选 → 搜索 → 折叠原文 → 清空 → 导入 `07_chinese_bom_crlf` | 筛选后恰 1 行且计数文案为「显示 1 条 / 共 3 条」；搜索 `src/auth` 剩 2 条；折叠生效；清空后结果区隐藏且无残留行；中文标题与 CRLF 正文原样显示 | 通过 | 通过 |
| F07 | 依次导入 5 个无效输入，再导入有效产物 | 非法 JSON→「解析失败」；错误 `schema_version`；类型错「非负整数」；重复规则 ID「重复」；计数不符「rules_total」——每次都拒绝显示且不留下旧结果（0 行）；随后有效文件正常恢复（3 行） | 通过 | 通过 |
| F08 | 导入字节数与 report 记录不一致的 bundle；随后更换其中一个文件 | 显示「字节不一致」警告；警告明确声明无法证明同一次构建（含「相同长度」错配不可识别）；结果仍显示（警告而非拒绝）；更换文件立即作废旧结果并提示「已清除」 | 通过 | 通过 |
| F09 | 导入含 `<img src=x onerror=alert(1)>` 的合成副本 | 页面 `img` 元素数 0；`script` 元素数仍为 1（页面自带）；未触发任何 JS 弹窗；注入串在表格、诊断、原文三处都作为**文字**出现 | 通过 | 通过 |
| F10 | 断网重导入；1280 与 390 视口；仅键盘操作 | 除页面自身外 0 条网络请求；1280 与 390 都显示同样的 3 行；表格外层容器 `overflow: auto`；Tab 焦点依次经过 `report-input → bundle-input → load-btn → clear-btn`（再按一次回到 `BODY`，共 6 次采样）；Tab 后焦点环可见（`outline: solid 3px`）；聚焦按钮后按 Enter 即完成加载 | 通过 | 通过 |

补充观察：`390` 窄视口下 `scrollWidth > clientWidth` 为 `false`（表格内容未溢出，因此没有实际横向滚动条），
但滚动容器样式为 `auto`，溢出时会自动可滚。这一点在 evidence.json 中如实记录，未声称已验证「窄屏溢出滚动」。

## 4. 验收过程中发现并修复的页面缺陷

| 缺陷 | 复现方式 | 修复 |
| --- | --- | --- |
| 规则表格「状态」列文字重复渲染（`included_requiredincluded_required`） | 浏览器导入任意产物后读表格首列文本 | `renderRules` 改为普通 `<td>` 内放一个 `badge` span（`tools/report_viewer/index.html`） |
| `reason_codes` 为空时显示「未提供」，与「字段缺失」混淆 | 导入 `01_login_ok`（部分规则无原因码） | 空数组显示「无」 |
| 首次点击偶发丢失（**测试脚本问题，非页面问题**） | F01 第三次点击后页面无反应 | 定位为 harness 在异步 `File.arrayBuffer()` 完成前就采样；`click_and_wait()` 等待页面出现结果或错误后再断言。修复前的失败记录与修复后的通过记录都保留在 git 工作区日志 `.contextforge-output/viewer-cdp-*.log` |
| `Runtime.evaluate` 顶层 `const` 重复声明导致 F06 搜索步骤静默失效 | 第二次 evaluate 抛 `SyntaxError`，页面停留在上一步状态 | 改为 IIFE 包裹 |

另有两条与页面无关的 harness 修正：Windows 注册表代理会卡住对 loopback DevTools 的请求（改为
`ProxyHandler({})`）；WebSocket 扩展长度帧缺少 MASK 位（`0xFE`/`0xFF`）导致静默挂起。

## 5. 未验证 / 无法声称的部分（如实列出）

| 项 | 状态 | 原因 |
| --- | --- | --- |
| Firefox、Safari 下的显示与交互 | **未验证** | 本机未安装，未执行 |
| 有头（非 headless）浏览器中的人工点击、原生文件对话框 | **未验证** | 自动化用 `DOM.setFileInputFiles` 直接写入 input，未经过系统文件选择器 UI |
| 拖拽上传 | **未验证（且页面不支持）** | 页面只提供 `<input type=file>`，未实现 drop 区域 |
| 屏幕阅读器 / 键盘 Tab 之外的无障碍（读屏顺序、`aria-live` 实际播报） | **未验证** | 仅验证了 Tab 焦点顺序、可见焦点环与 Enter 触发 |
| 移动端触摸、真实设备窄屏 | **未验证** | 仅 CDP 视口模拟 390×780 |
| 单个文件 > 32 MiB 的拒绝路径 | **未验证** | 未构造该量级文件；仅静态确认代码存在 `MAX_BYTES` 分支 |
| bundle.md 非 UTF-8 字节序列的显示细节 | **未验证** | 未构造该输入；代码路径为替换提示文案 |
| 长时间/多次导入后的内存表现 | **未验证** | 未做 |
| 「两个文件来自同一次构建」的可证明性 | **产品上不成立** | 产物未绑定同一哈希，页面只能比较字节数并显示警告（见 F08） |
| 教授/组员对页面的认可 | **未验证** | 无任何确认记录，不作声称 |

## 6. 复跑命令

```bash
# 1) 真实 CLI 产物（新目录，不覆盖历史）
python tools/report_viewer/generate_examples.py --out-dir .contextforge-output/viewer-demo-01
# 2) 合成 UI 负例（本地开发辅助，不改 CLI 产物；--demo-dir 指向上一步的 results 目录）
python tools/report_viewer/make_ui_negatives.py --demo-dir .contextforge-output/viewer-demo-01/results
# 3) 浏览器验收
python tools/report_viewer/browser_acceptance.py --browser chrome
python tools/report_viewer/browser_acceptance.py --browser edge --prefix edge-
# 4) 页面静态安全断言（无浏览器）
python -m pytest tests/test_demo_artifacts.py -q
```
