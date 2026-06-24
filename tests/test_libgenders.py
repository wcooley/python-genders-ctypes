from ctypes import byref, create_string_buffer

import pytest

from genders.exceptions import ErrOpen
from genders.libgenders import attrlist_t, libgenders, nodelist_t, vallist_t


@pytest.fixture
def handle():
    """Create and destroy a genders handle."""
    h = libgenders.genders_handle_create()
    yield h
    libgenders.genders_handle_destroy(h)


def test_handle_creation(loaded_handle):
    """Test that a handle is created successfully."""
    assert loaded_handle is not None


def test_load_data(handle, genders_file):
    """Test loading data from a genders file."""
    rc = libgenders.genders_load_data(handle, genders_file.encode())
    assert rc == 0


def test_load_data_no_file(handle):
    """Test loading data from a non-existent file."""
    with pytest.raises(ErrOpen):
        libgenders.genders_load_data(handle, b"nonexistentfile")


@pytest.fixture
def loaded_handle(handle, genders_file):
    rc = libgenders.genders_load_data(handle, genders_file.encode())
    assert rc == 0
    yield handle


def test_get_numnodes(loaded_handle):
    """Test getting the number of nodes."""
    numnodes = libgenders.genders_getnumnodes(loaded_handle)
    assert numnodes == 2


def test_get_numattrs(loaded_handle):
    """Test getting the number of attributes."""
    numattrs = libgenders.genders_getnumattrs(loaded_handle)
    assert numattrs == 4


### Functions dealing with complex data


def test_nodelist_create_and_clear(loaded_handle):
    nodelist_ptr = nodelist_t()
    rc = libgenders.genders_nodelist_create(loaded_handle, byref(nodelist_ptr))
    assert rc == 2
    rc = libgenders.genders_nodelist_clear(loaded_handle, nodelist_ptr)
    assert rc == 0


def test_nodelist_create_and_destroy(loaded_handle):
    nodelist_ptr = nodelist_t()
    rc = libgenders.genders_nodelist_create(loaded_handle, byref(nodelist_ptr))
    assert rc == 2
    rc = libgenders.genders_nodelist_destroy(loaded_handle, nodelist_ptr)
    assert rc == 0


def test_attrlist_create_and_clear(loaded_handle):
    attrlist_ptr = attrlist_t()
    rc = libgenders.genders_attrlist_create(loaded_handle, byref(attrlist_ptr))
    assert rc == 4
    rc = libgenders.genders_attrlist_clear(loaded_handle, attrlist_ptr)
    assert rc == 0


def test_attrlist_create_and_destroy(loaded_handle):
    attrlist_ptr = attrlist_t()
    rc = libgenders.genders_attrlist_create(loaded_handle, byref(attrlist_ptr))
    assert rc == 4
    rc = libgenders.genders_attrlist_destroy(loaded_handle, attrlist_ptr)
    assert rc == 0


def test_vallist_create(loaded_handle):
    vallist_ptr = vallist_t()
    rc = libgenders.genders_vallist_create(loaded_handle, byref(vallist_ptr))
    assert rc == 4


def test_vallist_create_and_clear(loaded_handle):
    vallist_ptr = vallist_t()
    rc = libgenders.genders_vallist_create(loaded_handle, byref(vallist_ptr))
    assert rc == 4
    rc = libgenders.genders_vallist_clear(loaded_handle, vallist_ptr)
    assert rc == 0


def test_vallist_create_and_destroy(loaded_handle):
    vallist_ptr = vallist_t()
    rc = libgenders.genders_vallist_create(loaded_handle, byref(vallist_ptr))
    assert rc == 4
    rc = libgenders.genders_vallist_destroy(loaded_handle, vallist_ptr)
    assert rc == 0


def test_getnodes(loaded_handle):
    """Test getting nodes by attribute."""
    nodelist_ptr = nodelist_t()
    nodelist_cnt = libgenders.genders_nodelist_create(
        loaded_handle, byref(nodelist_ptr)
    )
    assert nodelist_cnt == 2
    rc = libgenders.genders_getnodes(
        loaded_handle, nodelist_ptr, nodelist_cnt, b"attr1", None
    )
    assert rc == 2
    assert b"node1" in nodelist_ptr
    assert b"node2" in nodelist_ptr

    nodelist_cnt = libgenders.genders_nodelist_create(
        loaded_handle, byref(nodelist_ptr)
    )
    rc = libgenders.genders_getnodes(
        loaded_handle, nodelist_ptr, nodelist_cnt, b"attr1", b"val1"
    )
    assert rc == 1
    assert b"node1" in nodelist_ptr

    nodelist = [nodelist_ptr[i].decode() for i in range(rc)]
    assert "node1" in nodelist


