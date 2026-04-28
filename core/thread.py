# ------------------------------------------------------------
# Import Section
# ------------------------------------------------------------
# Python
#from concurrent.futures import ProcessPoolExecutor
from logging import DEBUG, getLogger

# tornado
from tornado import ioloop


# ------------------------------------------------------------
# Variable Section
# ------------------------------------------------------------
LOG = getLogger(__name__)


# ------------------------------------------------------------
# Function Section
# ------------------------------------------------------------
def Threading(request):

    import functools

    @functools.wraps(request)
    async def Process(handler, *args):
        if LOG.getEffectiveLevel() == DEBUG:
            LOG.debug((handler, args))

        loop = ioloop.IOLoop.current()
        return await loop.run_in_executor(None, request, handler, *args)
#        return await loop.run_in_executor(ProcessPoolExecutor(), request, handler, *args)

    return Process
