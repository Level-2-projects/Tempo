import pytest

from tests import _mysql


@pytest.fixture(autouse=True)
def _empty_mysql_before_each_test():
    _mysql.reset()  # does nothing unless TEMPO_MYSQL_TEST=1
    yield
