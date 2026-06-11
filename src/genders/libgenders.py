import sys
if sys.version_info[0] < 3 and sys.version_info[1] < 5:
    raise NotImplementedError('This module requires Python 2.5 or later')

import ctypes
from ctypes import CDLL, c_char_p, pointer, byref
from ctypes.util import find_library
from ctypes import *

genders_library_file = find_library('genders')

if not genders_library_file:
    raise NotImplementedError('Unable to find genders library')

libgenders = CDLL(genders_library_file)

# Argument types
libgenders.genders_load_data.argtypes = [c_void_p, c_char_p]
libgenders.genders_isnode.argtypes = [c_void_p, c_char_p]
libgenders.genders_isattr.argtypes = [c_void_p, c_char_p]
libgenders.genders_isattrval.argtypes = [c_void_p, c_char_p]

# Non-int return types
libgenders.genders_handle_create.restype = c_void_p
libgenders.genders_strerror.restype = c_char_p
libgenders.genders_errormsg.restype = c_char_p

libgenders.genders_isattr.restype = c_bool
libgenders.genders_isnode.restype = c_bool
libgenders.genders_isattrval.restype = c_bool

libgenders.genders_perror.restype = None

# ctypes errcheck {{{
def errcheck(result, func, args):
    """ errcheck for functions that return less-than-zero on error """
    if result < 0:
        handle = args[0]
        errnum = libgenders.genders_errnum(handle)
        errmsg = libgenders.genders_errormsg(handle)
        errmsg += " from func " + func.__name__
        raise errnum_exceptions[errnum](errmsg)
    return args

# Circular dependency: We need a handle to process the error, so we deal with
# handle_create where we use it. Likewise for errnum, strerror, errmsg, perror.
libgenders.genders_handle_destroy.errcheck = errcheck
libgenders.genders_load_data.errcheck = errcheck
libgenders.genders_getnumnodes.errcheck = errcheck
libgenders.genders_getnumattrs.errcheck = errcheck
libgenders.genders_getmaxattrs.errcheck = errcheck
libgenders.genders_getmaxnodelen.errcheck = errcheck
libgenders.genders_getmaxattrlen.errcheck = errcheck
libgenders.genders_getmaxvallen.errcheck = errcheck
libgenders.genders_nodelist_create.errcheck = errcheck
libgenders.genders_nodelist_clear.errcheck = errcheck
libgenders.genders_nodelist_destroy.errcheck = errcheck
libgenders.genders_attrlist_create.errcheck = errcheck
libgenders.genders_attrlist_clear.errcheck = errcheck
libgenders.genders_attrlist_destroy.errcheck = errcheck
libgenders.genders_vallist_create.errcheck = errcheck
libgenders.genders_vallist_clear.errcheck = errcheck
libgenders.genders_vallist_destroy.errcheck = errcheck
libgenders.genders_getnodename.errcheck = errcheck
libgenders.genders_getnodes.errcheck = errcheck
libgenders.genders_getattr.errcheck = errcheck
libgenders.genders_getattr_all.errcheck = errcheck
libgenders.genders_testattr.errcheck = errcheck
libgenders.genders_testattrval.errcheck = errcheck
libgenders.genders_isnode.errcheck = errcheck
libgenders.genders_isattr.errcheck = errcheck
libgenders.genders_isattrval.errcheck = errcheck
libgenders.genders_index_attrvals.errcheck = errcheck
libgenders.genders_query.errcheck = errcheck
libgenders.genders_testquery.errcheck = errcheck
libgenders.genders_parse.errcheck = errcheck

def errcheck_null(result, func, args):
    if not result:
        raise Exception("Error allocating memory in " + func.__name__ )
    return args

libgenders.genders_handle_create.errcheck = errcheck_null

# }}} errcheck
