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
def Storage(request):

    import functools

    @functools.wraps(request)
    def Process(handler, *args):
        if LOG.getEffectiveLevel() == DEBUG:
            LOG.debug((handler, args))

        storage = handler.get_storage()

        handler.__setattr__('storage', storage)

        result = request(handler, *args)


        return result
    return Process