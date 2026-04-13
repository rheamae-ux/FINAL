from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages

from .models import Customer, Reward, Transaction


# ================= HOME =================
def home(request):
    return render(request, 'rewards/home.html')


# ================= AUTH =================

# 👤 CUSTOMER LOGIN
def customer_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user is not None and not user.is_staff:
            login(request, user)
            return redirect('/dashboard/')
        else:
            messages.error(request, "Invalid customer credentials")

    return render(request, 'rewards/customer_login.html')


# 👑 ADMIN LOGIN
def admin_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user is not None and user.is_staff:
            login(request, user)
            return redirect('/admin-dashboard/')
        else:
            messages.error(request, "Invalid admin credentials")

    return render(request, 'rewards/admin_login.html')


# ================= REGISTER =================
def register_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        confirm = request.POST['confirm']

        if password != confirm:
            messages.error(request, "Passwords do not match")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('register')

        user = User.objects.create_user(username=username, password=password)

        # CREATE CUSTOMER PROFILE AUTOMATICALLY
        Customer.objects.create(user=user, points=0)

        login(request, user)
        return redirect('dashboard')

    return render(request, 'rewards/register.html')


# ================= LOGOUT =================
def logout_view(request):
    logout(request)
    return redirect('/')


# ================= USER =================
@login_required
def user_dashboard(request):
    customer = Customer.objects.get(user=request.user)
    rewards = Reward.objects.all()

    return render(request, 'rewards/user_dashboard.html', {
        'customer': customer,
        'rewards': rewards
    })


@login_required
def earn_points(request):
    customer = Customer.objects.get(user=request.user)
    customer.points += 10
    customer.save()

    Transaction.objects.create(
        customer=customer,
        points=10,
        description="Earned from recycling"
    )

    return redirect('dashboard')


@login_required
def redeem_reward(request, reward_id):
    customer = Customer.objects.get(user=request.user)
    reward = get_object_or_404(Reward, id=reward_id)

    if customer.points >= reward.points_required:
        customer.points -= reward.points_required
        customer.save()

        Transaction.objects.create(
            customer=customer,
            points=-reward.points_required,
            description=f"Redeemed {reward.name}"
        )
    else:
        messages.error(request, "Not enough points!")

    return redirect('dashboard')


# ================= ADMIN DASHBOARD =================
@staff_member_required
def admin_dashboard(request):
    customers = Customer.objects.all()
    rewards = Reward.objects.all()
    transactions = Transaction.objects.all()

    return render(request, 'rewards/admin_dashboard.html', {
        'customers': customers,
        'rewards': rewards,
        'transactions': transactions
    })


# ================= REWARD CRUD =================

@staff_member_required
def add_reward(request):
    if request.method == "POST":
        name = request.POST['name']
        points = request.POST['points']

        Reward.objects.create(
            name=name,
            points_required=points
        )

    return redirect('/admin-dashboard/')


@staff_member_required
def edit_reward(request, reward_id):
    reward = Reward.objects.get(id=reward_id)

    if request.method == "POST":
        reward.name = request.POST['name']
        reward.points_required = request.POST['points']
        reward.save()
        return redirect('/admin-dashboard/')

    return render(request, 'rewards/edit_reward.html', {
        'reward': reward
    })


@staff_member_required
def delete_reward(request, reward_id):
    reward = Reward.objects.get(id=reward_id)
    reward.delete()
    return redirect('/admin-dashboard/')