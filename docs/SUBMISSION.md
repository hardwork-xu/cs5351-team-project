# 可复现课程源码包 / Reproducible course source package

本工具把当前已维护的代码、测试、评估输入、许可和课程文档整理成可安装的源码包。生成成功只表示文件完整性检查通过；人工评审、真实成员记录和课程平台提交状态以 [最终提交说明](final/SUBMISSION_ZH.md) 及 [课程进度](../contextforge/docs/COURSE_PROGRESS.md) 为准。

The packaging tool collects maintained source, tests, evaluation inputs, licenses and course documents into an installable source archive. Successful packaging verifies file integrity; it does not establish human review, academic completion or submission to the course platform.

## 生成与复核 / Build and verify

在仓库根目录运行，使用 Python 3.11 或更新版本。打包工具只依赖 Python 标准库，不需要安装产品依赖。输出目录必须尚不存在。

Run from the repository root with Python 3.11+. The packager uses only the standard library. Choose a new output directory each time.

```text
python contextforge/tools/package_submission.py --output .contextforge-output/submission-01
python contextforge/tools/package_submission.py --verify .contextforge-output/submission-01
```

输出为：

| 文件 / File | 用途 / Purpose |
| --- | --- |
| `contextforge-course-project.zip` | 源码、测试、演示、评估材料与可用的课程文档 / Source, tests, demonstrations, evaluation and available course documents |
| `source-manifest.json` | 每个收录文件的相对路径、实际字节数、SHA-256 / Exact per-file inventory and hashes |
| `SHA256SUMS` | ZIP 与清单的 SHA-256 / SHA-256 of the archive and manifest |

清单在 ZIP 中也有一份。生成器完成后会重新读取 ZIP，核对全部成员、字节数、哈希与两份清单。`--verify` 为只读检查，成功返回 0，输入不安全或校验失败返回 2。哈希不能证明作者身份，也不能自动判断文件是否含私人信息；上传前仍需审阅最终内容。

The manifest also appears inside the ZIP. The generator rereads the archive and checks every member, byte count, hash and the two manifest copies. Read-only `--verify` returns 0 on success and 2 for rejected input. Checksums detect changes; they do not authenticate authors or replace a privacy review.

## 收录范围 / Included material

- `contextforge/` 中的 `src/`、`tests/`、`evaluation/`、`tools/`、`examples/`、`docs/`、已维护的 `evidence/`、`ci/`，以及 README、依赖锁、`pyproject.toml`、`MANIFEST.in`。历史证据保留原日期，不标成新实测。
- 真实案例的第三方 LICENSE / NOTICE 文本；人工评审 packet 和空表原样保留，不自动填入答案。
- 根目录 `docs/` 的课程材料，包括 `final/`、成员记录、每周记录和已有燃尽图数据。保留既有来源与贡献署名；四份已有的无扩展名成员文档通过精确路径白名单收录，不放开任意无扩展名文件。
- 新生成的提交包首页；原仓库首页另存为 `REPOSITORY_README.md`。可用的中文首页和 GitHub 协作指南同时保留。
- 根 `.gitignore` 与活动 `.github/workflows/contextforge.yml` 通过精确路径白名单保留，便于复查忽略规则和跨平台验证配置。

The ZIP retains the active `contextforge/` layout, including third-party license/NOTICE texts and original human-review forms. Root course documents retain attribution. A package-specific root README provides installation and validation commands; the original repository README is preserved separately.

The reviewed synthetic viewer screenshot `docs/final/viewer.png` is included by exact path; arbitrary PNG screenshots are not collected. The final PDF and HTML slides are included when present. The demonstration video is supplied beside the source ZIP in the local course delivery directory.

采用目录及文件类型白名单；排除 `.git/`、虚拟环境、缓存、构建输出、临时运行日志、私人隐藏配置、`*.private.*` 私密材料、密钥类文件名与 Superpowers 过程文件。不会重复装入旧的 `week4_初版方案/` 代码树；历史来源链接可在 [完整仓库](https://github.com/hardwork-xu/cs5351-team-project) 中查看。白名单不保证正文没有秘密，必须检查实际候选内容。

An allowlist excludes Git history, environments, caches, build products, temporary runtime logs, hidden local settings, `*.private.*` material, key-like filenames and Superpowers process documents. Four existing extensionless member documents are retained through exact-path entries. The old Week 4 prototype is not duplicated; follow historical provenance links in the complete repository. An allowlist does not prove that retained file contents contain no secrets.

## 可复现性与路径边界 / Reproducibility and path boundaries

同一份文件字节生成相同 ZIP、清单和校验文件。ZIP 使用固定时间、固定权限、有序成员与不压缩存储，避免文件修改时间和压缩库版本造成差异。清单不记录本机绝对路径、用户名或运行时间。Git 的换行转换会改变实际字节，因此不同 checkout 若换行不同，不承诺哈希相同。

Identical source bytes produce identical archives and sidecars. Member order, timestamps and permissions are fixed; stored entries avoid compression-library differences. No absolute checkout path, username or run timestamp is embedded in the manifest. Different Git checkout line endings are different source bytes and can produce different hashes.

拒绝 `..` 路径、符号链接、Windows junction/reparse point、已有输出目录、以及会污染被收录源码目录的输出位置。单文件限 20 MiB，总输入限 128 MiB，最多 2,000 个文件。应在稳定 checkout 上运行；这不是针对恶意并发文件修改的安全边界。

Parent traversal, symlinks, Windows reparse points, existing output directories and output inside selected source trees are refused. Limits: 20 MiB per file, 128 MiB total and 2,000 files. Run on a stable checkout; protection against hostile concurrent filesystem changes is outside scope.

## 解压验收 / Validate after extraction

解压后先阅读顶层 README。进入 `contextforge-course-project/contextforge/`，创建新的虚拟环境并按 README 安装依赖，运行完整测试、正常编译及 `verify`、18 个合成案例和 12 个冻结真实案例。保留每次运行实际结果；不要把本文列出的验收步骤当作已发生的团队活动。

After extraction, follow the top-level README. In `contextforge-course-project/contextforge/`, create a fresh environment, install dependencies, run tests, build/verify the demo and run the synthetic and frozen real-case evaluations. Record actual outcomes. This procedure is not evidence that teammates have already performed it.
