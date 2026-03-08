from datetime import datetime, date as ddate

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render

from login.models import Profile  
from .models import (
    Customer,
    Mechanic,
    ServiceType,
    Appointment,
    Invoice,
    Payment,
)
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT



from django.contrib.auth import logout
from django.shortcuts import redirect

from django.shortcuts import redirect
def role_required(allowed_roles=None):
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')

            # Get Profile for current user
            profile = Profile.objects.filter(user=request.user).first()

            if not profile:
                return redirect('login')

            if allowed_roles is None or profile.role in allowed_roles:
                return view_func(request, *args, **kwargs)

            return redirect('unauthorized')
        return wrapper
    return decorator

#def unauthorized(request):
#    return render(request, "unauthorized.html")


def logout_view(request):
    logout(request)
    return redirect('login')
from django.shortcuts import render

def mechanic_help(request):
    return render(request, 'mechanic_help.html')
def home_view(request):
    return render(request, 'home2.html')


def profile_view(request):
    return render(request, 'profile.html')
@login_required(login_url="login")
def edit_profile_view(request):
    user = request.user
    profile, _ = Profile.objects.get_or_create(user=user)

    if request.method == "POST":
        name = request.POST.get("name")
        contact = request.POST.get("contact")

        profile.name = name
        profile.contact = contact
        profile.save()

        messages.success(request, "Profile updated successfully!")
        return redirect("profile")

    return render(request, "edit_profile.html", {"profile": profile})


@login_required(login_url="login")
def history_view(request):
    customer = Customer.objects.filter(email=request.user.email).first()

    if not customer:
        return render(request, "history.html", {"appointments": []})

    appointments = Appointment.objects.filter(
        customer=customer
    ).select_related("service")

    return render(request, "history.html", {"appointments": appointments})


@login_required(login_url="login")
def edit_service_view(request, app_id):
    appointment = get_object_or_404(Appointment, app_id=app_id)

    if request.method == "POST":
        new_date = request.POST.get("date")

        if new_date:
            appointment.date = new_date

        appointment.save()
        messages.success(request, "Appointment updated successfully!")
        return redirect("history")

    return render(request, "edit_service.html", {"appointment": appointment})


@role_required(allowed_roles=["User"])  # only user can access delete view
def delete_service_view(request, service_id):
    appointment = get_object_or_404(Appointment, app_id=service_id)
    profile = Profile.objects.get(user=request.user)
    appointment.delete()
    messages.success(request, "Appointment deleted successfully!")
    return redirect("history")



@login_required(login_url="login")
def help_view(request):
    return render(request, "help.html")


@login_required(login_url="login")
def all_bookings_view(request):
    appointments = Appointment.objects.select_related("customer", "service", "mechanic")
    return render(request, "all_bookings.html", {"appointments": appointments})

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




@login_required(login_url="login")
def all_customers_view(request):
    customers = Customer.objects.all()
    return render(request, "total_users.html", {"customers": customers})

from django.contrib.auth.models import User
from login.models import Profile


@login_required(login_url="login")
def create_mechanic_view(request):
    if request.method == "POST":

        name = request.POST.get("name")
        skill = request.POST.get("skill")
        contact = request.POST.get("contact")
        password = request.POST.get("password")

        # 1. Create User
        if User.objects.filter(username=name).exists():
            messages.error(request, "Mechanic username already exists!")
            return redirect("Create_Mechanic")

        user = User.objects.create_user(
            username=name,
            password=password,
        )

        profile, created = Profile.objects.get_or_create(user=user)
        profile.role = "Mechanic"
        profile.save()



        # 3. Create Mechanic model entry
        Mechanic.objects.create(
            name=name,
            skill=skill,
            contact=contact
        )

        messages.success(request, "Mechanic created successfully!")
        return redirect("Create_Mechanic")

    return render(request, "create_mechanic.html")



@login_required(login_url="login")
def admin_total_services(request):
    pending_appointments = Appointment.objects.filter(
        status="Scheduled",
        mechanic__isnull=True
    ).select_related("customer", "service")

    mechanics = Mechanic.objects.all()

    return render(request, "Recent_Services_Request.html", {
        "pending_appointments": pending_appointments,
        "mechanics": mechanics,
    })