def test_getattr_attrs_only(loaded_handle):
    """Test getting attributes for a node."""
    attrlist_ptr = attrlist_t()
    attrlist_cnt = libgenders.genders_attrlist_create(
        loaded_handle, byref(attrlist_ptr)
    )
    rc = libgenders.genders_getattr(
        loaded_handle, attrlist_ptr, None, attrlist_cnt, b"node1"
    )
    assert rc == 2
    assert b"attr1" in attrlist_ptr
    assert b"attr2" in attrlist_ptr


def test_getattr_attrs_and_vars(loaded_handle):
    """Test getting attributes for a node."""
    attrlist_ptr = attrlist_t()
    attrlist_cnt = libgenders.genders_attrlist_create(
        loaded_handle, byref(attrlist_ptr)
    )
    vallist_ptr = vallist_t()
    vallist_cnt = libgenders.genders_vallist_create(loaded_handle, byref(vallist_ptr))
    rc = libgenders.genders_getattr(
        loaded_handle, attrlist_ptr, vallist_ptr, attrlist_cnt, b"node1"
    )
    assert rc == 2
    assert b"attr1" in attrlist_ptr
    assert b"attr2" in attrlist_ptr
    assert b"val1" in vallist_ptr
    assert b"val2" in vallist_ptr

    attrvals = {attrlist_ptr[i]: vallist_ptr[i] for i in range(rc)}
    assert attrvals == {b"attr1": b"val1", b"attr2": b"val2"}


def test_getattr_all(loaded_handle):
    attrlist_ptr = attrlist_t()
    attrlist_cnt = libgenders.genders_attrlist_create(
        loaded_handle, byref(attrlist_ptr)
    )
    rc = libgenders.genders_getattr_all(loaded_handle, attrlist_ptr, attrlist_cnt)
    assert rc == 4

    assert {"attr1", "attr2", "attr3", "attr_exists"} == {
        attrlist_ptr[i].decode() for i in range(rc)
    }


def test_is_node(loaded_handle):
    """Test checking if a node exists."""
    assert libgenders.genders_isnode(loaded_handle, b"node1") is True
    assert libgenders.genders_isnode(loaded_handle, b"nonode") is False


def test_is_attr(loaded_handle):
    """Test checking if an attribute exists."""
    assert libgenders.genders_isattr(loaded_handle, b"attr1") is True
    assert libgenders.genders_isattr(loaded_handle, b"noattr") is False


def test_is_attrval(loaded_handle):
    """Test checking if an attribute-value pair exists."""
    assert libgenders.genders_isattrval(loaded_handle, b"attr1", b"val1") is True
    assert libgenders.genders_isattrval(loaded_handle, b"attr1", b"noval") is False


def test_query(loaded_handle):
    """Test querying for nodes."""
    nodelist_ptr = nodelist_t()
    nodelist_cnt = libgenders.genders_nodelist_create(
        loaded_handle, byref(nodelist_ptr)
    )
    rc = libgenders.genders_query(loaded_handle, nodelist_ptr, nodelist_cnt, b"attr1")
    assert rc == 2
    assert {"node1", "node2"} == {nodelist_ptr[i].decode() for i in range(nodelist_cnt)}


def test_testattr(loaded_handle):
    """Test testing for an attribute on a node."""
    rc = libgenders.genders_testattr(loaded_handle, b"node1", b"attr1", None, 0)
    assert rc == 1
    rc = libgenders.genders_testattr(loaded_handle, b"node1", b"no_attr", None, 0)
    assert rc == 0


def test_testattr_with_val(loaded_handle):
    """Test testing for an attribute on a node, retrieving the value."""
    max_attr = libgenders.genders_getmaxattrlen(loaded_handle) + 1
    val = create_string_buffer(max_attr)
    rc = libgenders.genders_testattr(loaded_handle, b"node1", b"attr1", val, max_attr)
    assert rc == 1
    assert val.value.decode() == "val1"
    rc = libgenders.genders_testattr(
        loaded_handle, b"node1", b"no_such_attr", val, max_attr
    )
    assert rc == 0


def test_testattrval(loaded_handle):
    rc = libgenders.genders_testattrval(loaded_handle, b"node1", b"attr1", b"val1")
    assert rc == 1
    rc = libgenders.genders_testattrval(loaded_handle, b"node1", b"attr1", None)
    assert rc == 1
    rc = libgenders.genders_testattrval(loaded_handle, b"node1", b"attr1", b"not_val1")
    assert rc == 0
    rc = libgenders.genders_testattrval(loaded_handle, b"node1", b"no_such_attr", None)
    assert rc == 0
