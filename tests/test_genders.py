#!/usr/bin/env python3

import pytest

import genders
from genders import Genders


def test_init_open_close(genders_file):
    obj = Genders.open(genders_file)
    assert obj
    obj.close()
    assert obj._handle is None


@pytest.fixture
def genders_db(genders_file):
    obj = Genders.open(genders_file)
    yield obj
    obj.close()


def test_error_parse(genders_file_dup_attr):
    with pytest.raises(genders.ErrParse):
        Genders.open(genders_file_dup_attr)


def test_error_missing_file():
    with pytest.raises(genders.ErrOpen):
        Genders.open("does-not-exist")


def test_error_isloaded(genders_db, genders_file):
    with pytest.raises(genders.ErrIsLoaded):
        genders_db.load_data(genders_file)


def test_counts(genders_db):
    assert genders_db.getnumnodes() == 2
    assert genders_db.getnumattrs() == 4
    assert genders_db.getmaxattrs() == 4
    assert genders_db.getmaxnodelen() == 10
    assert genders_db.getmaxattrlen() == 11
    assert genders_db.getmaxvallen() == 4


def test_isnode(genders_db):
    assert type(genders_db.isnode("node1")) is bool
    assert genders_db.isnode("node1")
    assert not genders_db.isnode("Xnode1")


def test_isattr(genders_db):
    assert type(genders_db.isattr("attr1")) is bool
    assert genders_db.isattr("attr1")
    assert not genders_db.isattr("Xattr1")


def test_isattrval(genders_db):
    assert type(genders_db.isattrval("attr1", "val1")) is bool
    assert genders_db.isattrval("attr1", "val1")
    assert not genders_db.isattrval("attr1", "Xval1")
    assert not genders_db.isattrval("Xattr1", "val1")


def test_query1(genders_db):
    assert genders_db.query("attr1=val1") == ["node1"]


def test_query_null(genders_db):
    assert set(genders_db.query(None)) == {"node1", "node2"}


def test_getnodes_all(genders_db):
    assert set(genders_db.getnodes()) == {"node1", "node2"}


def test_getnodes_attr(genders_db):
    assert genders_db.getnodes("attr2") == ["node1"]


def test_getnodes_attrval(genders_db):
    assert genders_db.getnodes("attr1", "val3") == ["node2"]


def test_getnodes_attrval_nomatch(genders_db):
    assert genders_db.getnodes("noattr", "noval") == []


def test_getattr_attrs_and_vals(genders_db):
    assert genders_db.getattr("node1") == {"attr1": "val1", "attr2": "val2"}


def test_getattrs_only(genders_db):
    assert genders_db.getattrs_only("node1") == {"attr1", "attr2"}

def test_getattr_all(genders_db):
    assert genders_db.getattr_all() == { "attr1", "attr2", "attr3", "attr_exists"}


def test_testattr(genders_db):
    assert genders_db.testattr("node1", "attr1") == "val1"
    assert bool(genders_db.testattr("node1", "attr1"))

    assert genders_db.testattr("node1", "no_such_attr") is None
    assert not bool(genders_db.testattr("node1", "no_such_attr"))


def test_testattrval(genders_db):
    assert genders_db.testattrval("node1", "attr1", "val1")
    assert genders_db.testattrval("node1", "attr1")
    assert not genders_db.testattrval("node1", "attr1", "not_val1")
    assert not genders_db.testattrval("node1", "no_such_attr")

