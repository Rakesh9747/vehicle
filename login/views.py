from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.shortcuts import render,redirect
from login.models import Profile
from django.contrib.auth.models import User
from services.models import Customer



# Create your views here.
def login_views(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)

            # SUPERUSER ALWAYS = ADMIN
            if user.is_superuser:
                messages.success(request, f"Welcome SuperAdmin {user.username}")
                return redirect('admin_dashboard')

            # STAFF USERS ALSO = ADMIN
            if user.is_staff:
                messages.success(request, f"Welcome Admin {user.username}")
                return redirect('admin_dashboard')

            # NORMAL USERS USE PROFILE ROLE
            try:
                role = user.profile.role
            except:
                messages.error(request, "User profile not found. Contact admin.")
                return redirect('login')

            if role == "Mechanic":
                messages.success(request, f"Welcome Mechanic {user.username}")
                return redirect('mechanic_home')

            else:
                messages.success(request, f"Welcome {user.username}")
                return redirect('user_dashboard')

        else:
            messages.error(request, "Invalid Username or Password")
            return redirect('login')

    return render(request, 'login.html')



def signup_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        phone = request.POST.get('phone')
        role = request.POST.get('role') or "User"  # guarantee not NULL

        if role == 'Admin':
            messages.error(request, "You cannot sign up as Admin.")
            return redirect('signup')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect('signup')

        user = User.objects.create_user(username=username, email=email, password=password)

        # ensure Profile exists
        profile, created = Profile.objects.get_or_create(user=user)
        profile.role = role
        profile.save()
        if role == "User":

            Customer.objects.create(
            name=username,
            contact=phone,
            email=email
    )

        messages.success(request, "Account created successfully! Please log in.")
        return redirect('login')

    return render(request, 'signup.html')

from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.models import User

def forgot_password(request):
    if request.method == "POST":
        username = request.POST.get("username")

        try:
            user = User.objects.get(username=username)
            # Redirect to reset page
            return redirect("reset_password", username=username)
        except User.DoesNotExist:
            messages.error(request, "User does not exist")
            return redirect("forgot_password")

    return render(request, "forgot_password.html")


def reset_password(request, username):
    if request.method == "POST":
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect("reset_password", username=username)

        try:
            user = User.objects.get(username=username)
            user.set_password(password)
            user.save()
            messages.success(request, "Password changed successfully!")
            return redirect("login")
        except User.DoesNotExist:
            messages.error(request, "User not found")
            return redirect("forgot_password")

    return render(request, "reset_password.html", {"username": username})
