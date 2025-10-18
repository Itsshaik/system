from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.db.models import Q
from django.views.decorators.csrf import ensure_csrf_cookie
from .models import Message, UserKey, PreKey, SignedPreKey
import json


@login_required
@ensure_csrf_cookie
def index(request):
    users = User.objects.exclude(id=request.user.id).order_by('username')
    return render(request, 'chat/index.html', {'users': users})


@login_required
@ensure_csrf_cookie
def chat_room(request, username):
    other_user = get_object_or_404(User, username=username)
    if other_user == request.user:
        return redirect('chat:index')
    
    messages = Message.objects.filter(
        Q(sender=request.user, recipient=other_user) |
        Q(sender=other_user, recipient=request.user)
    ).order_by('timestamp')
    
    users = User.objects.exclude(id=request.user.id).order_by('username')
    
    return render(request, 'chat/chat_room.html', {
        'other_user': other_user,
        'messages': messages,
        'users': users
    })


@login_required
def upload_keys(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        
        user_key, created = UserKey.objects.get_or_create(
            user=request.user,
            defaults={
                'identity_key': data['identityKey'],
                'registration_id': data['registrationId']
            }
        )
        
        if not created:
            user_key.identity_key = data['identityKey']
            user_key.registration_id = data['registrationId']
            user_key.save()
        
        PreKey.objects.filter(user=request.user).delete()
        for prekey_data in data['preKeys']:
            PreKey.objects.create(
                user=request.user,
                key_id=prekey_data['keyId'],
                public_key=prekey_data['publicKey']
            )
        
        SignedPreKey.objects.filter(user=request.user).delete()
        signed_prekey_data = data['signedPreKey']
        SignedPreKey.objects.create(
            user=request.user,
            key_id=signed_prekey_data['keyId'],
            public_key=signed_prekey_data['publicKey'],
            signature=signed_prekey_data['signature']
        )
        
        return JsonResponse({'status': 'success'})
    
    return JsonResponse({'error': 'Invalid request'}, status=400)


@login_required
def get_prekey_bundle(request, username):
    user = get_object_or_404(User, username=username)
    
    try:
        user_key = UserKey.objects.get(user=user)
        prekey = PreKey.objects.filter(user=user, used=False).first()
        signed_prekey = SignedPreKey.objects.filter(user=user).first()
        
        if not prekey or not signed_prekey:
            return JsonResponse({'error': 'Keys not found'}, status=404)
        
        prekey.used = True
        prekey.save()
        
        bundle = {
            'identityKey': user_key.identity_key,
            'registrationId': user_key.registration_id,
            'preKey': {
                'keyId': prekey.key_id,
                'publicKey': prekey.public_key
            },
            'signedPreKey': {
                'keyId': signed_prekey.key_id,
                'publicKey': signed_prekey.public_key,
                'signature': signed_prekey.signature
            }
        }
        
        return JsonResponse(bundle)
    except UserKey.DoesNotExist:
        return JsonResponse({'error': 'User keys not found'}, status=404)
