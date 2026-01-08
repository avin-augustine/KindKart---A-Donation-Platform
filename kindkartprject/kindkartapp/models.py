from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    USER_TYPES = (
        
        ('donor', 'Donor'),
        ('charity', 'Charity'),
    )
    user_type = models.CharField(max_length=10, choices=USER_TYPES)
    phone_no=models.BigIntegerField(null=True, blank=True)
    address=models.CharField(max_length=255, null=True, blank=True)

    def __str__(self):
        return self.username


class Category_Item(models.Model):
    category_name=models.CharField(max_length=100)

class Item(models.Model):
    STATUS_CHOICES = (
        ('available', 'Available'),
        ('claimed', 'Claimed'),
        ('removed', 'Removed'),
    )
    donor_id = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'user_type': 'donor'})
    category_id = models.ForeignKey(Category_Item, on_delete=models.CASCADE)
    item_name = models.CharField(max_length=100)
    description = models.TextField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='available')
    date_added = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.item_name


class Claim(models.Model):
    charity_id = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'user_type': 'charity'})
    item_id = models.ForeignKey(Item, on_delete=models.CASCADE)
    claim_date = models.DateTimeField(auto_now_add=True)
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')

    def __str__(self):
        return f"{self.charity.username} claimed {self.item.item_name}"


class Transaction(models.Model):
    TRANSACTION_TYPES = (
        ('approve', 'Approved'),
        ('deliver', 'Delivered'),
        ('dispute', 'Dispute Raised'),
        ('resolve_approve', 'Dispute Resolved - Approved'),
        ('resolve_reject', 'Dispute Resolved - Rejected'),
    )
    claim_id = models.ForeignKey(Claim, on_delete=models.CASCADE)
    log = models.TextField()
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)

    history_date = models.DateTimeField(auto_now_add=True)
    DISPUTE_CHOICES = (
        ('none', 'None'),
        ('raised', 'Raised'),
        ('resolved', 'Resolved'),
    )
    dispute_status = models.CharField(max_length=10, choices=DISPUTE_CHOICES, default='none')

    def __str__(self):
        return f"Transaction for {self.claim.item.item_name}"


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification for {self.user.username}"