# 演示视频与真实运行证据 / Demonstration video and execution evidence

最终视频为 **130 秒、1920 × 1080、25 fps、无音轨**，由 112 秒真实 CLI 输出及离线查看器回放，加上 18 秒真实工程改进证据卡组成，不是实时屏幕录像。命令、退出码、标准输出、错误信息和报告字段来自 2026-11-13 实际执行；CLI 仅演示项目自带的合成 `login_demo`，没有个人仓库、API 调用或人工标注结果。末尾工程卡显示固定 100 文件／1 MiB 负载的优化前后结果，并明确性能目标仍未达成。

The final 130-second silent video combines a 112-second CLI/viewer replay with an 18-second engineering-evidence card at 1920 × 1080 / 25 fps. It is **an output replay, not a screen recording**. Commands, exit codes, stdout/stderr and report fields come from [demo-evidence.json](demo-evidence.json); the CLI uses the synthetic login demonstration. The appended card shows measured optimization on the fixed 100-file / 1 MiB corpus, including the latency target that remains unmet.

视频经 `ffprobe` 核对规格，并由 ffmpeg 完整解码通过；视频、截图和录制脚本的哈希见 [video-evidence.json](video-evidence.json)。

视频 `demo.mp4` 随本地最终交付包提供，不提交到源码仓库。SHA-256：

```text
82106523a727b0564644221d3dbdd90795e46b6949264fa0da9e929a3027f49f
```

## 本次真实结果 / Observed results

| 场景 / Scenario | 实际退出码 / Exit | 实际结果 / Observed outcome |
| --- | ---: | --- |
| 正常 build，预算 4096 字节 | 0 | `status=ok`，6 条规则中保留 5 条；bundle 为 1234 字节。 |
| 验证正常 report/bundle | 0 | `verified=true`，`compilation_status=ok`，`authenticated=false`。 |
| build，预算仅 1 字节 | 1 | `status=overflow`，必需内容仍为 1234 字节，超预算 1233 字节。 |
| 验证完整的 overflow 文件对 | 0 | 文件完整性通过，编译状态仍为 `overflow`。 |
| 验证同长度改动副本 | 2 | `ARTIFACT_MISMATCH: bundle SHA-256 does not match report`。 |
| 再次验证未改动原件 | 0 | 正常文件对仍通过；原 report 和 bundle 均保持不变。 |

篡改场景仅复制 bundle，把首个 `Source:` 替换为同样长的 `SOURCE:`；没有修改原文件或生成报告来伪造成功。正常编译没有标准输出，画面明确把相关数据标成从 `report.json` 读取的字段。

The tamper case changes only a copy: the first `Source:` becomes `SOURCE:` without changing byte length. The original report and bundle remain untouched. Build has no stdout; the video explicitly labels its displayed values as observed fields read from `report.json`.

## 重新采集 / Collect a fresh run

使用 Python 3.11+，先按 [应用 README](../../contextforge/README.md) 安装依赖。进入 `contextforge/` 后运行：

```text
python tools/record_demo.py --output .contextforge-output/demo-replay-01
```

此命令真正运行六条 CLI 调用，并保存正常、overflow、篡改副本及脱敏的 `evidence.json`。输出目录必须不存在；失败不能被当成成功证据。`--python` 可指定另一个已安装产品依赖的解释器。证据中的 `<RUN>` 和 `<PROJECT>` 是隐私占位符，不是可直接执行的路径；重跑时脚本会自动替换为实际本地目录。

The standard-library recorder executes all six commands and preserves their real outputs, source hashes, artifact hashes and the unchanged-original check. Use a fresh output directory. `--python` selects another interpreter with the application dependencies. `<RUN>` and `<PROJECT>` redact local filesystem paths in the evidence, rather than representing literal runnable paths.

## 渲染 112 秒基础回放 / Render the 112-second base replay

渲染为可选步骤，需要 Pillow、支持 `libx264` 的 ffmpeg，以及等宽 TrueType 字体。下面示例在 Windows 使用 Cascadia Mono；其他系统通过 `--font` 指定已有字体，通过 `--ffmpeg` 指定 ffmpeg 可执行文件。

```text
python tools/record_demo.py --replay .contextforge-output/demo-replay-01/evidence.json --video .contextforge-output/demo.mp4 --frames .contextforge-output/demo-frames --viewer ../docs/final/viewer.png --font C:/Windows/Fonts/CascadiaMono.ttf
```

`--replay` 不重新运行编译器，只排版已有真实证据；视频与帧目录必须尚不存在。省略 `--viewer` 时只展示七个 CLI 场景，时长 102 秒；带查看器截图时为八场景、112 秒。无语音、无配乐，画面持续标注 `ACTUAL OUTPUT REPLAY`。视频不能替代课程要求的七分钟现场介绍与问答。

