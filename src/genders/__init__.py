#!/usr/bin/env python3

"""ctypes-based interface to the Genders library"""

__author__ = "Wil Cooley"
__email__ = "wcooley@nakedape.cc"
__license__ = "GPL2"
__version__ = "0.5.0"

from ctypes import byref, c_char_p, create_string_buffer, pointer
from pathlib import Path

from genders.exceptions import *
from genders.libgenders import (
    attrlist_t,
    genders_t,
    libgenders,
    nodelist_t,
    vallist_t,
)


def ensure_bytes_maybe(param: str | bytes | None) -> bytes | None:
    """Ensure that `param` is bytes or None."""
    if param is None or type(param) is bytes:
        return param
    if type(param) is str:
        param = param.encode()
    else:
        raise ValueError("`param` must be bytes, str or None")
    return param


def ensure_str_maybe(param: str | bytes | None) -> str | None:
    """Ensure that `param` is str or None."""
    if param is None or type(param) is str:
        return param
    if type(param) is bytes:
        param = param.decode()
    else:
        raise ValueError("`param` must be bytes, str or None")
    return param


class Genders(object):
    _handle: genders_t = None
    genders_file: Path

    def __init__(self, genders_file: str | Path):
        self.genders_file = Path(genders_file)

    @classmethod
    def open(cls, genders_file: str | Path):
        obj = cls(genders_file)
        obj.handle_create()
        obj.load_data(obj.genders_file)
        return obj

    def close(self):
        if self._handle is not None:
            self.handle_destroy()
            self._handle = None

    def __del__(self):
        self.close()

    def handle_create(self):
        self._handle = libgenders.genders_handle_create()

    def handle_destroy(self):
        libgenders.genders_handle_destroy(self._handle)

    def load_data(self, genders_file):
        if type(genders_file) != bytes:
            genders_file = str(genders_file).encode()
        libgenders.genders_load_data(self._handle, genders_file)

    def errnum(self):
        return libgenders.genders_errnum(self._handle)

    def strerror(self, err):
        return libgenders.genders_strerror(err)

    def errormsg(self):
        return libgenders.genders_errormsg(self._handle)

    def perror(self, msg=None):
        libgenders.genders_perror(self._handle, msg)

    def getnumnodes(self):
        return libgenders.genders_getnumnodes(self._handle)

    def getnumattrs(self):
        return libgenders.genders_getnumattrs(self._handle)

    def getmaxattrs(self):
        return libgenders.genders_getmaxattrs(self._handle)

    def getmaxnodelen(self):
        return libgenders.genders_getmaxnodelen(self._handle)

    def getmaxattrlen(self):
        return libgenders.genders_getmaxattrlen(self._handle)

    def getmaxvallen(self):
        return libgenders.genders_getmaxvallen(self._handle)

    def get_nodelist(self) -> tuple[nodelist_t, int]:
        nodelist_ptr = nodelist_t()
        nodelist_cnt = libgenders.genders_nodelist_create(
            self._handle, byref(nodelist_ptr)
        )
        return nodelist_ptr, nodelist_cnt

    def clear_nodelist(self, nodelist):
        libgenders.genders_nodelist_clear(self._handle, nodelist)

    def get_attrlist(self) -> tuple[attrlist_t, int]:
        attrlist_ptr = attrlist_t()
        attrlist_cnt = libgenders.genders_attrlist_create(
            self._handle, byref(attrlist_ptr)
        )
        return attrlist_ptr, attrlist_cnt

    def clear_attrlist(self, attrlist):
        libgenders.genders_attrlist_clear(self._handle, attrlist)

    def get_vallist(self) -> tuple[vallist_t, int]:
        vallist_ptr = vallist_t()
        vallist_cnt = libgenders.genders_vallist_create(
            self._handle, byref(vallist_ptr)
        )
        return vallist_ptr, vallist_cnt

    def clear_vallist(self, vallist):
        libgenders.genders_vallist_clear(self._handle, vallist)

    def nodelist_destroy(self, node_list):
        libgenders.genders_nodelist_destroy(self._handle, node_list)

    def attrlist_destroy(self, attr_list):
        libgenders.genders_attrlist_destroy(self._handle, attr_list)

    def vallist_destroy(self, val_list):
        libgenders.genders_vallist_destroy(self._handle, val_list)

    def getnodename(self):
        bufsz = self.getmaxnodelen() + 1
        node = c_char_p(bufsz)
        libgenders.genders_getnodename(self._handle, node, bufsz)
        return node

    def getnodes(self, attr=None, val=None) -> list[str]:
        attr = ensure_bytes_maybe(attr)
        val = ensure_bytes_maybe(val)

        nodelist_ptr, nodelist_cnt = self.get_nodelist()
        rc = libgenders.genders_getnodes(
            self._handle, nodelist_ptr, nodelist_cnt, attr, val
        )
        return [ensure_str_maybe(nodelist_ptr[i]) for i in range(rc)]

    def getattr(self, node=None) -> dict[str | None, str | None]:
        node = ensure_bytes_maybe(node)
        attrlist_ptr, attrlist_cnt = self.get_attrlist()
        vallist_ptr, _ = self.get_vallist()
        rc = libgenders.genders_getattr(
            self._handle, attrlist_ptr, vallist_ptr, attrlist_cnt, node
        )
        return {
            ensure_str_maybe(attrlist_ptr[i]): ensure_str_maybe(vallist_ptr[i])
            for i in range(rc)
        }

    def getattrs_only(self, node=None) -> set(str):
        node = ensure_bytes_maybe(node)
        attrlist_ptr, attrlist_cnt = self.get_attrlist()
        rc = libgenders.genders_getattr(
            self._handle, attrlist_ptr, None, attrlist_cnt, node
        )
        return {ensure_str_maybe(attrlist_ptr[i]) for i in range(rc)}

    def getattr_all(self) -> set(str):
        attrlist_ptr, attrlist_cnt = self.get_attrlist()
        rc = libgenders.genders_getattr_all(self._handle, attrlist_ptr, attrlist_cnt)
        return {ensure_str_maybe(attrlist_ptr[i]) for i in range(rc)}

    def testattr(self, node, attr) -> str | None:
        """Returns the value of the attr for the node.

        Unlike the C library, this always requests the value of the attribute
        and returns the value or None, which can be cast to bool easily enough.
        """
        node = ensure_bytes_maybe(node)
        attr = ensure_bytes_maybe(attr)
        max_attr = self.getmaxattrlen() + 1
        val = create_string_buffer(max_attr)
        rc = libgenders.genders_testattr(self._handle, node, attr, val, max_attr)
        if rc == 1:
            return val.value.decode()
        else:
            return

    def testattrval(self, node, attr, val=None) -> bool:
        node = ensure_bytes_maybe(node)
        attr = ensure_bytes_maybe(attr)
        val = ensure_bytes_maybe(val)
        rc = libgenders.genders_testattrval(self._handle, node, attr, val)
        return rc == 1

    def isnode(self, node):
        node = ensure_bytes_maybe(node)
        return libgenders.genders_isnode(self._handle, node)

    def isattr(self, attr):
        attr = ensure_bytes_maybe(attr)
        return libgenders.genders_isattr(self._handle, attr)

    def isattrval(self, attr, val):
        attr = ensure_bytes_maybe(attr)
        val = ensure_bytes_maybe(val)
        return libgenders.genders_isattrval(self._handle, attr, val)

    def query(self, query):
        query = ensure_bytes_maybe(query)
        nodelist_ptr = nodelist_t()
        nodelist_cnt = libgenders.genders_nodelist_create(
            self._handle, byref(nodelist_ptr)
        )
        rc = libgenders.genders_query(self._handle, nodelist_ptr, nodelist_cnt, query)
        return [nodelist_ptr[i].decode() for i in range(rc)]
