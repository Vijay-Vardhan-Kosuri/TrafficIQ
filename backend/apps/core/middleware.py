"""Request context middleware for audit logging."""

import threading

_request_local = threading.local()


def get_current_request_meta():
    """Return current request IP and user-agent for audit logging."""
    return {
        "ip_address": getattr(_request_local, "ip_address", None),
        "user_agent": getattr(_request_local, "user_agent", ""),
    }


class RequestAuditMiddleware:
    """Capture request metadata safely per thread for audit trails."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        xff = request.META.get("HTTP_X_FORWARDED_FOR")
        ip = xff.split(",")[0].strip() if xff else request.META.get("REMOTE_ADDR")
        _request_local.ip_address = ip
        _request_local.user_agent = request.META.get("HTTP_USER_AGENT", "")[:255]
        try:
            response = self.get_response(request)
        finally:
            _request_local.ip_address = None
            _request_local.user_agent = ""
        return response