@login_required(login_url="login")
def admin_mechanic_work(request):
    mechanics = Mechanic.objects.all()
    data = []

    for m in mechanics:
        completed = Appointment.objects.filter(mechanic=m, status="Completed").count()
        pending = Appointment.objects.filter(mechanic=m, status="In Progress").count()

        data.append({
            "mechanic": m,
            "completed": completed,
            "pending": pending
        })
    return render(request, "admin_mechanic_work.html", {"data": data})

@login_required(login_url="login")
def payments_throught_online(request, service_id):
    appointment = get_object_or_404(Appointment, app_id=service_id)
    invoice = Invoice.objects.filter(app=appointment).first()

    if request.method == "POST":
        invoice.payment_status = "Paid"
        invoice.save()
        messages.success(request, "Payment successful!")
        return redirect("user_payments_history")

    return render(request, "payment_online.html", {
        "appointment": appointment,
        "invoice": invoice
    })



@role_required(allowed_roles=['User'])
def user_dashboard(request):
    return render(request, 'home2.html')



def services_view(request):

    service_types = ServiceType.objects.all()

    if request.method == "POST":

        if not request.user.is_authenticated:
            messages.error(request, "Please log in to book a service.")
            return redirect("login")

        service_type_id = request.POST.get("service_type_id")
        vehicle_number = request.POST.get("vehicle_number")
        vehicle_model = request.POST.get("vehicle_model", "")
        date_str = request.POST.get("date")

        if not (service_type_id and vehicle_number and date_str):
            messages.error(request, "Please fill all required fields.")
            return redirect("services")

        dt_value = datetime.strptime(date_str, "%Y-%m-%dT%H:%M")
        date_value = dt_value.date()

        service_type = get_object_or_404(ServiceType, pk=service_type_id)

        customer, _ = Customer.objects.get_or_create(
            email=request.user.email,
            defaults={
                "name": request.user.username,
            },
        )

        Appointment.objects.create(
            customer=customer,
            mechanic=None,
            service=service_type,
            date=date_value,
            status="Scheduled",
            vehicle_number=vehicle_number,
            vehicle_model=vehicle_model,
            
        )

        messages.success(request, f"{service_type.name} booked successfully!")
        return redirect("services")

    return render(
        request,
        "services.html",
        {
            "service_types": service_types,
            "current_datetime": datetime.now().strftime("%Y-%m-%dT%H:%M"),
        },
    )

# -------------------------------------------------------------------
#  ADMIN DASHBOARD – USES NEW TABLES
# -------------------------------------------------------------------
@role_required(allowed_roles=["Admin"])
@login_required(login_url="login")
def admin_dashboard(request):
    total_customers = Customer.objects.count()
    total_mechanics = Mechanic.objects.count()
    total_services = ServiceType.objects.count()
    total_appointments = Appointment.objects.count()

    pending_appointments = Appointment.objects.filter(status="Scheduled").count()
    in_progress_appointments = Appointment.objects.filter(status="In Progress").count()
    completed_appointments = Appointment.objects.filter(status="Completed").count()

    return render(
        request,
        "admin_dashboard.html",
        {
            "total_customers": total_customers,
            "total_mechanics": total_mechanics,
            "total_services": total_services,
            "total_appointments": total_appointments,
            "pending_services": pending_appointments,
            "in_progress_services": in_progress_appointments,
            "completed_services": completed_appointments,
        },
    )


# -------------------------------------------------------------------
#  ADMIN – RECENT SERVICE REQUESTS (Pending Appointments)
# -------------------------------------------------------------------
@role_required(allowed_roles=["Admin"])
@login_required(login_url="login")
def recent_services_request(request):
    pending_apps = Appointment.objects.filter(
        status="Scheduled",
        mechanic__isnull=True
    ).select_related("customer", "service")

    mechanics = Mechanic.objects.all()

    if request.method == "POST":
        app_id = request.POST.get("app_id")
        mechanic_id = request.POST.get("mechanic_id")

        appointment = get_object_or_404(Appointment, app_id=app_id)
        mechanic = get_object_or_404(Mechanic, mechanic_id=mechanic_id)

        appointment.mechanic = mechanic
        appointment.status = "In Progress"
        appointment.save()

        messages.success(request, f"Assigned to {mechanic.name}")
        return redirect("recent_services_request")

    return render(request, "Recent_Services_Request.html", {
        "pending_appointments": pending_apps,
        "mechanics": mechanics,
    })



