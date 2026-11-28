"""Core data models and enums. Field names/enums here are the single contract (spec section 12)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class TaskType(str, Enum):
    FEATURE = "feature"
    FIX = "fix"
    REFACTOR = "refactor"
    TEST = "test"
    DOCS = "docs"


class ScopeStatus(str, Enum):
    MATCHED = "matched"
    NOT_MATCHED = "not_matched"
    UNKNOWN = "unknown"


class RuleState(str, Enum):
    INCLUDED_REQUIRED = "included_required"
    INCLUDED_OPTIONAL = "included_optional"
    EXCLUDED_OPTIONAL = "excluded_optional"
    OUT_OF_SCOPE = "out_of_scope"
    NEEDS_REVIEW = "needs_review"


class Severity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


class CandidateKind(str, Enum):
    REQUIRED = "required"
    OPTIONAL = "optional"
    NEEDS_REVIEW = "needs_review"
    EXCLUDED_OPTIONAL = "excluded_optional"
    OUT_OF_SCOPE = "out_of_scope"


@dataclass(frozen=True)
class SourceRef:
    path: str
    start_line: Optional[int] = None
    end_line: Optional[int] = None

    def sort_key(self) -> tuple:
        return (self.path, self.start_line or 0, self.end_line or 0)


@dataclass(frozen=True)
class TaskSpec:
    task_type: TaskType
    changed_files: tuple[str, ...]
    budget: int
    budget_unit: str = "bytes"


@dataclass(frozen=True)
class Rule:
    id: str
    source: SourceRef
    heading_path: tuple[str, ...]
    text: str
    source_kind: str  # "agents" | "instructions"
    scope_spec: Optional[str]  # raw applyTo string for instructions; None for AGENTS
    parse_uncertain: bool  # frontmatter/format degraded -> conservative needs_review
    is_global_agents: bool = False  # root-level AGENTS.md
    is_empty: bool = False  # blank file contributes no rule text


@dataclass(frozen=True)
class RulePolicy:
    optional: bool = False
    task_types: tuple[str, ...] = ()
    paths: tuple[str, ...] = ()
    priority: int = 0
    constraints: tuple[tuple[str, str], ...] = ()  # sorted pairs; frozen-friendly
    config_ref: Optional[str] = None  # human-readable location of the override

    def constraints_map(self) -> dict[str, str]:
        return dict(self.constraints)


@dataclass(frozen=True)
class ScopedRule:
    rule: Rule
    policy: RulePolicy
    scope_status: ScopeStatus
    matched_files: tuple[str, ...]
    reason_codes: tuple[str, ...] = ()


@dataclass(frozen=True)
class CandidateEligibility:
    kind: CandidateKind
    effective_files: tuple[str, ...]
    global_unfiltered: bool
    reason_codes: tuple[str, ...] = ()


@dataclass(frozen=True)
class RuleCandidate:
    scoped: ScopedRule
    eligibility: CandidateEligibility


@dataclass(frozen=True)
class Diagnostic:
    code: str
    severity: Severity
    message: str
    source_refs: tuple[SourceRef, ...] = ()
    rule_ids: tuple[str, ...] = ()
    details: Optional[dict] = None

    def sort_key(self) -> tuple:
        refs = tuple(sorted(r.sort_key() for r in self.source_refs))
        return (self.severity.value, self.code, refs, tuple(sorted(self.rule_ids)))


@dataclass(frozen=True)
class RuleDecision:
    rule: Rule
    state: RuleState
    included: bool
    reason_codes: tuple[str, ...] = ()
    matched_files: tuple[str, ...] = ()
    priority: int = 0
    effective_files: tuple[str, ...] = ()  # source matches narrowed by explicit optional paths


@dataclass(frozen=True)
class SelectionResult:
    decisions: tuple[RuleDecision, ...]
    included_rules: tuple[Rule, ...]
    bundle_bytes: int
    required_bundle_bytes: int
    overflow_bytes: int
    budget: int
    budget_unit: str
    meter_version: str = "utf8-bytes-v1"


@dataclass(frozen=True)
class FileRecord:
    path: str  # repo-relative posix
    raw_sha256: str  # digest of the ORIGINAL bytes, before BOM/newline normalization
    encoding: str  # "utf-8"
    had_bom: bool
    newline_normalized: bool  # True if CRLF/CR were converted to LF
    size_bytes: int  # size of the original bytes
    normalized_size_bytes: int = 0
    frontmatter_text: Optional[str] = None  # verbatim frontmatter body for valid instruction files
    frontmatter_start_line: Optional[int] = None  # original 1-based line of the opening '---'
    frontmatter_end_line: Optional[int] = None  # original 1-based line of the closing '---'


@dataclass(frozen=True)
class ReadResult:
    rules: tuple[Rule, ...]
    files: tuple[FileRecord, ...]
    diagnostics: tuple[Diagnostic, ...]
    discovery_policy: tuple[str, ...]


@dataclass(frozen=True)
class RuleOverride:
    source: str
    heading_path: tuple[str, ...]
    optional: bool
    task_types: tuple[str, ...]
    paths: tuple[str, ...]
    priority: int
    constraints: tuple[tuple[str, str], ...]
    index: int  # 1-based position in the config rules array


@dataclass(frozen=True)
class Config:
    present: bool
    rel_path: Optional[str]
    raw_sha256: Optional[str]
    schema_version: int
    overrides: tuple[RuleOverride, ...]


@dataclass(frozen=True)
class CheckResult:
    diagnostics: tuple[Diagnostic, ...]
    protected_rule_ids: frozenset[str]


@dataclass(frozen=True)
class CompileResult:
    task: TaskSpec
    read_result: ReadResult
    config: Config
    scoped_rules: tuple[ScopedRule, ...]
    selection: SelectionResult
    diagnostics: tuple[Diagnostic, ...]
    bundle: bytes
    report: bytes
    exit_code: int
