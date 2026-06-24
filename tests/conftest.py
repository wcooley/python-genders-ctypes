import pytest


@pytest.fixture
def genders_file(tmp_path):
    """Create a dummy genders file for testing."""
    content = """
    node1 attr1=val1,attr2=val2
    node2 attr1=val3,attr3=val4,attr_exists
    """
    genders_file = tmp_path / "genders"
    genders_file.write_text(content)
    return str(genders_file)


@pytest.fixture
def genders_file_dup_attr(tmp_path):
    """Create a genders file with duplicate attributes"""
    content = """
    host1   attrdup,attrdup
    """
    genders_file = tmp_path / "genders"
    genders_file.write_text(content)
    return str(genders_file)
