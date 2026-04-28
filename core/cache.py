# ------------------------------------------------------------
# Import Section
# ------------------------------------------------------------
# Python
from logging import DEBUG, getLogger


# ------------------------------------------------------------
# Variable Section
# ------------------------------------------------------------
LOG = getLogger(__name__)


# ------------------------------------------------------------
# Function Section
# ------------------------------------------------------------
def Cache(request):

    import functools

    @functools.wraps(request)
    def Process(handler, *args):
        if LOG.getEffectiveLevel() == DEBUG:
            LOG.debug((handler, args))
        cache = handler.get_cache()
        handler.__setattr__('cache', cache)
        result = request(handler, *args)
        return result
    return Process
