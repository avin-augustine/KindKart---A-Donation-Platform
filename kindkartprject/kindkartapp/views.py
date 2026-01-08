from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.utils import timezone 
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponse
from .models import User, Category_Item, Item, Claim, Transaction,Notification
from django.contrib import admin
import re
from django.core.exceptions import ValidationError
from django.core.validators import validate_email

from django.core.mail import send_mail

def index(request):
    return render(request, 'index.html')

def About(request):
    return render(request, 'About.html')

def contact(request):
    return render(request,'contact.html')

def logouts(request):
    logout(request)
    return redirect(index)

def admindashboard(request): 
    user_count = User.objects.filter(is_superuser=False).count()
    item_count = Item.objects.count()
    pending_claims = Claim.objects.filter(status='pending').count()
    current_year = timezone.now().year
    transactions = Transaction.objects.select_related('claim_id__item_id').order_by('-history_date')[:5]

    return render(request, "adminhome.html", {
        'user_count': user_count,
        'item_count': item_count,
        'pending_claims': pending_claims,
        'current_year': current_year,
        'transactions': transactions
    })

def donorhome(request):
    username = request.user.username
    return render(request, "donorhome.html",{'username': username})

def charityhome(request):
    username = request.user.username

    return render(request, 'charityhome.html',{'username': username})

def logins(request):
    if request.method == "POST":
        un = request.POST.get('username')
        ps = request.POST.get('password')

        # Step 1: Check if user exists first
        try:
            user_obj = User.objects.get(username=un)
        except User.DoesNotExist:
            messages.error(request, "Invalid username or password.")
            return render(request, 'logins.html')

        # Step 2: Check if user is inactive before authenticate()
        if not user_obj.is_active:
            messages.warning(request, "Please wait for admin approval!")
            return render(request, 'logins.html')

        # Step 3: Authenticate now (only for active users)
        user = authenticate(request, username=un, password=ps)
        if user is None:
            messages.error(request, "Invalid username or password.")
            return render(request, 'logins.html')

        # Step 4: Handle logins by role
        if user.is_superuser:
            login(request, user)
            messages.success(request, "Admin login successful!")
            return redirect('admindashboard')

        elif user.user_type == "donor":
            login(request, user)
            request.session['do_id'] = user.id
            return render(request, 'redirect_with_alert.html', {'redirect_url': 'donorhome'})

        elif user.user_type == "charity":
            login(request, user)
            request.session['ch_id'] = user.id
            messages.success(request, "Login Successful!")
            return redirect('charityhome')

        else:
            messages.error(request, "Invalid user type.")
            return render(request, 'logins.html')

    return render(request, 'logins.html')


def check_kerala_district(address: str):
    """Checks if address contains any valid Kerala district name."""
    kerala_districts = [
        "thiruvananthapuram", "kollam", "pathanamthitta", "alappuzha",
        "kottayam", "idukki", "ernakulam", "thrissur", "palakkad",
        "malappuram", "kozhikode", "wayanad", "kannur", "kasaragod"
    ]

    address_lower = address.lower()
    for district in kerala_districts:
        if district in address_lower:
            return True 
    return False


def donor_reg(request):
    if request.method == "POST":
        f = request.POST.get('fname')
        l = request.POST.get('lname')
        u = request.POST.get('username')
        p = request.POST.get('password')
        e = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')

        # --- Username validation ---
        if User.objects.filter(username=u).exists():
            messages.error(request, "Username already exists.")
            return render(request, 'donor_reg.html')

        # --- Email validation ---
        try:
            validate_email(e)
        except ValidationError:
            messages.error(request, "Invalid email format.")
            return render(request, 'donor_reg.html')

        if User.objects.filter(email=e).exists():
            messages.error(request, "Email is already registered.")
            return render(request, 'donor_reg.html')

        # --- Password validation ---
        if len(p) < 8:
            messages.error(request, "Password must be at least 8 characters long.")
            return render(request, 'donor_reg.html')

        # --- Phone number validation ---
        if not re.match(r'^\d{10}$', phone):
            messages.error(request, "Phone number must be 10 digits long.")
            return render(request, 'donor_reg.html')

        # --- Address validation for Kerala district ---
        if not check_kerala_district(address):
            messages.error(request, "Please include a valid Kerala district name in your address.")
            return render(request, 'donor_reg.html')

        # --- Create user ---
        try:
            user = User.objects.create_user(
                first_name=f,
                last_name=l,
                username=u,
                email=e,
                password=p,
                user_type = 'donor',
                phone_no = phone,
                address = address,
                is_active = False
            )
            user.save()

            messages.success(request, "Registration successful! Please wait for admin approval.")
            return redirect('logins')

        except Exception as ex:
            messages.error(request, f"Error: {str(ex)}")
            return render(request, 'donor_reg.html')

    # Default GET request
    return render(request, 'donor_reg.html')

