from collections import OrderedDict
from threading import Lock
from time import monotonic

from flask import current_app, g, request


PUBLIC_ENDPOINTS = {
    "award_page_api.get_award_page",
    "base_api.get_header_items",
    "contact_api.get_contact",
    "event_api.get_events_page",
    "event_api.get_event_categories",
    "forum_page_api.get_forum_page",
    "founder_page_api.get_founder_page",
    "home_api.get",
    "introduce_api.get",
    "project_page_api.get_page",
    "site_api.get_settings",
    "training_page_api.get_training_page",
}
CACHE_SECONDS = 30
MAX_ENTRIES = 128
MAX_RESPONSE_BYTES = 256 * 1024


def init_public_response_cache(app):
    entries = OrderedDict()
    lock = Lock()
    generation = 0

    @app.before_request
    def read_cached_response():
        if (
            request.method not in {"GET", "HEAD"}
            or request.endpoint not in PUBLIC_ENDPOINTS
            or request.query_string
            or request.headers.get("Authorization")
            or "admin_token" in request.cookies
            or "admin_refresh_token" in request.cookies
        ):
            return None

        key = (request.endpoint, tuple(sorted(request.view_args.items())))
        with lock:
            g.public_cache_request = (key, generation)
            cached = entries.get(key)
            if cached is None:
                return None
            expires, body, headers = cached
            if expires <= monotonic():
                del entries[key]
                return None
            entries.move_to_end(key)

        g.public_cache_hit = True
        return current_app.response_class(body, headers=headers.copy())

    @app.after_request
    def cache_public_response(response):
        nonlocal generation
        if (
            request.method in {"POST", "PUT", "PATCH", "DELETE"}
            and request.blueprint != "auth_api"
            and 200 <= response.status_code < 300
        ):
            with lock:
                generation += 1
                entries.clear()
            return response

        cache_request = g.get("public_cache_request")
        if (
            cache_request is None
            or response.status_code != 200
            or not response.is_json
            or response.is_streamed
            or "Set-Cookie" in response.headers
            or response.cache_control.no_store
        ):
            return response

        if not g.get("public_cache_hit"):
            body = response.get_data()
            if len(body) > MAX_RESPONSE_BYTES:
                return response

            response.cache_control.private = True
            response.cache_control.no_cache = True
            response.vary.update(("Authorization", "Cookie"))
            response.add_etag()

            key, read_generation = cache_request
            with lock:
                # An update may have committed while this request was reading the database.
                if read_generation == generation:
                    entries[key] = (monotonic() + CACHE_SECONDS, body, response.headers.copy())
                    entries.move_to_end(key)
                    if len(entries) > MAX_ENTRIES:
                        entries.popitem(last=False)

        return response.make_conditional(request)
