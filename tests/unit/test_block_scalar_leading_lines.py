"""Regression tests for block scalars that start with a blank line."""

import pytest
from ruyaml import YAML
from yamlfix import fix_code
from yamlfix.model import YamlfixConfig


@pytest.mark.parametrize(
    "source,indent_mapping",
    [
        ("key: |\n\n  literal\n  text\n", 2),
        ("outer:\n  key: >-\n\n\n    folded\n    text\n", 2),
        ("key: |2-\n\n   leading space\n\nother: 1\n", 4),
        ("key: |-\n\n  literal\n\n# comment\nother: 1\n", 2),
        ("items:\n  - key: |\n\n      literal\n", 2),
        ("items:\n  - |\n\n    literal\n", 2),
        ("key: |+\n\n  literal\n\n", 2),
        ("key: |+\n\n  literal\n\nother: 1\n", 2),
        ("key: |+\n\n\n", 2),
        ("key: >+\n\n\nother: 1\n", 2),
        ("key: |2+\n    \n\n", 2),
        ("key: |2\n\n    significant\n  rest\n", 2),
        ("key: |2+\n    \n  rest\n\n", 2),
        ("key: |2\n\n    significant\n  rest\n", 10),
        ("key: >\n\n  line one\n  line two\n", 10),
    ],
)
def test_block_scalars_keep_leading_blank_lines(
    source: str, indent_mapping: int
) -> None:
    """Formatting is idempotent and does not change the parsed scalar."""
    config = YamlfixConfig(indent_mapping=indent_mapping, whitelines=0)
    fixed = fix_code(source, config)
    parser = YAML(typ="safe")
    assert parser.load(fixed) == parser.load(source)
    assert fix_code(fixed, config) == fixed


def test_strip_chomping_does_not_preserve_document_separator_blanks() -> None:
    """Blanks outside a stripped scalar still follow document formatting."""
    source = "key: |2-\n\n  literal\n\n\nother: 1\n"
    assert fix_code(source) == "---\nkey: |2-\n\n  literal\nother: 1\n"


def test_large_mapping_indent_preserves_literal_header_comment() -> None:
    """The single-digit hint limit should not discard the header comment."""
    source = "outer:\n  key: | # preserve me\n\n    body\n  sibling: 1\n"
    config = YamlfixConfig(indent_mapping=10)
    fixed = fix_code(source, config)
    assert "# preserve me" in fixed
    parser = YAML(typ="safe")
    assert parser.load(fixed) == parser.load(source)
    assert fix_code(fixed, config) == fixed
