import os

import pytest

from vidpress.cli import clean_path_input
from vidpress.engine import collect_inputs

NNBSP = ' '  # macOS puts a narrow no-break space before AM/PM in screenshot names
NAMES = [
    f'Screen Recording 2026-11-04 at 1.52.13{NNBSP}AM.mov',
    '螢幕錄影 2026-11-04 上午1.52.13.mov',  # zh-TW
    '录屏2026-11-04 上午1.52.13.mov',  # zh-CN
]


@pytest.mark.parametrize('name', NAMES)
@pytest.mark.parametrize('wrap', ["'{}'", '"{}"', '  {}  '])
def test_quoted_drag_and_drop_path(tmp_path, name, wrap):
    target = tmp_path / name
    target.write_bytes(b'x')
    assert clean_path_input(wrap.format(target)) == target


@pytest.mark.skipif(os.name == 'nt', reason='backslash is the Windows path separator')
def test_backslash_escaped_spaces(tmp_path):
    target = tmp_path / NAMES[1]
    target.write_bytes(b'x')
    assert clean_path_input(str(target).replace(' ', '\\ ')) == target


@pytest.mark.parametrize('name', NAMES)
def test_typed_regular_space_finds_macos_nnbsp_name(tmp_path, name):
    target = tmp_path / name
    target.write_bytes(b'x')
    typed = tmp_path / name.replace(NNBSP, ' ')
    assert collect_inputs([typed], tmp_path / 'out') == [target.resolve()]


def test_missing_path_still_raises(tmp_path):
    with pytest.raises(ValueError, match='Input not found'):
        collect_inputs([tmp_path / 'nope.mov'], tmp_path / 'out')
