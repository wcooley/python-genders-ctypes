errnum_exceptions = [None]


# These are ordered so that each index corresponds with the errnum
class ErrNullHandle(Exception):
    pass


errnum_exceptions.append(ErrNullHandle)


class ErrOpen(Exception):
    pass


errnum_exceptions.append(ErrOpen)


class ErrRead(Exception):
    pass


errnum_exceptions.append(ErrRead)


class ErrParse(Exception):
    pass


errnum_exceptions.append(ErrParse)


class ErrNotLoaded(Exception):
    pass


errnum_exceptions.append(ErrNotLoaded)


class ErrIsLoaded(Exception):
    pass


errnum_exceptions.append(ErrIsLoaded)


class ErrOverflow(Exception):
    pass


errnum_exceptions.append(ErrOverflow)


class ErrParameters(Exception):
    pass


errnum_exceptions.append(ErrParameters)


class ErrNullPtr(Exception):
    pass


errnum_exceptions.append(ErrNullPtr)


class ErrNotFound(Exception):
    pass


errnum_exceptions.append(ErrNotFound)


class ErrOutMem(Exception):
    pass


errnum_exceptions.append(ErrOutMem)


class ErrSyntax(Exception):
    pass


errnum_exceptions.append(ErrSyntax)


class ErrMagic(Exception):
    pass


errnum_exceptions.append(ErrMagic)


class ErrInternal(Exception):
    pass


errnum_exceptions.append(ErrInternal)


class ErrNumrange(Exception):
    pass


errnum_exceptions.append(ErrNumrange)
