"""Placeholder test so pytest runs cleanly before WO-1."""


def test_project_scaffold_exists() -> None:
    import pers

    assert pers.__version__ == "0.1.0"
