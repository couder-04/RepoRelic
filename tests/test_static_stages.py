"""Runs stages 1 to 4 on a tiny project. These stages never call a language model."""

import textwrap

import pytest

from engine.config import Config
from engine.stages import s1_understand, s2_static, s3_depgraph, s4_knowledge


@pytest.fixture(scope="module")
def result(tmp_path_factory):
    root = tmp_path_factory.mktemp("project")
    (root / "helpers.py").write_text("def double(x):\n    '''Twice x.'''\n    return x * 2\n")
    branches = "\n".join(f"    if n == {i}:\n        total += double({i})" for i in range(14))
    (root / "main.py").write_text(
        "import os\nfrom helpers import double\n\n\n"
        f"def tangled(n):\n    total = 0\n{branches}\n    return total\n\n\n"
        + textwrap.dedent("""\
            def quiet():
                try:
                    return double(2)
                except:
                    return 0
        """)
    )
    (root / "broken.py").write_text("def oops(:\n")
    cfg = Config(include_git_history=False)
    cfg.output_dir = str(root / ".reporelic")
    cfg.tests_dir = str(root / ".reporelic" / "generated_tests")
    files = s1_understand.run(str(root), cfg)
    analysis = s2_static.run(files, cfg)
    graph = s3_depgraph.run(files, str(root), cfg)
    graph, risky = s4_knowledge.run(graph, files, analysis, cfg, str(root))
    return {f.rel_path: f for f in files}, analysis, graph, risky


def test_reads_functions_and_imports(result):
    files, *_ = result
    assert {f.name for f in files["main.py"].functions} == {"tangled", "quiet"}
    assert {i.module for i in files["main.py"].imports} == {"os", "helpers"}


def test_a_broken_file_is_reported_not_fatal(result):
    files, *_ = result
    assert files["broken.py"].parse_error
    assert files["main.py"].parse_error is None


def test_finds_the_unused_import_and_the_complex_function(result):
    _, analysis, *_ = result
    assert any("os" in i.message and i.file.endswith("main.py") for i in analysis.issues)
    scores = {c.function_name: c.score for c in analysis.complexity_scores}
    assert scores["tangled"] >= 10 > scores["quiet"]


def test_the_complex_function_is_ranked_risky(result):
    *_, graph, risky = result
    assert graph.number_of_nodes() > 0
    assert any("tangled" in str(r) for r in risky)
