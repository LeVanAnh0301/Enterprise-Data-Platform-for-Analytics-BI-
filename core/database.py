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
def Database(request):

    import functools

    @functools.wraps(request)
    def Process(handler, *args):
        if LOG.getEffectiveLevel() == DEBUG:
            LOG.debug((handler, args))

        db = handler.get_database().get_session()

        handler.__setattr__('database', db)

        try:
            result = request(handler, *args)
        except Exception as ex:
            LOG.error(ex)
            raise ex
        finally:
            try:
                if db:
                    db.rollback()
            except Exception:
                pass
            try:
                if db:
                    db.close()
            except Exception:
                pass

        return result
    return Process

