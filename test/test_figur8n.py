"""Tests for figur8n configuration system."""

import json
import os
import shutil
import tempfile
from pathlib import Path

import pytest

from figur8n import Settings


@pytest.fixture
def temp_dirs():
    test_dirs = _TestTemp()
    yield test_dirs
    test_dirs.tear_down()


class _TestTemp:
    def __init__(self):
        self.temp_dir = tempfile.mkdtemp()
        self.defaults_dir = Path(self.temp_dir) / 'defaults'
        self.user_config_dir = Path(self.temp_dir) / 'user_config'
        self.defaults_dir.mkdir()
        self.user_config_dir.mkdir()

    def tear_down(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _create_defaults(self, name: str, data: dict) -> Path:
        """Helper to create a defaults JSON file."""
        defaults_path = self.defaults_dir / f'{name}.json'
        with open(defaults_path, 'w') as f:
            json.dump(data, f)
        return defaults_path


def test_basic_config(temp_dirs):
    """Test basic configuration functionality."""
    # Create defaults
    test_cfg = {'value_1': 1337}
    temp_dirs._create_defaults('test_basic', test_cfg)

    # Load config
    cfg = _make_test_class('test_basic', temp_dirs.defaults_dir, temp_dirs.user_config_dir)

    # Should get default value
    assert cfg.value_1 == 1337

    # User config shouldn't exist yet
    user_config_path = temp_dirs.user_config_dir / 'test_basic.json'
    assert not user_config_path.is_file()

    # test a all defaults settings class
    cfg = _make_test_class()
    defaults_dir = cfg._get_defaults_dir()
    assert defaults_dir.parent == Path(os.path.dirname(__file__))

    # test writing something inexistent
    with pytest.raises(AttributeError):
        cfg.something = ''

    for key in cfg:
        assert isinstance(key, str)


def test_auto_save_on_change(temp_dirs):
    """Check changing a value auto-saves."""
    test_cfg = {'value_1': 1337}
    temp_dirs._create_defaults('test_save', test_cfg)

    cfg = _make_test_class('test_save', temp_dirs.defaults_dir, temp_dirs.user_config_dir)
    user_config_path = temp_dirs.user_config_dir / 'test_save.json'

    # Change value
    cfg.value_1 = 42

    # User config should now exist
    assert user_config_path.exists()

    # Should contain the new value
    with open(user_config_path) as f:
        user_data = json.load(f)
    assert user_data['value_1'] == 42


def test_auto_cleanup_on_default(temp_dirs):
    """Test setting back to default auto-deletes user config."""
    test_cfg = {'value_1': 1337}
    temp_dirs._create_defaults('test_cleanup', test_cfg)

    cfg = _make_test_class('test_cleanup', temp_dirs.defaults_dir, temp_dirs.user_config_dir)
    user_config_path = temp_dirs.user_config_dir / 'test_cleanup.json'

    # Change value
    cfg.value_1 = 42
    assert user_config_path.is_file()

    # Change back to default
    cfg.value_1 = 1337

    # User config should be deleted!
    assert not user_config_path.is_file()


def test_multiple_values(temp_dirs):
    """Test config with multiple values."""
    test_cfg = {'x': 5, 'bo0les': False, 'drama': 'M33P!'}
    temp_dirs._create_defaults('test_multi', test_cfg)

    cfg = _make_test_class('test_multi', temp_dirs.defaults_dir, temp_dirs.user_config_dir)

    # Check defaults
    assert cfg.x == 5
    assert cfg.bo0les is False
    assert cfg.drama == 'M33P!'

    # Change some values
    cfg.x = 10
    another_string = 'W00H00!'
    cfg.drama = another_string

    # Check they updated
    assert cfg.x == 10
    assert cfg.drama == another_string
    assert cfg.bo0les is False


def test_hot_reload(temp_dirs):
    """Test external file changes are picked up."""
    test_cfg = {'x': 5}
    temp_dirs._create_defaults('test_reload', test_cfg)

    cfg1 = _make_test_class('test_reload', temp_dirs.defaults_dir, temp_dirs.user_config_dir)
    cfg2 = _make_test_class('test_reload', temp_dirs.defaults_dir, temp_dirs.user_config_dir)

    # Both should have same value
    assert cfg1.x == cfg2.x

    # Change in cfg1
    cfg1.x = 42

    # cfg2 should pick it up!
    assert cfg2.x == 42


def test_reset(temp_dirs):
    """Test resetting to defaults."""
    test_cfg = {'value': 100}
    temp_dirs._create_defaults('test_reset', test_cfg)

    cfg = _make_test_class('test_reset', temp_dirs.defaults_dir, temp_dirs.user_config_dir)
    user_config_path = temp_dirs.user_config_dir / 'test_reset.json'

    # Change value
    cfg.value = 200
    assert user_config_path.exists()

    # Reset
    cfg.reset()

    # Should be back to default
    assert cfg.value == 100
    assert not user_config_path.exists()


def test_get_user_overrides(temp_dirs):
    """Test getting user overrides."""
    test_cfg = {'a': 1, 'b': 2, 'c': 3}
    temp_dirs._create_defaults('test_overrides', test_cfg)

    cfg = _make_test_class('test_overrides', temp_dirs.defaults_dir, temp_dirs.user_config_dir)

    # No overrides yet
    assert cfg.get_user_overrides() == {}
    assert not cfg.has_user_overrides()

    # Change some values
    cfg.a = 10
    cfg.c = 30

    # Should show overrides
    overrides = cfg.get_user_overrides()
    assert overrides == {'a': 10, 'c': 30}
    assert cfg.has_user_overrides()


def test_missing_defaults_file(temp_dirs):
    """Test error when defaults file doesn't exist."""
    with pytest.raises(FileNotFoundError):
        _make_test_class('nonexistent', temp_dirs.defaults_dir, temp_dirs.user_config_dir)


def test_partial_override(temp_dirs):
    """Test only changed values are saved."""
    test_cfg = {'x': 1, 'y': 2, 'z': 3}
    temp_dirs._create_defaults('test_partial', test_cfg)

    cfg = _make_test_class('test_partial', temp_dirs.defaults_dir, temp_dirs.user_config_dir)
    user_config_path = temp_dirs.user_config_dir / 'test_partial.json'

    # Change only one value
    cfg.y = 20

    # User config should only have y
    with open(user_config_path) as f:
        user_data = json.load(f)

    assert user_data == {'y': 20}
    assert 'x' not in user_data
    assert 'z' not in user_data


def _make_test_class(
    name: str | None = None,
    defaults_dir: str | Path | None = None,
    user_config_dir: str | Path | None = None,
) -> Settings:
    """Helper to create a test Settings instance."""

    class TestSettings(Settings):
        def __init__(self):
            super().__init__(name, defaults_dir=defaults_dir, user_config_dir=user_config_dir)

    return TestSettings()


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