# -------------------------------------------------------------------
#  ADMIN – ASSIGN MECHANIC TO APPOINTMENT
# -------------------------------------------------------------------
@role_required(allowed_roles=["Admin"])
@login_required(login_url="login")
def assign_job_view(request):
    pending_apps = Appointment.objects.filter(
        status="Scheduled", mechanic__isnull=True
    ).select_related("customer", "service")

    mechanics = Mechanic.objects.all()

    if request.method == "POST":
        app_id = request.POST.get("app_id")
        mechanic_id = request.POST.get("mechanic_id")

        if not (app_id and mechanic_id):
            messages.error(request, "Please select an appointment and a mechanic.")
            return redirect("assign_job")

        appointment = get_object_or_404(Appointment, app_id=app_id)
        mechanic = get_object_or_404(Mechanic, mechanic_id=mechanic_id)

        appointment.mechanic = mechanic
        appointment.status = "In Progress"
        appointment.save()

        messages.success(
            request,
            f"Appointment {appointment.app_id} assigned to {mechanic.name}.",
        )
        return redirect("assign_job")

    return render(
        request,
        "assign_job.html",
        {
            "pending_appointments": pending_apps,
            "mechanics": mechanics,
        },
    )




# -------------------------------------------------------------------
#  ADMIN – RECENT ASSIGNED TASKS
# -------------------------------------------------------------------
@role_required(allowed_roles=["Admin"])
@login_required(login_url="login")
def assigned_jobs_view(request):
    """
    Shows appointments that have been assigned to mechanics and
    are currently In Progress.
    """
    assigned_apps = (
        Appointment.objects.filter(
            mechanic__isnull=False, status__in=["In Progress", "Scheduled","Completed"]
        )
        .select_related("customer", "service", "mechanic")
        .order_by("-date")
    )

    return render(
        request,
        "assigned_jobs.html",
        {
            "assigned_jobs": assigned_apps,
        },
    )


# -------------------------------------------------------------------
#  MECHANIC – HOME (MY JOBS)
# -------------------------------------------------------------------
@role_required(allowed_roles=["Mechanic"])
@login_required(login_url="login")
def mechanic_home(request):
    """
    Mechanic dashboard – shows all appointments assigned to this mechanic
    and allows inline status update from the Services tab.
    """
    mechanic = get_object_or_404(Mechanic, name=request.user.username)

    # ✅ Handle status update when form is submitted
    if request.method == "POST":
        app_id = request.POST.get("app_id")
        new_status = (request.POST.get("status") or "").strip()

        if app_id and new_status in ["In Progress", "Completed"]:
            appointment = get_object_or_404(
                Appointment, app_id=app_id, mechanic=mechanic
            )

            appointment.status = new_status
            appointment.save()

            # 🔹 If completed → ensure invoice exists
            if new_status == "Completed":
                inv_exists = Invoice.objects.filter(app=appointment).exists()
                if not inv_exists:
                    Invoice.objects.create(
                        app=appointment,
                        total_amount=appointment.service.cost,
                        date=ddate.today(),
                        payment_status="Pending",
                    )

            messages.success(
                request,
                f"Appointment {appointment.app_id} updated to {new_status}."
            )
        else:
            messages.error(request, "Invalid data for update.")

        # Always redirect after POST (PRG pattern)
        return redirect("mechanic_home")

    # ✅ GET: load dashboard data
    appointments = (
        Appointment.objects.filter(mechanic=mechanic)
        .select_related("customer", "service")
        .order_by("-date")
    )

    history = appointments.filter(status="Completed")

    total_jobs = appointments.count()
    completed_jobs = history.count()

    return render(
        request,
        "mechanic_home.html",
        {
            "mechanic": mechanic,
            "appointments": appointments,
            "history": history,
            "total_jobs": total_jobs,
            "completed_jobs": completed_jobs,
        },
    )



