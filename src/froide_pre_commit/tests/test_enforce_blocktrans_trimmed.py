import pytest

from ..enforce_blocktrans_trimmed import fix_file


def run(tmp_path, content):
    template = tmp_path / "template.html"
    template.write_text(content)
    fix_file(template)
    return template.read_text()


def test_adds_trimmed_when_argument_only_contains_the_word(tmp_path):
    result = run(
        tmp_path,
        "{% blocktrans with t=trimmed_text %}\n  {{ t }}\n{% endblocktrans %}",
    )
    assert result.startswith("{% blocktrans trimmed with t=trimmed_text %}")


@pytest.mark.parametrize("line_end", ["  \n", "\t\n"])
def test_adds_trimmed_when_whitespace_precedes_newline(tmp_path, line_end):
    result = run(
        tmp_path,
        "{% blocktrans %}" + line_end + "  text\n{% endblocktrans %}",
    )
    assert result.startswith("{% blocktrans trimmed %}")


def test_keeps_block_with_existing_trimmed(tmp_path):
    content = "{% blocktrans trimmed %}\n  text\n{% endblocktrans %}"
    assert run(tmp_path, content) == content


def test_keeps_block_starting_on_tag_line(tmp_path):
    content = "{% blocktrans %} text\n  more{% endblocktrans %}"
    assert run(tmp_path, content) == content
