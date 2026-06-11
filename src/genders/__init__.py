#!/usr/bin/env python3

""" ctypes-based interface to the Genders library """

__author__ = 'Wil Cooley'
__email__ = 'wcooley@nakedape.cc'
__license__ = 'GPL2'
__version__ = '0.5.0'

from ctypes import c_char_p, pointer, byref

from genders.exceptions import *
from genders.libgenders import libgenders

class Genders(object):
    def __init__(self, genders_file=None, no_auto=False):

        if not no_auto:
            self.handle_create()
            self.load_data(genders_file)

    def handle_create(self):
        self._handle = libgenders.genders_handle_create()

    def handle_destroy(self):
        libgenders.genders_handle_destroy(self._handle)

    def load_data(self, genders_file=None):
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

    def _list_create(self, create_func):
        clist = pointer(c_char_p(0))
        create_func(self._handle, byref(clist))
        return clist

    def nodelist_create(self):
        return self._list_create(libgenders.genders_nodelist_create)

    def nodelist_clear(self, node_list):
        libgenders.genders_nodelist_clear(self._handle, node_list)

    def nodelist_destroy(self, node_list):
        libgenders.genders_nodelist_destroy(self._handle, node_list)

    def attrlist_create(self):
        return self._list_create(libgenders.genders_attrlist_create)

    def attrlist_clear(self, attr_list):
        libgenders.genders_attrlist_clear(self._handle, attr_list)

    def attrlist_destroy(self, attr_list):
         libgenders.genders_attrlist_destroy(self._handle, attr_list)

    def vallist_create(self):
        return self._list_create(libgenders.genders_vallist_create)

    def vallist_clear(self, val_list):
        libgenders.genders_vallist_clear(self._handle, val_list)

    def vallist_destroy(self, val_list):
        libgenders.genders_vallist_destroy(self._handle, val_list)

    def getnodename(self):
        bufsz = self.getmaxnodelen()+1
        node = c_char_p(bufsz)
        libgenders.genders_getnodename(self._handle, node, bufsz)
        return node

    def getnodes(self, attr=None, val=None, node_list=None):
        if not node_list:
            node_list = self.nodelist_create()
            node_list_destroy = True
        else:
            node_list_destroy = False

        ret = libgenders.genders_getnodes(self._handle, node_list, self.getnumnodes(), attr, val)

        if ret < 0:
            raise errnum_exceptions[self.errnum()]()

        pylist = node_list[0:ret]
        if node_list_destroy:
            self.nodelist_destroy(node_list)
        return pylist

    # def getattr
    # def getattr_all
    # def testattr
    # def testattrval

    def isnode(self, node=None):
        return libgenders.genders_isnode(self._handle, node)

    def isattr(self, attr=None):
        return libgenders.genders_isattr(self._handle, attr)

    def isattrval(self, attr=None, val=None):
        return libgenders.genders_isattrval(self._handle, attr, val)

    # def index_attrvals

    def query(self, query_str):
        node_list = self.nodelist_create()
        query_ret = libgenders.genders_query(self._handle, node_list, self.getnumnodes(), query_str)

        pylist = node_list[0:query_ret]
        self.nodelist_destroy(node_list)
        return pylist

    # def testquery
    # def parse
