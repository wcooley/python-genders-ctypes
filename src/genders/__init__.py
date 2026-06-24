#!/usr/bin/env python3

"""ctypes-based interface to the Genders library"""

__author__ = "Wil Cooley"
__email__ = "wcooley@nakedape.cc"
__license__ = "GPL2"
__version__ = "0.5.0"

from ctypes import byref, c_char_p, create_string_buffer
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


class Genders:
    _handle: genders_t = None
    genders_file: Path

    def __init__(self, genders_file: str | Path):
        """
        Initialize the Genders object with the path to the genders file.
        Note: This does not open the file or create the libgenders handle.
        Use the `Genders.open()` classmethod for a convenient factory.
        """
        self.genders_file = Path(genders_file)

    @classmethod
    def open(cls, genders_file: str | Path):
        """
        Create a Genders object, create a handle, and load data.

        Args:
            genders_file: Path to the genders database file.

        Returns:
            A new, initialized Genders object.
        """
        obj = cls(genders_file)
        obj.handle_create()
        obj.load_data(obj.genders_file)
        return obj

    def close(self):
        """Close the genders handle, freeing associated memory."""
        if self._handle is not None:
            self.handle_destroy()
            self._handle = None

    def __del__(self):
        """Ensure the handle is closed when the object is destroyed."""
        self.close()

    def handle_create(self):
        """Create the underlying libgenders handle."""
        self._handle = libgenders.genders_handle_create()

    def handle_destroy(self):
        """Destroy the underlying libgenders handle."""
        libgenders.genders_handle_destroy(self._handle)

    def load_data(self, genders_file):
        """
        Load the genders database from the given file path.

        Args:
            genders_file: Path to the genders database file.
        """
        if not isinstance(genders_file, bytes):
            genders_file = str(genders_file).encode()
        libgenders.genders_load_data(self._handle, genders_file)

    def errnum(self) -> int:
        """Return the error number for the last failed operation."""
        return libgenders.genders_errnum(self._handle)

    def strerror(self, err: int) -> str:
        """Return the string representation of a genders error number."""
        return libgenders.genders_strerror(err)

    def errormsg(self) -> str:
        """Return the error message for the last failed operation."""
        return libgenders.genders_errormsg(self._handle)

    def perror(self, msg: str | bytes | None = None):
        """
        Print the error message for the last failed operation to stderr,
        prefixed with the provided message.
        """
        libgenders.genders_perror(self._handle, msg)

    def getnumnodes(self) -> int:
        """Return the total number of nodes in the database."""
        return libgenders.genders_getnumnodes(self._handle)

    def getnumattrs(self) -> int:
        """Return the total number of unique attributes in the database."""
        return libgenders.genders_getnumattrs(self._handle)

    def getmaxattrs(self) -> int:
        """Return the maximum number of attributes any single node has."""
        return libgenders.genders_getmaxattrs(self._handle)

    def getmaxnodelen(self) -> int:
        """Return the maximum length of any node name."""
        return libgenders.genders_getmaxnodelen(self._handle)

    def getmaxattrlen(self) -> int:
        """Return the maximum length of any attribute name."""
        return libgenders.genders_getmaxattrlen(self._handle)

    def getmaxvallen(self) -> int:
        """Return the maximum length of any attribute value."""
        return libgenders.genders_getmaxvallen(self._handle)

    def get_nodelist(self) -> tuple[nodelist_t, int]:
        """Create and return a raw nodelist_t pointer and its size."""
        nodelist_ptr = nodelist_t()
        nodelist_cnt = libgenders.genders_nodelist_create(
            self._handle, byref(nodelist_ptr)
        )
        return nodelist_ptr, nodelist_cnt

    def clear_nodelist(self, nodelist: nodelist_t):
        """Clear a nodelist."""
        libgenders.genders_nodelist_clear(self._handle, nodelist)

    def get_attrlist(self) -> tuple[attrlist_t, int]:
        """Create and return a raw attrlist_t pointer and its size."""
        attrlist_ptr = attrlist_t()
        attrlist_cnt = libgenders.genders_attrlist_create(
            self._handle, byref(attrlist_ptr)
        )
        return attrlist_ptr, attrlist_cnt

    def clear_attrlist(self, attrlist: attrlist_t):
        """Clear an attrlist."""
        libgenders.genders_attrlist_clear(self._handle, attrlist)

    def get_vallist(self) -> tuple[vallist_t, int]:
        """Create and return a raw vallist_t pointer and its size."""
        vallist_ptr = vallist_t()
        vallist_cnt = libgenders.genders_vallist_create(
            self._handle, byref(vallist_ptr)
        )
        return vallist_ptr, vallist_cnt

    def clear_vallist(self, vallist: vallist_t):
        """Clear a vallist."""
        libgenders.genders_vallist_clear(self._handle, vallist)

    def nodelist_destroy(self, node_list: nodelist_t):
        """Destroy a nodelist."""
        libgenders.genders_nodelist_destroy(self._handle, node_list)

    def attrlist_destroy(self, attr_list: attrlist_t):
        """Destroy an attrlist."""
        libgenders.genders_attrlist_destroy(self._handle, attr_list)

    def vallist_destroy(self, val_list: vallist_t):
        """Destroy a vallist."""
        libgenders.genders_vallist_destroy(self._handle, val_list)

    def getnodename(self) -> str:
        """
        Get a single node name. Note: This is likely not the desired
        function for iteration. Use `getnodes` instead.
        """
        bufsz = self.getmaxnodelen() + 1
        node = c_char_p(bufsz)
        libgenders.genders_getnodename(self._handle, node, bufsz)
        return node.value.decode()

    def getnodes(self, attr: str | bytes = None, val: str | bytes = None) -> list[str]:
        """
        Get a list of hostnames matching an attribute and optional value.

        Args:
            attr: The attribute to search for.
            val: An optional value for the attribute.

        Returns:
            A list of node names.
        """
        attr = ensure_bytes_maybe(attr)
        val = ensure_bytes_maybe(val)

        nodelist_ptr, nodelist_cnt = self.get_nodelist()
        rc = libgenders.genders_getnodes(
            self._handle, nodelist_ptr, nodelist_cnt, attr, val
        )
        return [ensure_str_maybe(nodelist_ptr[i]) for i in range(rc)]

    def getattr(self, node: str | bytes) -> dict[str | None, str | None]:
        """
        Get a dictionary of all attribute-value pairs for a given node.

        Args:
            node: The node name to look up.

        Returns:
            A dictionary of attributes and their values.
        """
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

    def getattrs_only(self, node: str | bytes) -> set[str]:
        """
        Get a set of all attributes for a given node.

        Args:
            node: The node name to look up.

        Returns:
            A set of attribute names.
        """
        node = ensure_bytes_maybe(node)
        attrlist_ptr, attrlist_cnt = self.get_attrlist()
        rc = libgenders.genders_getattr(
            self._handle, attrlist_ptr, None, attrlist_cnt, node
        )
        return {ensure_str_maybe(attrlist_ptr[i]) for i in range(rc)}

    def getattr_all(self) -> set[str]:
        """
        Get a set of all unique attributes in the genders database.

        Returns:
            A set of all attribute names.
        """
        attrlist_ptr, attrlist_cnt = self.get_attrlist()
        rc = libgenders.genders_getattr_all(self._handle, attrlist_ptr, attrlist_cnt)
        return {ensure_str_maybe(attrlist_ptr[i]) for i in range(rc)}

    def testattr(self, node: str | bytes, attr: str | bytes) -> str | None:
        """
        Check if a node has an attribute and return the attribute's value.

        Args:
            node: The node name.
            attr: The attribute name.

        Returns:
            The attribute's value as a string if it exists, otherwise None.
        """
        node = ensure_bytes_maybe(node)
        attr = ensure_bytes_maybe(attr)
        max_attr = self.getmaxattrlen() + 1
        val = create_string_buffer(max_attr)
        rc = libgenders.genders_testattr(self._handle, node, attr, val, max_attr)
        if rc == 1:
            return val.value.decode()
        else:
            return None

    def testattrval(
        self, node: str | bytes, attr: str | bytes, val: str | bytes = None
    ) -> bool:
        """
        Check if a node has a specific attribute-value pair.

        Args:
            node: The node name.
            attr: The attribute name.
            val: The attribute value.

        Returns:
            True if the attribute-value pair exists, False otherwise.
        """
        node = ensure_bytes_maybe(node)
        attr = ensure_bytes_maybe(attr)
        val = ensure_bytes_maybe(val)
        rc = libgenders.genders_testattrval(self._handle, node, attr, val)
        return rc == 1

    def isnode(self, node: str | bytes) -> bool:
        """
        Check if a node exists in the database.

        Args:
            node: The node name.

        Returns:
            True if the node exists, False otherwise.
        """
        node = ensure_bytes_maybe(node)
        return libgenders.genders_isnode(self._handle, node)

    def isattr(self, attr: str | bytes) -> bool:
        """
        Check if an attribute exists anywhere in the database.

        Args:
            attr: The attribute name.

        Returns:
            True if the attribute exists, False otherwise.
        """
        attr = ensure_bytes_maybe(attr)
        return libgenders.genders_isattr(self._handle, attr)

    def isattrval(self, attr: str | bytes, val: str | bytes) -> bool:
        """
        Check if an attribute-value pair exists for any node.

        Args:
            attr: The attribute name.
            val: The attribute value.

        Returns:
            True if the pair exists, False otherwise.
        """
        attr = ensure_bytes_maybe(attr)
        val = ensure_bytes_maybe(val)
        return libgenders.genders_isattrval(self._handle, attr, val)

    def query(self, query: str | bytes) -> list[str]:
        """
        Perform a genders query and return a list of matching nodes.

        Args:
            query: The genders query string.

        Returns:
            A list of matching node names.
        """
        query = ensure_bytes_maybe(query)
        nodelist_ptr, nodelist_cnt = self.get_nodelist()
        rc = libgenders.genders_query(self._handle, nodelist_ptr, nodelist_cnt, query)
        return [nodelist_ptr[i].decode() for i in range(rc)]
