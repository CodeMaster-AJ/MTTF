import json

from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.http import HttpResponse, JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST
from rest_framework.decorators import api_view
from rest_framework.response import Response


@require_GET
@never_cache
def csrf_token(request):
    return JsonResponse({'csrfToken': get_token(request)})


@require_POST
def sign_in(request):
    try:
        credentials = json.loads(request.body)
    except ValueError:
        return JsonResponse({'detail': 'Send a JSON object.'}, status=400)

    if not isinstance(credentials, dict):
        return JsonResponse({'detail': 'Send a JSON object.'}, status=400)

    form = AuthenticationForm(request, data=credentials)
    if not form.is_valid():
        return JsonResponse({'detail': 'Invalid username or password.'}, status=401)

    login(request, form.get_user())
    return HttpResponse(status=204)


@require_POST
def sign_out(request):
    logout(request)
    return HttpResponse(status=204)


@never_cache
@api_view(['GET'])
def current_user(request):
    user = request.user
    return Response({
        'id': user.pk,
        'username': user.get_username(),
        'roles': list(user.groups.order_by('name').values_list('name', flat=True)),
    })