@role_required(allowed_roles=["Mechanic"])
@login_required(login_url="login")
def mechanic_update_status(request, app_id):

    mechanic = get_object_or_404(Mechanic, name=request.user.username)
    appointment = get_object_or_404(Appointment, app_id=app_id, mechanic=mechanic)

    if request.method == "POST":
        new_status = request.POST.get("status").strip()
        appointment.status = new_status
        appointment.save()
        if new_status == "Completed":

            invoice_exists = Invoice.objects.filter(app=appointment).first()

            if not invoice_exists:
                Invoice.objects.create(
                    app=appointment,
                    total_amount=appointment.service.cost,   # service cost
                    date=ddate.today(),
                    payment_status="Pending",
                )

        messages.success(
            request,
            f"Appointment {appointment.app_id} marked as {new_status}."
        )

        return redirect("mechanic_home")


# -------------------------------------------------------------------
#  MECHANIC – HISTORY (COMPLETED JOBS)
# -------------------------------------------------------------------
@role_required(allowed_roles=["Mechanic"])
@login_required(login_url="login")
def mechanic_history(request):
    mechanic = get_object_or_404(Mechanic, name=request.user.username)
    completed_apps = (
        Appointment.objects.filter(mechanic=mechanic, status="Completed")
        .select_related("customer", "service")
        .order_by("-date")
    )

    return render(
        request,
        "mechanic_history.html",
        {
            "mechanic": mechanic,
            "appointments": completed_apps,
        },
    )


# -------------------------------------------------------------------
#  MECHANIC – UPDATE STATUS (e.g., mark Completed)
# -------------------------------------------------------------------
@role_required(allowed_roles=["Mechanic"])
@login_required(login_url="login")
def mechanic_update_status(request, app_id):
    mechanic = get_object_or_404(Mechanic, name=request.user.username)
    appointment = get_object_or_404(Appointment, app_id=app_id, mechanic=mechanic)

    if request.method == "POST":
        new_status = request.POST.get("status")

        if new_status not in ["In Progress", "Completed"]:
            messages.error(request, "Invalid status.")
            return redirect("mechanic_home")

        appointment.status = new_status
        appointment.save()

       
        if new_status == "Completed":
            inv_exists = Invoice.objects.filter(app=appointment).exists()
            if not inv_exists:
                Invoice.objects.create(
                    app=appointment,
                    total_amount=appointment.service.cost,
                    date=ddate.today(),
                    payment_status="Pending",
                )

        messages.success(
            request, f"Status for Appointment {appointment.app_id} updated to {new_status}."
        )
        return redirect("mechanic_home")

    return render(
        request,
        "mechanic_update_status.html",
        {"appointment": appointment},
    )


# -------------------------------------------------------------------
#  ADMIN – PAYMENTS / INVOICES LIST
# -------------------------------------------------------------------
@role_required(allowed_roles=["Admin"])
@login_required(login_url="login")
def admin_payments(request):
    """
    Shows all invoices with their related appointments and customers.
    """
    invoices = Invoice.objects.select_related("app", "app__customer", "app__service")

    return render(
        request,
        "user_payments_history.html",
        {
            "invoices": invoices,
        },
    )


# -------------------------------------------------------------------
#  ADMIN / USER – VIEW SINGLE INVOICE
# -------------------------------------------------------------------
@login_required(login_url="login")
def view_invoice(request, invoice_id):
    """
    View a single invoice details.
    """
    invoice = get_object_or_404(
        Invoice.objects.select_related("app", "app__customer", "app__service"),
        invoice_id=invoice_id,
    )

    return render(
        request,
        "invoice.html",
        {
            "invoice": invoice,
        },
    )

@login_required
@role_required(allowed_roles=["User"])
def user_payments_history(request):
    customer = Customer.objects.filter(email=request.user.email).first()
    appointments = (
        Appointment.objects.filter(customer=customer)
        .filter(status="Completed")
        .select_related("service", "customer")
    )
    for app in appointments:
        app.invoice = Invoice.objects.filter(app=app).first()

    return render(request, "user_payments_history.html", {
        "appointments": appointments
    })

