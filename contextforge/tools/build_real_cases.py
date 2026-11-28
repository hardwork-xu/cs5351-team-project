"""Build frozen real-repository evaluation cases from fetched snapshot files.

Reads verbatim instruction files downloaded from pinned public-repository
commits (see SOURCES.md) and emits:
  - evaluation/real_cases/real_cases.cases.json (12 cases, no fabricated content)
  - evaluation/real_cases/provenance.json (machine-readable hashes and commits)

Every changed_files entry must appear in the recorded changed-path list of the
case's source commit; the builder refuses otherwise. Cached bytes, snapshot
pins and case provenance must match the committed frozen manifest. Only a recorded subset of
each snapshot is carried into the case files, plus every local link target the
instruction files reference. Run from contextforge/ with the snapshot cache
directory as the argument. One-off builder, not part of the product.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

CACHE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".contextforge-output/real-snapshot-cache")
OUT_DIR = Path("evaluation/real_cases")
FROZEN_MANIFEST = Path(__file__).resolve().parents[1] / "evaluation/real_cases/provenance.json"

BUDGET = 65536

# Frozen program-checkable expectations, derived from observed dry runs of the
# pinned snapshots (statuses and included sources) plus strings verified unique
# to the named files. They are invariants of the frozen inputs, not human
# relevance labels.
NX_ROOT_LINE = "This is a pnpm monorepo containing the Next.js framework and related packages."
NX_GH_LINE = "Use `pull_request`, not `pull_request_target`"
NX_PKG_LINE = "This is NOT the Next.js you know"
NX_TEST_LINE = "flag any change that newly disables"
JG_ROOT_LINE = "Run `make fmt` to auto-format code"
JG_ES_LINE = "Scoped guidance for the ES/OS storage packages"
UV_LINE = "NEVER perform builds with the release profile"

EXPECTED = {
    "nx01-fix-turbo-tasks": (["AGENTS.md"], [NX_ROOT_LINE], [NX_PKG_LINE, NX_TEST_LINE, NX_GH_LINE]),
    "nx02-feature-param-metadata": (
        ["AGENTS.md", "packages/next/AGENTS.md", "test/AGENTS.md"],
        [NX_ROOT_LINE, NX_PKG_LINE, NX_TEST_LINE], [NX_GH_LINE]),
    "nx03-docs-turbopack-config": (["AGENTS.md"], [NX_ROOT_LINE], [NX_PKG_LINE, NX_TEST_LINE, NX_GH_LINE]),
    "nx04-test-e2e-static-params": (
        ["AGENTS.md", "test/AGENTS.md"], [NX_ROOT_LINE, NX_TEST_LINE], [NX_PKG_LINE, NX_GH_LINE]),
    "jg01-fix-promql-escape": (["AGENTS.md"], [JG_ROOT_LINE], [JG_ES_LINE]),
    "jg02-feature-span-search": (["AGENTS.md"], [JG_ROOT_LINE], [JG_ES_LINE]),
    "jg03-refactor-span-options": (
        ["AGENTS.md", "internal/storage/elasticsearch/AGENTS.md"], [JG_ROOT_LINE, JG_ES_LINE], []),
    "jg04-docs-rfc-m3": (["AGENTS.md"], [JG_ROOT_LINE], [JG_ES_LINE]),
    "uv01-fix-wheel-tags": (["AGENTS.md"], [UV_LINE], []),
    "uv02-feature-extra-export": (["AGENTS.md"], [UV_LINE], []),
    "uv03-refactor-script-lowering": (["AGENTS.md"], [UV_LINE], []),
    "uv04-docs-required-envs": (["AGENTS.md"], [UV_LINE], []),
}

REPOS = [
    {
        "key": "nextjs",
        "slug": "vercel/next.js",
        "sha_file": "vercel_next.js/head.sha",
        "commits_file": "vercel_next.js.commits.json",
        "files": {
            "AGENTS.md": "vercel_next.js/AGENTS.md",
            ".github/AGENTS.md": "vercel_next.js/.github_AGENTS.md",
            "apps/bundle-analyzer/AGENTS.md": "vercel_next.js/apps_bundle-analyzer_AGENTS.md",
            "evals/AGENTS.md": "vercel_next.js/evals_AGENTS.md",
            "packages/next/AGENTS.md": "vercel_next.js/packages_next_AGENTS.md",
            "test/AGENTS.md": "vercel_next.js/test_AGENTS.md",
        },
        "license": "MIT",
        # (case id, task, changed files — all must be real commit paths)
        "cases": [
            ("nx01-fix-turbo-tasks", "fix",
             ["turbopack/crates/turbo-tasks-backend/src/backend/mod.rs"]),
            ("nx02-feature-param-metadata", "feature",
             ["packages/next/src/build/index.ts",
              "test/production/app-dir/param-matching-build-metadata/app/generated/[slug]/page.tsx"]),
            ("nx03-docs-turbopack-config", "docs",
             ["docs/01-app/03-api-reference/05-config/01-next-config-js/turbopackFileSystemCache.mdx"]),
            ("nx04-test-e2e-static-params", "test",
             ["test/e2e/app-dir/empty-generate-static-params/empty-generate-static-params.test.ts"]),
        ],
    },
    {
        "key": "jaeger",
        "slug": "jaegertracing/jaeger",
        "sha_file": "jaegertracing_jaeger.sha",
        "commits_file": "jaegertracing_jaeger.commits.json",
        "files": {
            "AGENTS.md": "jaegertracing_jaeger.AGENTS.md",
            "internal/storage/elasticsearch/AGENTS.md": "jaeger__internal_storage_elasticsearch_AGENTS.md",
            "CONTRIBUTING.md": "jaeger__CONTRIBUTING.md",
            "AI_POLICY.md": "jaeger__AI_POLICY.md",
            "CONTRIBUTING_GUIDELINES.md": "jaeger__CONTRIBUTING_GUIDELINES.md",
            "cmd/jaeger/internal/integration/README.md": "jaeger__cmd_jaeger_internal_integration_README.md",
            "docs/adr/004-migrating-coverage-gating-to-github-actions.md":
                "jaeger__docs_adr_004-migrating-coverage-gating-to-github-actions.md",
            "docs/adr/012-unified-elasticsearch-client.md": "jaeger__docs_adr_012-unified-elasticsearch-client.md",
            "internal/storage/elasticsearch/snapshottest/snapshottest.go":
                "jaeger__internal_storage_elasticsearch_snapshottest__snapshottest.go",
        },
        "license": "Apache-2.0",
        "cases": [
            ("jg01-fix-promql-escape", "fix",
             ["internal/storage/metricstore/prometheus/metricstore/reader.go"]),
            ("jg02-feature-span-search", "feature",
             ["cmd/jaeger/internal/integration/es_rotation_helpers.go"]),
            ("jg03-refactor-span-options", "refactor",
             ["internal/storage/elasticsearch/config/config.go"]),
            ("jg04-docs-rfc-m3", "docs",
             ["docs/rfc/0016-span-search.md"]),
        ],
    },
    {
        "key": "uv",
        "slug": "astral-sh/uv",
        "sha_file": "astral-sh_uv.sha",
        "commits_file": "astral-sh_uv.commits.json",
        "files": {
            "AGENTS.md": "astral-sh_uv.AGENTS.md",
        },
        "license": "Apache-2.0",
        "cases": [
            ("uv01-fix-wheel-tags", "fix",
             ["crates/uv-distribution-filename/src/wheel_tag.rs"]),
            ("uv02-feature-extra-export", "feature",
             ["crates/uv-lock/src/lock/export/mod.rs"]),
            ("uv03-refactor-script-lowering", "refactor",
             ["crates/uv-requirements/src/lib.rs"]),
            ("uv04-docs-required-envs", "docs",
             ["crates/uv-workspace/src/pyproject.rs"]),
        ],
    },
]


def main() -> int:
    frozen_manifest = json.loads(FROZEN_MANIFEST.read_bytes().decode("utf-8"))
    frozen_repos = {repo["repo_url"]: repo for repo in frozen_manifest["repos"]}
    cases = []
    provenance = {"schema_version": 1, "budget_bytes": BUDGET, "repos": []}
    for repo in REPOS:
        repo_url = f"https://github.com/{repo['slug']}"
        frozen_repo = frozen_repos[repo_url]
        sha = (CACHE / repo["sha_file"]).read_text().strip()
        if sha != frozen_repo["pinned_commit"]:
            raise SystemExit(f"{repo['key']}: frozen snapshot pin mismatch")
        commits = json.loads((CACHE / repo["commits_file"]).read_text(encoding="utf-8"))
        by_task = {}
        for c in commits:
            if c["task"] in by_task:
                raise SystemExit(f"{repo['key']}: duplicate task {c['task']} among recorded commits")
            by_task[c["task"]] = c
        files_payload = {}
        file_records = []
        frozen_files = {record["path"]: record for record in frozen_repo["instruction_and_reference_files"]}
        if set(repo["files"]) != set(frozen_files):
            raise SystemExit(f"{repo['key']}: frozen snapshot file set mismatch")
        for rel, cache_name in repo["files"].items():
            src = CACHE / cache_name
            raw = src.read_bytes()
            record = {"path": rel, "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}
            if record != frozen_files[rel]:
                raise SystemExit(f"{repo['key']}: frozen snapshot file mismatch: {rel}")
            files_payload[rel] = raw.decode("utf-8")
            file_records.append(record)
        instruction_sources = {
            path for path in files_payload
            if path.rsplit("/", 1)[-1] == "AGENTS.md"
            or (path.startswith(".github/instructions/") and path.endswith(".instructions.md"))
        }
        frozen_cases = {case["id"]: case for case in frozen_repo["cases"]}
        repo_prov = {
            "repo_url": repo_url,
            "pinned_commit": sha,
            "license": repo["license"],
            "instruction_and_reference_files": file_records,
            "cases": [],
        }
        for case_id, task, changed in repo["cases"]:
            commit = by_task[task]
            real_changed = [f[0] for f in commit["files"]]
            missing = [p for p in changed if p not in real_changed]
            if missing:
                raise SystemExit(f"{case_id}: changed paths not in commit {commit['short']}: {missing}")
            included, contains, absent = EXPECTED[case_id]
            case_prov = {
                "id": case_id,
                "task": task,
                "source_commit": {"short": commit["short"], "full_sha": commit["full_sha"],
                                  "message": commit["message"],
                                  "url": f"{repo_url}/commit/{commit['full_sha']}"},
                "commit_changed_paths_total": commit["n_files"],
                "commit_changed_paths_recorded": real_changed,
                "case_changed_files": changed,
            }
            if case_prov != frozen_cases[case_id]:
                raise SystemExit(f"{case_id}: frozen case provenance mismatch")
            cases.append({
                "id": case_id,
                "files": files_payload,
                "config": None,
                "task": task,
                "changed_files": changed,
                "budget": BUDGET,
                "synthetic_expected": {
                    "exit_code": 0,
                    "status": "ok",
                    "within_budget": True,
                    "included_sources": included,
                    "excluded_sources": sorted(instruction_sources - set(included)),
                    "bundle_contains": contains,
                    "bundle_absent": absent,
                },
            })
            repo_prov["cases"].append(case_prov)
        provenance["repos"].append(repo_prov)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    document = {
        "schema_version": 2,
        "note": (
            "Real-repository frozen cases. Each case embeds verbatim instruction files "
            "from a public repository at a pinned commit; see SOURCES.md and provenance.json. "
            "Tasks and changed paths derive from real commits of the source repository; "
            "they are not observed user workloads. Budget is a fixed 65536 UTF-8 bytes. "
            "synthetic_expected fields are program-checkable invariants frozen from observed "
            "dry runs of the pinned snapshots, not human relevance labels."
        ),
        "cases": cases,
    }
    (OUT_DIR / "real_cases.cases.json").write_text(
        json.dumps(document, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT_DIR / "provenance.json").write_text(
        json.dumps(provenance, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {len(cases)} cases from {len(REPOS)} repos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
