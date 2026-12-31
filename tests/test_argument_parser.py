"""Exercise the configuration wizard without contacting Telegram."""

from configparser import ConfigParser

import pytest

from pybliotecario import argument_parser


@pytest.fixture
def default_path(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    monkeypatch.setattr(argument_parser, "configure_telegram", lambda: {"DEFAULT": {}})
    monkeypatch.setattr(argument_parser, "configure_all", lambda: {})
    return argument_parser.default_config_path()


@pytest.mark.parametrize("init_first", [True, False])
def test_init_custom_config(default_path, tmp_path, monkeypatch, init_first):
    custom = tmp_path / "other" / "custom.ini"
    data = tmp_path / "custom 数据"
    answers = iter(["yes", str(data)])
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))
    args = ["--config_file", str(custom)]
    args = ["--init", *args] if init_first else [*args, "--init"]

    with pytest.raises(SystemExit) as exit_info:
        argument_parser.parse_args(args)

    assert exit_info.value.code == 0
    assert not default_path.exists()
    assert data.is_dir()
    config = ConfigParser()
    config.read(custom, encoding="UTF-8")
    assert config["DEFAULT"]["main_folder"] == str(data)


def test_init_default_config(default_path):
    with pytest.raises(SystemExit) as exit_info:
        argument_parser.parse_args(["--init"])

    assert exit_info.value.code == 0
    assert default_path.is_file()


def test_invalid_option_after_init(default_path):
    with pytest.raises(SystemExit) as exit_info:
        argument_parser.parse_args(["--init", "--unknown-option"])

    assert exit_info.value.code == 2
    assert not default_path.exists()