def charity_reg(request):
    if request.method == "POST":
        f = request.POST['fname']
        l = request.POST['lname']
        u = request.POST['username']
        p = request.POST['password']
        e = request.POST['email']
        ph = request.POST['phone']
        if User.objects.filter(username=u).exists():
            messages.error(request, "Username already exists.")
            return render(request, 'charity_reg.html')

        try:
            validate_email(e)
        except ValidationError:
            messages.error(request, "Invalid email format.")
            return render(request, 'charity_reg.html')

        if User.objects.filter(email=e).exists():
            messages.error(request, "Email is already registered.")
            return render(request, 'charity_reg.html')

        if len(p) < 8:
            messages.error(request, "Password must be at least 8 characters long.")
            return render(request, 'charity_reg.html')

        if not re.match(r'^\d{10}$', ph):
            messages.error(request, "Phone number must be 10 digits long.")
            return render(request, 'charity_reg.html')

        try:
            user = User.objects.create_user(first_name=f, last_name=l, username=u, email=e, password=p, user_type='charity', phone_no=ph,is_active=False)
            user.save()
            messages.success(request, "Registration successful! Please wait for admin approval.")
            return redirect('logins') 
        except Exception as ex:
            messages.error(request, f"Error: {str(ex)}")
            return redirect(logins)
    return render(request, 'charity_reg.html')

def approve(request,id):
    stud=User.objects.get(id=id)
    stud.is_active=True
    stud.save()
    return redirect(view_users)



def add_category(request):
    # Fetch all categories to display
    category = Category_Item.objects.all()

    # Handle form submission
    if request.method == "POST":
        category_item = request.POST.get('category_item')
        if category_item:
            Category_Item.objects.create(category_name=category_item)
            return render(
                request,
                "category_item.html",
                {
                    "success_message": "Category added successfully!",
                    "category": Category_Item.objects.all(),
                },
            )

    # Handle delete action
    if request.method == "GET" and "delete" in request.GET:
        cat_id = request.GET.get("delete")
        Category_Item.objects.filter(id=cat_id).delete()
        return redirect("add_category")

    return render(request, "category_item.html", {"category": category})


def add_items(request):
    if request.method == "POST":
        category = request.POST['cid']
        item_name = request.POST['item_name']
        description = request.POST['description']
        x = Item.objects.create(donor_id=request.user, item_name=item_name, description=description, category_id_id=category)
        
        return render(request, 'add_items.html', {
            'success_message': 'Item added successfully!',
            'data': Category_Item.objects.all()
        })

    data = Category_Item.objects.all()
    return render(request, 'add_items.html', {'data': data})

def my_items(request):
    donor = request.user
    items = Item.objects.filter(donor_id=donor)
    return render(request, 'my_items.html', {'items': items})

def edit_item(request, item_id):
    item = Item.objects.get(id=item_id, donor_id=request.user)
    
    if request.method == 'POST':
        item.item_name = request.POST['item_name']
        item.description = request.POST['description']
        item.status = request.POST['status']
        item.category_id_id = request.POST['category_id']
        item.save()
        
        # Flag for JS alert
        show_alert = True
        
        return render(request, 'edit_item.html', {'item': item, 'categories': Category_Item.objects.all(), 'show_alert': show_alert})
    
    categories = Category_Item.objects.all()
    return render(request, 'edit_item.html', {'item': item, 'categories': categories})

def delete_item(request, item_id):
    item = Item.objects.get(id=item_id, donor_id=request.user)
    item.delete()
    return redirect('my_items')

def available_items(request):
    items = Item.objects.filter(status='available')
    return render(request, 'available_items.html', {'items': items})

def claim_item(request, item_id):
    item = get_object_or_404(Item, id=item_id, status='available')
    if request.method == 'POST':
        Claim.objects.create(item_id=item, charity_id=request.user)
        item.status = 'claimed'
        item.save()
        return redirect('my_claims')
    return render(request, 'confirm_claim.html', {'item': item})



def my_claims(request):
    user = request.user
    claims = Claim.objects.filter(charity_id=user)

    for claim in claims:
        claim.dispute_already_raised = Transaction.objects.filter(
            claim_id=claim, dispute_status='raised'
        ).exists()

    return render(request, 'my_claims.html', {'claims': claims})


def manage_claims(request):
    claims = Claim.objects.all()
    return render(request, 'admin_manage_claims.html', {'claims': claims})



