"""Path normalization and boundary checks (T1). Maps to matrix A06, A14, A37 basics."""

import pytest

from contextforge.errors import ContextForgeError
from contextforge.paths import is_within_dir, normalize_path_list, normalize_rel_path


def test_backslash_and_dotdot_prefix_and_collapse():
    assert normalize_rel_path("src\\auth\\login.py") == "src/auth/login.py"
    assert normalize_rel_path("./src//auth///login.py") == "src/auth/login.py"


def test_chinese_path_and_sort_dedupe():
    # Mixed separators + duplicates collapse to a code-point-sorted unique tuple.
    out = normalize_path_list(["src/b.py", "src\\b.py", "src/a.py", "中文/文件.md"])
    assert list(out) == sorted(out)
    assert "src/b.py" in out
    assert out.count("src/b.py") == 1
    assert "中文/文件.md" in out


@pytest.mark.parametrize(
    "bad",
    [
        "/abs/path",            # POSIX absolute
        "C:/x/y",               # drive letter
        "C:\\x\\y",
        "\\\\server\\share",    # UNC
        "",                     # empty
        "   ",
        "../escape",            # leading ..
        "src/../secret",        # interior ..
        "nul\0name",            # NUL / control char
        "line\nbreak",          # control char
    ],
)
def test_rejected_paths(bad):
    with pytest.raises(ContextForgeError):
        normalize_rel_path(bad)


def test_directory_segment_boundary():
    assert is_within_dir("src/auth/login.py", "src/auth") is True
    assert is_within_dir("src/auth", "src/auth") is True
    assert is_within_dir("src/author/x.py", "src/auth") is False  # prefix but not a segment match
    assert is_within_dir("docs/x.md", "") is True