@login_required(login_url="login")
def payments_throught_online(request, service_id):

    appointment = get_object_or_404(Appointment, app_id=service_id)
    invoice = Invoice.objects.filter(app=appointment).first()

    if not invoice:
        messages.error(request, "Invoice not found.")
        return redirect("user_payments_history")

    amount = invoice.total_amount 

    if request.method == "POST":
        invoice.payment_status = "Paid"
        appointment.status = "Completed"
        invoice.save()
        appointment.save()
        Payment.objects.create(
        user=request.user,
        service=appointment.service,
        amount=invoice.total_amount,
        payment_method="Online"
    )

        messages.success(request, "Payment successful!")
        return redirect("user_payments_history")

    return render(
        request,
        "payments_option.html",
        {
            "service": appointment,    
            "amount": amount,           
        }
    )
@login_required
def payments_views(request):
     return render(request, "payments_online.html")

  

@login_required(login_url="login")
@role_required(allowed_roles=["Admin"])
def delete_mechanic(request, mechanic_id):
    mechanic = get_object_or_404(Mechanic, mechanic_id=mechanic_id)
    try:
        user = User.objects.get(username=mechanic.name)
        user.delete()  
    except User.DoesNotExist:
        pass
    mechanic.delete()

    messages.success(request, "Mechanic deleted successfully!")
    return redirect("manage_mechanics")


@login_required(login_url="login")
@role_required(allowed_roles=["Admin"])
def manage_mechanics(request):
    mechanics = Mechanic.objects.all()
    return render(request, "manage_mechanics.html", {"mechanics": mechanics})

@login_required(login_url="login")
def pay_invoice(request, invoice_id):
    invoice = get_object_or_404(Invoice, invoice_id=invoice_id)

    # Update payment status
    invoice.payment_status = "Paid"
    invoice.save()

    messages.success(request, "Payment completed successfully!")

    return redirect("user_payments_history")
@login_required(login_url="login")
def view_invoice(request, invoice_id):

    invoice = get_object_or_404(
        Invoice.objects.select_related("app", "app__customer", "app__service"),
        invoice_id=invoice_id,
    )
    
    return render(request, "invoice.html", {"invoice": invoice})
@login_required

def payment_options(request, invoice_id):
    invoice = get_object_or_404(Invoice, invoice_id=invoice_id)
    return render(request, "payments_option.html", {"invoice": invoice})

def payment_upi(request, invoice_id):
    invoice = get_object_or_404(Invoice, invoice_id=invoice_id)

    # Convert amount to integer (UPI doesn't like decimals)
    amount = int(invoice.total_amount)

    if request.method == "POST":
        invoice.payment_status = "Paid"
        invoice.save()

        Payment.objects.create(
            user=request.user,
            service=invoice.app.service,
            amount=amount,
            payment_method="UPI"
        )

        messages.success(request, "Payment successful!")
        return redirect("user_payments_history")

    return render(request, "payment_upi.html", {
        "invoice": invoice,
        "amount": amount
    })


def payment_card(request, invoice_id):
    invoice = get_object_or_404(Invoice, invoice_id=invoice_id)

    if request.method == "POST":
        invoice.payment_status = "Paid"
        invoice.save()

        Payment.objects.create(
            user=request.user,
            service=invoice.app.service,
            amount=invoice.total_amount,
            payment_method="Card"
        )
        messages.success(request, "Card payment completed!")
        return redirect("user_payments_history")
    return render(request, "payment_card.html", {"invoice": invoice})

@login_required
def payment_success(request, invoice_id):
    invoice = get_object_or_404(Invoice, invoice_id=invoice_id)
    return render(request, "payment_success.html", {"invoice": invoice})


from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from django.http import HttpResponse

