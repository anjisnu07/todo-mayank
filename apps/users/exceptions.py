from django.core.exceptions import PermissionDenied
from django.http import Http404
from rest_framework import status
from rest_framework.exceptions import (
    AuthenticationFailed,
    NotAuthenticated,
    PermissionDenied as DRFPermissionDenied,
    ValidationError,
)
from rest_framework.response import Response
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is None:
        return response

    error_codes = {
        AuthenticationFailed: 'AUTHENTICATION_FAILED',
        NotAuthenticated: 'AUTHENTICATION_FAILED',
        DRFPermissionDenied: 'PERMISSION_DENIED',
        ValidationError: 'VALIDATION_ERROR',
    }

    code = 'SERVER_ERROR'
    for exc_class, exc_code in error_codes.items():
        if isinstance(exc, exc_class):
            code = exc_code
            break

    payload = {
        'success': False,
        'message': _extract_message(response.data),
        'errors': response.data if isinstance(response.data, dict) else {'detail': response.data},
        'code': code,
    }

    response.data = payload
    return response


def _extract_message(data):
    if isinstance(data, dict):
        detail = data.get('detail')
        if detail:
            return str(detail)
        first_key = next(iter(data), None)
        if first_key:
            val = data[first_key]
            return str(val[0]) if isinstance(val, list) else str(val)
    if isinstance(data, list) and data:
        return str(data[0])
    return 'An error occurred.'
