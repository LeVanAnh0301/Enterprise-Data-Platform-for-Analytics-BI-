# Python
import base64
import pickle
import uuid
from collections import OrderedDict
from logging import DEBUG, getLogger


# ------------------------------------------------------------
# Variable Section
# ------------------------------------------------------------
LOG = getLogger(__name__)


# ------------------------------------------------------------
# Function Section
# ------------------------------------------------------------
def encode_data(items):
    if LOG.getEffectiveLevel() == DEBUG:
        LOG.debug(items)

    if items:
        return base64.encodebytes(pickle.dumps(items))
    return ''


def decode_data(data):
    if LOG.getEffectiveLevel() == DEBUG:
        LOG.debug(data)

    if data:
        return pickle.loads(base64.decodebytes(data))
    return None


def Session(request):

    COOKIE_SESSION_ID = '_sid'

    import functools

    @functools.wraps(request)
    def Process(handler, *args):
        if LOG.getEffectiveLevel() == DEBUG:
            LOG.debug((handler, args))

        cache = handler.get_session().get_cache().cache

        session_id = handler.get_secure_cookie(handler.name_cookie_session_id())
        if session_id:
            session_id = session_id.decode()

        item = None
        data = SessionDict()
        if session_id:
            item = decode_data(cache.get(session_id))
            if item:
                data.update(item)
            else:
                handler.clear_cookie(handler.name_cookie_session_id())
        else:
            session_id = str(uuid.uuid4())
            handler.clear_cookie(handler.name_cookie_session_id())
        data.id = session_id

        handler.__setattr__('session', data)

        result = request(handler, *args)

        if data.kill:
            if LOG.getEffectiveLevel() == DEBUG:
                LOG.debug((data.id,))

            handler.clear_cookie(handler.name_cookie_session_id())
            cache.delete(session_id)
        else:
            if LOG.getEffectiveLevel() == DEBUG:
                LOG.debug((data.id, data))

            cache.set(data.id, encode_data(data))
            cache.expire(data.id, handler.get_expire())

            handler.set_secure_cookie(handler.name_cookie_session_id(), data.id)
        return result
    return Process


# ------------------------------------------------------------
# Class Section
# ------------------------------------------------------------
class SessionDict(OrderedDict):
    def __init__(self, session_id=None):
        super().__init__()

        self.id = session_id
        self.kill = False

    def destroy(self):
        self.clear()
        self.kill = True