def log_donation_activity(request, claim_id, action, note=""):
    claim = get_object_or_404(Claim, id=claim_id)

    dispute_status = 'none'
    if action == 'dispute':
        dispute_status = 'raised'
    elif 'resolve' in action:
        dispute_status = 'resolved'

    Transaction.objects.create(
        claim_id=claim,  
        transaction_type=action,
        log=note,
        dispute_status=dispute_status
    )
    messages.success(request, "Donation activity logged.")
    return redirect('donation_history_admin')

def donation_history_admin(request):
    transactions = Transaction.objects.select_related(
        'claim_id__item_id',
        'claim_id__charity_id'
    ).order_by('-history_date')

    txn_type = request.GET.get('type')
    if txn_type:
        transactions = transactions.filter(transaction_type=txn_type)

    return render(request, 'donation_history_admin.html', {'transactions': transactions})

def approve_claim(request, claim_id):
    claim = get_object_or_404(Claim, id=claim_id)
    claim.status = 'approved'
    claim.save()
    log_donation_activity(request, claim_id, 'approve')
    return redirect('manage_claims')


def reject_claim(request, claim_id):
    claim = get_object_or_404(Claim, id=claim_id)
    claim.status = 'rejected'
    claim.save()
    return redirect('manage_claims')

def tracked_claims(request):
    claims = Claim.objects.filter(charity_id=request.user)
    return render(request, 'tracked_claims.html', {'claims': claims})

def delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if not user.is_superuser:
        user.delete()
    return redirect('view_users')

def view_all_items(request):
    categories = Category_Item.objects.all()
    items = Item.objects.all()
    return render(request, 'view_all_items.html', {
        'items': items, 
        'categories': categories 
    })


def view_users(request):
    user_type_filter = request.GET.get('user_type')
    users = User.objects.exclude(is_superuser=True)
    if user_type_filter in ['donor', 'charity']:
        users = users.filter(user_type=user_type_filter)
    return render(request, 'view_users.html', {
        'users': users,
        'selected_type': user_type_filter,
    })







def raise_dispute(request, claim_id):
    claim = get_object_or_404(Claim, id=claim_id)

    if request.method == 'POST':
        reason = request.POST.get('reason')
        if Transaction.objects.filter(claim_id=claim, dispute_status='raised').exists():
            messages.warning(request, "Dispute already raised.")
            return redirect('my_claims')

        Transaction.objects.create(
            claim_id=claim,
            transaction_type='dispute',
            log=reason,
            dispute_status='raised'
        )

        donor = claim.item_id.donor_id
        Notification.objects.create(
            user=donor,
            message=f"A dispute has been raised by {request.user.username} for item '{claim.item_id.item_name}'."
        )

        messages.success(request, "Dispute raised successfully.")
        return redirect('my_claims')

    return render(request, 'raise_dispute.html', {'claim': claim})





def resolve_dispute(request, claim_id):
    claim = get_object_or_404(Claim, id=claim_id)
    dispute = Transaction.objects.filter(claim_id=claim, dispute_status='raised').last()

    if request.method == 'POST':
        action = request.POST.get('action')
        note = request.POST.get('note')
        
        if dispute:
            dispute.dispute_status = 'resolved'
            dispute.log += f"\nAdmin Note: {note}"
            dispute.save()

            if action == 'approve':
                claim.status = 'approved'
            elif action == 'reject':
                claim.status = 'rejected'
            claim.save()

            charity = claim.charity_id
            Notification.objects.create(
                user=charity,
                message=f"Your dispute for item '{claim.item_id.item_name}' has been resolved by admin. Action: {action.capitalize()}."
            )

        return redirect('admindashboard')

    return render(request, 'resolve_dispute.html', {
        'claim': claim,
        'dispute': dispute
    })

def my_notifications(request):
    notifications = Notification.objects.filter(user=request.user).order_by('-timestamp')
    return render(request, 'notifications.html', {'notifications': notifications})

def donor_notifications(request):
    if request.user.user_type != 'donor':
        return redirect('index')  

    notifications = Notification.objects.filter(user=request.user).order_by('-timestamp')
    return render(request, 'donor_notification.html', {'notifications': notifications})


def donor_disputes(request):
    items = Item.objects.filter(donor=request.user)
    claims = Claim.objects.filter(item__in=items)
    transactions = Transaction.objects.filter(claim_id__in=claims, dispute_status__in=['raised', 'resolved'])

    return render(request, 'donor_disputes.html', {'transactions': transactions})


def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        messages.success(request, 'Your message has been sent!')
        return redirect('contact')
    return render(request, 'contact.html')