@login_required(login_url="login")
def download_invoice(request, invoice_id):
    invoice = get_object_or_404(
        Invoice.objects.select_related("app", "app__customer", "app__service", "app__mechanic"),
        invoice_id=invoice_id
    )

    # Response PDF
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="Invoice_{invoice_id}.pdf"'

    # PDF Document Setup
    pdf = SimpleDocTemplate(response, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()
    title_style = styles['Heading1']
    title_style.alignment = TA_CENTER

    # ------------------------------------------------------
    # COMPANY HEADER
    # ------------------------------------------------------
    company_title = Paragraph("<b>FLASH FIX VEHICLE SERVICE</b>", title_style)
    subtitle = Paragraph("Doorstep Mechanic | Car Wash | Service & Repairs", styles['BodyText'])
    address = Paragraph("Bengaluru, Karnataka • +91 93476 92067", styles['BodyText'])

    elements += [company_title, subtitle, address, Spacer(1, 20)]

    # ------------------------------------------------------
    # INVOICE TITLE
    # ------------------------------------------------------
    InvoiceTitle = Paragraph(f"<b>INVOICE #{invoice.invoice_id}</b>", styles["Heading2"])
    elements += [InvoiceTitle, Spacer(1, 15)]

    # ------------------------------------------------------
    # CUSTOMER INFO TABLE
    # ------------------------------------------------------
    mech_name = invoice.app.mechanic.name if invoice.app.mechanic else "Not Assigned"
    vehicle_no = invoice.app.vehicle_number or "Not Provided"

    customer_table_data = [
        ["Customer Name:", invoice.app.customer.name],
        ["Vehicle Number:", vehicle_no],
        ["Service Date:", str(invoice.date)],
        ["Mechanic:", mech_name],
    ]

    customer_table = Table(customer_table_data, colWidths=[150, 300])
    customer_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (1, 0), colors.lightgrey),
        ('TEXTCOLOR', (0, 0), (1, 0), colors.black),
        ('BOX', (0, 0), (-1, -1), 1, colors.black),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('FONT', (0, 0), (-1, -1), 'Helvetica', 11),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))

    elements += [Paragraph("<b>Customer Details</b>", styles['Heading3']), customer_table, Spacer(1, 20)]

    # ------------------------------------------------------
    # SERVICE DETAILS TABLE
    # ------------------------------------------------------
    service_table_data = [
        ["Service Name", "Amount (INR)", "Payment Status"],
        [invoice.app.service.name, f"₹ {invoice.total_amount}", invoice.payment_status]
    ]

    service_table = Table(service_table_data, colWidths=[250, 120, 120])
    service_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#2563EB")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 12),

        ('BOX', (0, 0), (-1, -1), 1, colors.black),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.grey),

        ('FONT', (0, 1), (-1, -1), 'Helvetica', 11),
        ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
    ]))

    elements += [Paragraph("<b>Service Summary</b>", styles['Heading3']), service_table, Spacer(1, 30)]

    # ------------------------------------------------------
    # FOOTER MESSAGE
    # ------------------------------------------------------
    footer = Paragraph(
        "<i>Thank you for choosing Flash Fix Vehicle Service. "
        "We appreciate your trust in us!</i>",
        styles["BodyText"]
    )
    elements.append(footer)

    # Build PDF
    pdf.build(elements)
    return response




@login_required(login_url="login")
@role_required("Admin")
def edit_service_type(request, service_id):
    service = get_object_or_404(ServiceType, id=service_id)

    if request.method == "POST":
        form = ServiceTypeForm(request.POST, request.FILES, instance=service)
        if form.is_valid():
            form.save()
            messages.success(request, "Service updated successfully!")
            return redirect("admin_services")
    else:
        form = ServiceTypeForm(instance=service)

    return render(request, "admin_edit_service.html", {"form": form, "service": service})



from django.db.models import Sum, Count
from datetime import date


@role_required(allowed_roles=["Admin"])
def admin_payments_report(request):
    payments = Payment.objects.select_related(
        "user", "service"
    ).order_by("-payment_date")

    # Summary calculations
    total_revenue = payments.aggregate(Sum("amount"))["amount__sum"] or 0
    total_payments = payments.count()

    # Appointment Status (Pending / Completed)
    total_pending = Appointment.objects.filter(status="Pending").count()
    total_completed = Appointment.objects.filter(status="Completed").count()

    # Date filter
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")

    if start_date and end_date:
        payments = payments.filter(payment_date__date__range=[start_date, end_date])

    # Count today & this month
    payments_today = payments.filter(payment_date__date=date.today()).count()
    payments_month = payments.filter(payment_date__month=date.today().month).count()

    context = {
        "payments": payments,
        "total_revenue": total_revenue,
        "total_payments": total_payments,
        "total_pending": total_pending,
        "total_completed": total_completed,
        "payments_today": payments_today,
        "payments_month": payments_month,
        "start_date": start_date,
        "end_date": end_date,
    }

    return render(request, "admin_payments_report.html", context)


