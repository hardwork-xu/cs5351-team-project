# ContextForge 结果查看页（离线开发辅助工具）

`index.html` 是一个单文件、零依赖、离线的结果查看页。它只读取用户手动选择的两个 CLI 产物
（`report.json` 与 `bundle.md`）并把它们显示出来。

**它不是产品的一部分**：产品入口始终是本地 CLI（`python -m contextforge build`）。本页面不联网、
不调用 Python、不接后端、不含模型/API/数据库/登录/部署，也不重新实现选择算法。

## 1. 打开步骤

1. 先用 CLI 产生一次真实构建结果（输出目录必须不存在，CLI 不会覆盖旧结果）：

   ```bash
   python -m contextforge build --repo <仓库路径> --task fix \
     --changed src/auth/login.py --budget 4096 \
     --out-dir .contextforge-output/my-demo-01
   ```

2. 用浏览器直接打开本目录下的 `index.html`（双击即可，`file://` 就够用，不需要起服务器）。
3. 在「1. 文件导入」里分别选择上一步产出的 `report.json` 与 `bundle.md`。
4. 点「加载并显示」。状态与预算、规则表格、诊断列表、bundle 原文会依次出现；
   「清空结果」丢弃当前显示的内容（不删除磁盘上的文件）。

页面只在本地内存中处理所选文件，不会读取未选中的文件。导入文本一律用 `textContent` 写入，
Markdown/HTML 都不会被渲染或执行。

## 2. 演示产物（由真实 CLI 生成）

```bash
python tools/report_viewer/generate_examples.py --out-dir .contextforge-output/viewer-demo-01
```

脚本为每个场景新建一个合成仓库和一个新建的输出目录，真实调用
`python -m contextforge build`，断言退出码 / `status` / 诊断码 / 规则状态 / bundle 字节数，
并把命令、退出码、产物 SHA-256 与断言结果写进 `runs.json`。已存在的 `--out-dir` 会被拒绝。
本仓库中已验证过的一次运行是 `.contextforge-output/viewer-demo-r6b/`（10 个场景，退出码 0）。

| 场景目录 | CLI 退出码 | report.status | 关键诊断 / 说明 |
| --- | --- | --- | --- |
| `01_login_ok` | 0 | `ok` | 含 `excluded_optional`（配置声明的 UI 规则与 fix 任务不匹配） |
| `02_missing_reference` | 1 | `needs_review` | `REFERENCE_MISSING` |
| `03_overflow_1byte` | 1 | `overflow` | 预算 1 字节，必选正文完整保留 |
| `04_unknown_glob` | 1 | `needs_review` | `SCOPE_UNDECIDED`（`applyTo` 含无法判定的花括号） |
| `05_empty_changed` | 1 | `needs_review` | `EMPTY_CHANGED_FILES`（`--changed-files @file` 传空数组） |
| `06_conflict_two_keys` | 1 | `needs_review` | `STRUCTURED_CONFLICT` ×2（`test.runner` 与 `lint.tool`） |
| `07_chinese_bom_crlf` | 0 | `ok` | BOM + CRLF + 中文标题/正文 |
| `08_reference_style` | 1 | `needs_review` | `MARKDOWN_REFERENCE_STYLE_FALLBACK` + `REFERENCE_MISSING` |
| `09_illegal_config_glob` | 2 | 无产物 | 配置里 `paths` 含 `[ab]`，CLI 在任何写入前拒绝 |
| `10_existing_output` | 2 | 无产物 | 输出目录已存在时拒绝，并保留原有文件字节 |

浏览器验收还用到两组额外输入：

* `.contextforge-output/viewer-ui-negatives/ui/01..07`：从 `01_login_ok` 真实产物复制后各改一处，
  用来喂给查看页做输入校验（非法 JSON、错误 `schema_version`、类型错、重复规则 ID、计数不符、
  bundle 字节数不匹配、含 `<img src=x onerror=alert(1)>` 的注入样本）。这些是**合成的 UI 输入**，
  不是 CLI 产物；生成脚本为本目录的 `make_ui_negatives.py`
  （`python tools/report_viewer/make_ui_negatives.py [--demo-dir DIR] [--out DIR]`）。
* `.contextforge-output/viewer-ui-negatives/results/budget0/`：真实 CLI 用 `--budget 0` 跑出来的产物，
  用于检查预算为 0 时的显示。

## 3. 自动化浏览器验收

```bash
python tools/report_viewer/browser_acceptance.py --browser chrome
python tools/report_viewer/browser_acceptance.py --browser edge --prefix edge-
```

脚本用 Chrome DevTools Protocol（仅标准库，无第三方依赖）启动本机 headless Chrome/Edge，
真实打开 `file://` 页面、用 `DOM.setFileInputFiles` 让浏览器自己读取产物文件、用
`Input.dispatchMouseEvent` / `Input.dispatchKeyEvent` 点击与按键，并逐步断言 F01–F10。
输出：`docs/screenshots/viewer/*.png` 与 `docs/screenshots/viewer/evidence.json`
（`--prefix` 会同时加在截图名和 `evidence.json` 前，避免第二次运行覆盖第一次的证据）。
任一断言失败时脚本退出码为 1。

最近一次真实结果（见 `docs/FRONTEND_TEST_REPORT.md`）：Chrome 13/13 通过、Edge 13/13 通过。

## 4. 能力边界（页面刻意不做的事）

* 不证明两个文件来自同一次构建：只比较 `report.budget.bundle_bytes` 与所选 `bundle.md` 的原始字节数，
  长度相同的错配无法识别（产物里没有绑定哈希）。不一致时显示警告，不假装知道原因。
* 不解析 Markdown、不执行 HTML/脚本、不发起任何网络请求、不重新计算选择结果。
* 导入上限 32 MiB/文件，这是查看页自身的保护性限制，不是产品输入上限。
* 不支持拖拽上传、不支持多文件对比、不导出任何内容。
* 未做（因此不可声称）：Firefox/Safari、有头浏览器下的手动交互、屏幕阅读器、移动端触摸、
  真实 >32 MiB 文件、非 UTF-8 bundle 的显示细节。详见 `docs/FRONTEND_TEST_REPORT.md` 的未验证清单。
