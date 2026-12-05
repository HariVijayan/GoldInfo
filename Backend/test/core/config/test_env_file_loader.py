from main.core.config.env_file_loader import apply_env_file, parse_env_file_text


def test_plain_pairs_comments_and_blank_lines():
    parsed = parse_env_file_text("# a comment\n\nFIRST=1\n  SECOND = two words  \n")

    assert parsed == {"FIRST": "1", "SECOND": "two words"}


def test_quotes_are_removed_and_inline_comments_cut():
    parsed = parse_env_file_text(
        'QUOTED="keep # this"\nSINGLE=\'x y\'\nTRAILING=30m # half an hour\nEMPTY=\nURL=http://host:1/a#b'
    )

    assert parsed["QUOTED"] == "keep # this"
    assert parsed["SINGLE"] == "x y"
    assert parsed["TRAILING"] == "30m"
    assert parsed["EMPTY"] == ""
    assert parsed["URL"] == "http://host:1/a#b"  # a # without a space before it is part of the value


def test_export_prefix_is_accepted_and_malformed_lines_are_skipped():
    parsed = parse_env_file_text("export KEPT=yes\nno equals sign\n9BAD=1\n=novalue\nGOOD=1")

    assert parsed == {"KEPT": "yes", "GOOD": "1"}


def test_apply_sets_new_names_and_never_replaces_existing_ones(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("NEW_NAME=from-file\nEXISTING_NAME=from-file\n")
    environment = {"EXISTING_NAME": "from-shell"}

    applied = apply_env_file(env_file, environment)

    assert applied == ["NEW_NAME"]
    assert environment == {"EXISTING_NAME": "from-shell", "NEW_NAME": "from-file"}


def test_a_missing_file_applies_nothing(tmp_path):
    environment: dict[str, str] = {}

    assert apply_env_file(tmp_path / "missing.env", environment) == []
    assert environment == {}


def test_an_unreadable_file_applies_nothing(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_bytes(b"\xff\xfe\x00not utf-8 \x80")
    environment: dict[str, str] = {}

    assert apply_env_file(env_file, environment) == []