from django.http import HttpResponse
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from django.db.models import Sum
from .models import Payment
from datetime import date


@role_required(allowed_roles=["Admin"])
def admin_download_payments_pdf(request):

    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")

    payments = Payment.objects.select_related("user", "service").order_by("-payment_date")

    # ONLY apply filter when BOTH dates exist AND are valid
    if start_date and end_date and start_date != "None" and end_date != "None":
        payments = payments.filter(payment_date__date__range=[start_date, end_date])

    # Summary
    total_revenue = payments.aggregate(Sum("amount"))["amount__sum"] or 0

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = "attachment; filename=Payments_Report.pdf"

    p = canvas.Canvas(response, pagesize=letter)
    width, height = letter

    # Title
    p.setFont("Helvetica-Bold", 20)
    p.drawString(50, height - 50, "FLASH FIX — Payments Report")

    # Summary
    p.setFont("Helvetica-Bold", 14)
    p.drawString(50, height - 90, "Summary")

    p.setFont("Helvetica", 12)
    p.drawString(50, height - 110, f"Total Revenue: ₹{total_revenue}")
    p.drawString(50, height - 130, f"Total Payments: {payments.count()}")

    # Table headers
    y = height - 170
    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, y, "User")
    p.drawString(150, y, "Service")
    p.drawString(300, y, "Amount")
    p.drawString(380, y, "Method")
    p.drawString(460, y, "Date")

    y -= 20
    p.setFont("Helvetica", 10)

    # Content
    for payment in payments:
        if y < 50:
            p.showPage()
            y = height - 50

        p.drawString(50, y, payment.user.username)
        p.drawString(150, y, payment.service.name)
        p.drawString(300, y, f"₹{payment.amount}")
        p.drawString(380, y, payment.payment_method)
        p.drawString(460, y, payment.payment_date.strftime("%d-%m-%Y"))

        y -= 20

    p.showPage()
    p.save()

    return response



from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

@role_required(allowed_roles=["Admin"])
def download_payments_report(request):
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="Payments_Report.pdf"'

    p = canvas.Canvas(response, pagesize=letter)
    width, height = letter

    p.setFont("Helvetica-Bold", 18)
    p.drawString(50, height - 50, "Flash Fix - Payments Report")

    y = height - 100
    p.setFont("Helvetica", 12)

    payments = Payment.objects.select_related("user", "service").order_by("-payment_date")

    for pay in payments:
        line = f"{pay.user.username} | {pay.service.name} | ₹{pay.amount} | {pay.payment_method} | {pay.payment_date.strftime('%d-%m-%Y')}"
        p.drawString(50, y, line)
        y -= 20
        if y < 50:
            p.showPage()
            y = height - 50

    p.save()
    return response

from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth import authenticate

@login_required(login_url="login")
def change_password_view(request):
    if request.method == "POST":
        current = request.POST.get("current_password")
        new = request.POST.get("new_password")
        confirm = request.POST.get("confirm_password")

        if not request.user.check_password(current):
            messages.error(request, "Current password is incorrect!")
            return redirect("change_password")

        if new != confirm:
            messages.error(request, "New password & Confirm password do not match!")
            return redirect("change_password")

        request.user.set_password(new)
        request.user.save()
        update_session_auth_hash(request, request.user)

        messages.success(request, "Password changed successfully!")
        return redirect("profile")

    return render(request, "change_password.html")


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import ServiceType

from .forms import ServiceTypeForm
from .models import ServiceType
from django.shortcuts import render, redirect
from django.contrib import messages

@role_required(allowed_roles="Admin")
def admin_services(request):
    services = ServiceType.objects.all()
    return render(request, "admin_services.html", {"services": services})


@role_required(allowed_roles="Admin")
def add_service_type(request):
    if request.method == "POST":
        form = ServiceTypeForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Service added successfully!")
            return redirect("admin_services")
    else:
        form = ServiceTypeForm()

    return render(request, "add_service.html", {"form": form})



@role_required(allowed_roles="Admin")
def delete_service_type(request, id):
    service = ServiceType.objects.get(id=id)
    service.delete()
    messages.success(request, "Service deleted!")
    return redirect("admin_services")