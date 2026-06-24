from ctypes import (
    CDLL,
    POINTER,
    c_bool,
    c_char_p,
    c_int,
    c_void_p,
)
from ctypes.util import find_library

from genders.exceptions import errnum_exceptions

genders_library_file = find_library("genders")

if not genders_library_file:
    raise NotImplementedError("Unable to find genders library")

libgenders = CDLL(genders_library_file)

# Define opaque handle
genders_t = c_void_p

nodelist_t = POINTER(c_char_p)
attrlist_t = POINTER(c_char_p)
vallist_t = POINTER(c_char_p)


# Define function prototypes
def define_prototype(func, restype, *argtypes):
    """Helper to define function prototypes."""
    func.restype = restype
    func.argtypes = argtypes


define_prototype(libgenders.genders_handle_create, genders_t)
define_prototype(libgenders.genders_handle_destroy, c_int, genders_t)
define_prototype(libgenders.genders_load_data, c_int, genders_t, c_char_p)
define_prototype(libgenders.genders_strerror, c_char_p, c_int)
define_prototype(libgenders.genders_errnum, c_int, genders_t)
define_prototype(libgenders.genders_errormsg, c_char_p, genders_t)
define_prototype(libgenders.genders_getnumnodes, c_int, genders_t)
define_prototype(libgenders.genders_getnumattrs, c_int, genders_t)
define_prototype(libgenders.genders_getmaxattrs, c_int, genders_t)
define_prototype(libgenders.genders_getmaxnodelen, c_int, genders_t)
define_prototype(libgenders.genders_getmaxattrlen, c_int, genders_t)
define_prototype(libgenders.genders_getmaxvallen, c_int, genders_t)
define_prototype(
    libgenders.genders_nodelist_create, c_int, genders_t, POINTER(nodelist_t)
)
define_prototype(libgenders.genders_nodelist_clear, c_int, genders_t, nodelist_t)
define_prototype(libgenders.genders_nodelist_destroy, c_int, genders_t, nodelist_t)
define_prototype(
    libgenders.genders_attrlist_create, c_int, genders_t, POINTER(attrlist_t)
)
define_prototype(libgenders.genders_attrlist_clear, c_int, genders_t, attrlist_t)
define_prototype(libgenders.genders_attrlist_destroy, c_int, genders_t, attrlist_t)
define_prototype(
    libgenders.genders_vallist_create, c_int, genders_t, POINTER(vallist_t)
)
define_prototype(libgenders.genders_vallist_clear, c_int, genders_t, vallist_t)
define_prototype(libgenders.genders_vallist_destroy, c_int, genders_t, vallist_t)
define_prototype(
    libgenders.genders_getnodes, c_int, genders_t, nodelist_t, c_int, c_char_p, c_char_p
)
define_prototype(
    libgenders.genders_getattr,
    c_int,
    genders_t,
    attrlist_t,
    vallist_t,
    c_int,
    c_char_p,
)
define_prototype(
    libgenders.genders_getattr_all,
    c_int,
    genders_t,
    attrlist_t,
    c_int,
)
define_prototype(
    libgenders.genders_testattr, c_int, genders_t, c_char_p, c_char_p, c_char_p, c_int
)
define_prototype(
    libgenders.genders_testattrval, c_int, genders_t, c_char_p, c_char_p, c_char_p
)
define_prototype(
    libgenders.genders_query, c_int, genders_t, nodelist_t, c_int, c_char_p
)
define_prototype(libgenders.genders_isnode, c_bool, genders_t, c_char_p)
define_prototype(libgenders.genders_isattr, c_bool, genders_t, c_char_p)
define_prototype(libgenders.genders_isattrval, c_bool, genders_t, c_char_p, c_char_p)


def errcheck(result, func, args):
    """errcheck for functions that return less-than-zero on error"""
    if result < 0:
        handle = args[0]
        errnum = libgenders.genders_errnum(handle)
        errmsg = libgenders.genders_errormsg(handle).decode()
        errmsg += " from func " + func.__name__
        raise errnum_exceptions[errnum](errmsg)
    return args


def errcheck_null(result, func, args):
    if not result:
        raise Exception("Error allocating memory in " + func.__name__)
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

libgenders.genders_handle_create.errcheck = errcheck_null
