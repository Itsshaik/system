from django.db import models
from django.contrib.auth.models import User


class UserKey(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='crypto_keys')
    identity_key = models.TextField()
    registration_id = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Keys for {self.user.username}"


class PreKey(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='prekeys')
    key_id = models.IntegerField()
    public_key = models.TextField()
    used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'key_id')

    def __str__(self):
        return f"PreKey {self.key_id} for {self.user.username}"


class SignedPreKey(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='signed_prekeys')
    key_id = models.IntegerField()
    public_key = models.TextField()
    signature = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'key_id')

    def __str__(self):
        return f"SignedPreKey {self.key_id} for {self.user.username}"


class Message(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
    encrypted_content = models.TextField()
    message_type = models.IntegerField(default=1)
    timestamp = models.DateTimeField(auto_now_add=True)
    delivered = models.BooleanField(default=False)

    class Meta:
        ordering = ['timestamp']

    def __str__(self):
        return f"Message from {self.sender.username} to {self.recipient.username} at {self.timestamp}"