Rendering needs Pillow, ffmpeg/libx264 and a monospace TrueType font. `--replay` formats existing evidence without rerunning the compiler. New video/frame paths are required. Omitting `--viewer` gives seven CLI scenes (102 seconds); including it adds a real viewer screenshot (112 seconds total). There is no audio. This short demonstration does not replace the required seven-minute presentation and Q&A.

## 最后 18 秒：真实工程改进 / Final 18 seconds: measured engineering iteration

**版本化的 `record_demo.py` 仅生成上述 112 秒基础回放，不会直接生成完整的 130 秒成片。** 验收完成后未改动该脚本或其他 Python 源码。附加卡由仓库外一次性排版脚本读取既有实测数据生成，再用 ffmpeg 合成；原 112 秒视频另存保留。`video-evidence.json` 的 `composition` 和 `process_evidence` 分别记录合成方式、素材哈希及数据来源。

**The versioned `record_demo.py` produces only the 112-second base, not the complete 130-second final video.** It and all other Python source remained frozen after acceptance. A separate local script outside the repository rendered the appended card from existing measurements; ffmpeg then combined the two. The original base was preserved. See `composition` and `process_evidence` in [video-evidence.json](video-evidence.json).

| 过程证据 / Process evidence | 优化前 / Before | 优化后 / After |
| --- | ---: | ---: |
| Reader 阶段解析调用，固定 100 文件 | 200 | 100 |
| Mean latency | 1159.182 ms | 897.578 ms |
| p95 latency | 1299.076 ms | 1126.808 ms |
| p95 ≤ 1000 ms 性能目标 | 未达到 / Not met | **仍未达到 / Still not met** |

最终回归结果为 **442 passed、6 skipped、2 subtests passed**。两次实测各含 35 次确定性比较（5 次预热及 30 次计时），bundle 和 report 各自的 SHA-256 全部一致，优化前后对应哈希也一致。Reader 的 200 → 100 不等于全程序解析总数；profile 的 CommonMark 总调用为 206 → 106，其中还包括各 6 次检查阶段调用。

The final regression result is **442 passed, 6 skipped, 2 subtests passed**. Each run compares 35 bundle/report pairs, including five warm-ups and thirty timed processes; hashes are identical within and across both runs. The reader's 200 → 100 calls exclude the six checking-stage calls: total profiled CommonMark calls are 206 → 106. These are observed local results, not a universal speedup or a passed latency contract.

数据来自 `final-reference` 与 `final-optimized` 的真实记录，已公开保存至 [attempts.json](../../contextforge/evidence/final/attempts.json)、[最终性能数据](../../contextforge/evidence/final/evaluation/performance.json) 和 [最终测试摘要](../../contextforge/evidence/final/summary.json)。解释及范围见 [最终验证](../../contextforge/docs/FINAL_VALIDATION.md)。

合成时使用下列形式的 ffmpeg 命令；`process-card.png` 是上述真实数据排版后的本地卡片，须先生成，不能用此命令替代数据采集或直接声称重跑了评估。

```text
ffmpeg -i demo-base-112s.mp4 -loop 1 -framerate 25 -t 18 -i process-card.png -filter_complex "[0:v]setsar=1[v0];[1:v]setsar=1[v1];[v0][v1]concat=n=2:v=1:a=0[v]" -map "[v]" -t 130 -r 25 -c:v libx264 -preset fast -crf 20 -pix_fmt yuv420p -movflags +faststart -an demo.mp4
```

The process card must already exist and must reflect the cited measurements. Composition does not rerun evaluation. The final MP4 was checked with ffprobe and decoded in full with ffmpeg; its single video stream is 130 seconds long, with no audio stream.

## 离线查看器截图 / Offline viewer screenshot

![离线查看器实际加载合成演示文件，SHA-256 配对校验通过](viewer.png)

截图通过隔离的无头 Microsoft Edge 加载本地 `tools/report_viewer/index.html`，选择真实的 `normal/report.json` 和 `normal/bundle.md` 后点击加载。实际显示 SHA-256 配对校验通过；采集期间页面错误与网络请求均为 0，详情见 [viewer-evidence.json](viewer-evidence.json)。图片尺寸为 1600 × 1200，已查看画面并检查 PNG 元数据为空；截图没有用户名或本机绝对路径。

The screenshot is the actual local viewer after loading the normal pair in an isolated headless Microsoft Edge session. The page reports SHA-256 verification, with zero page errors and zero network requests. See [viewer-evidence.json](viewer-evidence.json). The 1600 × 1200 PNG has been visually reviewed and has no metadata fields; it contains no local absolute paths or usernames.

手动复现时直接打开查看器 HTML，选择重新采集目录中的正常 report/bundle，点击“加载并显示”。页面只显示已选文件，不执行其中的内容。哈希校验只说明文件配对一致，不证明作者身份、规则正确性或 AI 编程质量。

To reproduce manually, open the viewer HTML, choose the fresh normal report/bundle pair and click Load. Imported content is displayed rather than executed. Hash consistency does not establish authorship, instruction correctness or downstream coding quality.
