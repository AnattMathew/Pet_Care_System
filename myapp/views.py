from django.shortcuts import render,redirect, get_object_or_404
from django.contrib.auth import authenticate, login
from myapp.models import *
from django.http import HttpResponse
import pyttsx3,random
from datetime import date, datetime, timedelta
from django.core.mail import send_mail
from django.conf import settings
import uuid
from django.db.models import Q
import razorpay
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
import json
from django.contrib import messages
from django.urls import reverse

# Initialize Razorpay client
client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

# Create your views here.
def index(request):

    return render(request,"index.html")

def userreg(request):
    if request.method=="POST":
        fname=request.POST.get('fname')
        email=request.POST.get('email')
        password=request.POST.get('password')
        confirm_password=request.POST.get('confirm_password')
        phone=request.POST.get('phone')
        address=request.POST.get('address')
        
        # Check if email already exists
        if UserP.objects.filter(email=email).exists():
            return render(request, "register.html", {"error": "Email already registered"})
            
        # Validate password
        if len(password) < 6:
            return render(request, "register.html", {"error": "Password must be at least 6 characters long"})
            
        # Check if passwords match
        if password != confirm_password:
            return render(request, "register.html", {"error": "Passwords do not match"})
            
        # Create new user
        reg=UserP(fname=fname,email=email,password=password, phone=phone, address=address)
        reg.save()
        
        # Redirect to login page
        return redirect('log')
    return render(request,"register.html")

def userlogin(request):
    if request.method=="POST":
        email=request.POST.get('email')
        pword=request.POST.get('pword')
        
        print(f"Login attempt - Email: {email}, Password: {pword}")  # Debug print
        
        # First check if it's admin login
        if email == "admin@petcare.com" and pword == "admin123":
            print("Admin login successful")  # Debug print
            request.session['email'] = email
            request.session['is_admin'] = True
            request.session['right'] = 'admin'
            return redirect('/admins/')
        else:
            print("Admin login failed")  # Debug print
            
        # Then check regular user login
        try:
            user = UserP.objects.get(email=email, password=pword)
            request.session['id'] = user.id
            request.session['email'] = user.email
            request.session['password'] = user.password
            request.session['right'] = 'user'
            
            # Check if there's a next URL to redirect to
            next_url = request.session.get('next')
            if next_url:
                del request.session['next']
                return redirect(next_url)
                
            return redirect('/user')
            
        except UserP.DoesNotExist:
            # Finally check staff login
            try:
                staff = StaffReg.objects.get(staffEmail=email, spwd=pword)
                request.session['email'] = staff.staffEmail
                request.session['password'] = staff.spwd
                request.session['rights'] = staff.rights
                request.session['staff_name'] = staff.staffName
                
                # Check staff rights
                if staff.rights == 'new staff':
                    return render(request, "login.html", {"error": "Your account is pending approval"})
                elif staff.rights == 'Rejected':
                    return render(request, "login.html", {"error": "Your account has been rejected"})
                elif staff.rights == 'Staff':
                    return redirect('/stfpg')
            except StaffReg.DoesNotExist:
                return render(request, "login.html", {"error": "Invalid email or password"})
                
        return render(request, "login.html", {"error": "Invalid email or password"})
        
    return render(request, "login.html")

def adminp(request):
    # Check if user is logged in and is admin
    email = request.session.get('email')
    is_admin = request.session.get('is_admin')
    
    if not email or not is_admin:
        return redirect('log')
        
    # Get counts for dashboard
    service_count = AddService.objects.count()
    staff_count = StaffReg.objects.filter(rights='Staff').count()
    new_staff_count = StaffReg.objects.filter(rights='new staff').count()
    task_count = Works.objects.filter(appid__in=Appoinment.objects.filter(status='Pending').values_list('appid', flat=True)).count()
        
    context = {
        'admin_email': email,
        'service_count': service_count,
        'staff_count': staff_count,
        'new_staff_count': new_staff_count,
        'task_count': task_count
    }
    return render(request, 'admin.html', context)

def addService(request):
    if request.method=="POST":
        serName=request.POST.get('serName')
        serPrice=request.POST.get('serPrice')
        serCat=request.POST.get('serCat')
        serDetails=request.POST.get('serDetails')
        serImage=request.FILES['serImage']
        addser=AddService(serName=serName,serPrice=serPrice,serCat=serCat,serDetails=serDetails,serImage=serImage)
        addser.save()
    return render(request,"addService.html")

def user(request):
    email = request.session.get('email')
    if not email:
        return redirect('log')
        
    # Get the first user with this email
    user = UserP.objects.filter(email=email).first()
    if not user:
        return redirect('log')
        
    context = {
        'username': user.fname
    }
    return render(request, "user.html", context)

def staffreg(request):
    if request.method=="POST":
        staffName=request.POST.get('staffName')
        staffPhone=request.POST.get('staffPhone')
        staffEmail=request.POST.get('staffEmail')
        spwd=request.POST.get('spwd')
        userImage=request.FILES['userImage']
        
        # Check if email already exists
        if StaffReg.objects.filter(staffEmail=staffEmail).exists():
            return render(request, "staffreg.html", {"error": "Email already registered"})
            
        # Create new staff with 'new staff' rights
        stfreg=StaffReg(
            staffName=staffName,
            staffPhone=staffPhone,
            staffEmail=staffEmail,
            spwd=spwd,
            userImage=userImage,
            rights='new staff'  # Set initial rights
        )
        stfreg.save()
        
        # Redirect to staff login page
        return redirect('/slog')
    return render(request,"staffreg.html")

def admineditservice(request):
    crec=AddService.objects.all()
    return render(request,"admineditservice.html",{"crec":crec})

def deleteservice(request,id):
    AddService.objects.filter(id=id).delete()
    crec=AddService.objects.all()
    return render(request,"admineditservice.html",{"crec":crec})

def editservice(request,id):
    ser=AddService.objects.filter(id=id)
    for i in ser:
        serName=i.serName
        serPrice=i.serPrice
    if request.method=="POST":
        price=request.POST.get('price')
        AddService.objects.filter(id=id).update(serPrice=price)
    return render(request,"editService.html",{'serName':serName, 'serPrice':serPrice})

def serDetails(request):
    ser = AddService.objects.all()
    
    if request.method == "POST":
        # Check if user is logged in
        if 'email' not in request.session:
            return redirect('log')
            
        email = request.session['email']
        
        try:
            # Get user's name from their profile
            user = UserP.objects.get(email=email)
            
            # Get form data
            service = request.POST.get('service')
            adult = request.POST.get('adult')
            kitten_puppy = request.POST.get('kitten_puppy')
            date = request.POST.get('date')
            category = request.POST.get('category')
            
            # Validate required fields
            if not all([service, adult, kitten_puppy, date, category]):
                return render(request, "serDetails.html", {
                    "ser": ser,
                    "error": "All fields are required"
                })
                
            # Validate date (must be today or future)
            appointment_date = datetime.strptime(date, '%Y-%m-%d').date()
            if appointment_date < date.today():
                return render(request, "serDetails.html", {
                    "ser": ser,
                    "error": "Please select a future date"
                })
                
            # Create appointment with unique ID
            appid = random.randint(1000000, 9999999)
            while Appoinment.objects.filter(appid=appid).exists():
                appid = random.randint(1000000, 9999999)
                
            app = Appoinment(
                appid=appid,
                email=email,
                name=user.fname,
                serName=service,
                cat=category,
                serDate=date,
                serTime=datetime.now().time(),  # Default time
                num=1,  # Default number of days
                status='Pending'
            )
            app.save()
            
            return redirect('/bks/')
            
        except UserP.DoesNotExist:
            return redirect('log')
        except Exception as e:
            return render(request, "serDetails.html", {
                "ser": ser,
                "error": "An error occurred. Please try again."
            })
    
    return render(request, "serDetails.html", {"ser": ser})

def stflog(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('spwd')
        
        try:
            staff = StaffReg.objects.get(staffEmail=email, spwd=password)
            
            # Set session variables
            request.session['email'] = staff.staffEmail
            request.session['rights'] = staff.rights
            request.session['staff_name'] = staff.staffName
            print(f"Staff login attempt - Email: {email}, Rights: {staff.rights}, Name: {staff.staffName}")  # Debug print
            
            # Check staff rights
            if staff.rights == 'new staff':
                messages.warning(request, 'Your account is pending approval')
                return render(request, "stafflog.html")
            elif staff.rights == 'Rejected':
                messages.error(request, 'Your account has been rejected')
                return render(request, "stafflog.html")
            elif staff.rights == 'Staff':
                messages.success(request, f'Welcome {staff.staffName}!')
                return redirect('stfpg')
            else:
                messages.error(request, 'Invalid staff rights')
                return render(request, "stafflog.html")
                
        except StaffReg.DoesNotExist:
            print(f"Failed login attempt for email: {email}")  # Debug print
            messages.error(request, 'Invalid email or password')
            return render(request, "stafflog.html")
        except Exception as e:
            print(f"Error during staff login: {str(e)}")  # Debug print
            messages.error(request, 'An error occurred during login')
            return render(request, "stafflog.html")
            
    return render(request, "stafflog.html")

def appoinment(request, id):
    # Check login first
    if 'email' not in request.session:
        # Store the appointment ID in session for redirect after login
        request.session['next'] = f'/app/{id}/'
        messages.error(request, 'Please login first')
        return redirect('log')

    if request.method == 'POST':
        try:
            service = AddService.objects.get(id=id)
            email = request.session.get('email')
            
            # Get user details
            try:
                user = UserP.objects.get(email=email)
            except UserP.DoesNotExist:
                messages.error(request, 'User account not found')
                return redirect('log')

            name = request.POST.get('name')
            category = request.POST.get('category')
            pet_type = request.POST.get('pet_type')
            phone = request.POST.get('phone')
            date = request.POST.get('date')
            time = request.POST.get('time')
            num_days = request.POST.get('num_days', 1)

            if not all([name, category, pet_type, phone, date, time]):
                messages.error(request, 'Please fill all required fields')
                return redirect('app', id=id)

            # Create new appointment with unique ID
            appid = random.randint(1000000, 9999999)
            while Appoinment.objects.filter(appid=appid).exists():
                appid = random.randint(1000000, 9999999)

            # Create new appointment
            appointment = Appoinment.objects.create(
                appid=appid,
                email=email,
                name=name,
                serName=service.serName,
                cat=category,
                phone=phone,
                serDate=date,
                serTime=time,
                num=num_days,
                status='Pending'
            )

            # Redirect to payment
            return redirect('initiate_payment', appointment_id=appointment.id)

        except AddService.DoesNotExist:
            messages.error(request, 'Service not found')
            return redirect('/')
        except Exception as e:
            messages.error(request, 'An error occurred while booking. Please try again.')
            return redirect('app', id=id)

    else:
        try:
            service = AddService.objects.get(id=id)
            # Get user details if logged in
            email = request.session.get('email')
            try:
                user = UserP.objects.get(email=email)
                initial_data = {'name': user.fname}
            except UserP.DoesNotExist:
                initial_data = {}
            
            return render(request, 'appoinment.html', {
                'service': service,
                'initial_data': initial_data
            })
        except AddService.DoesNotExist:
            messages.error(request, 'Service not found')
            return redirect('/')

def view_appointments(request):
    if 'email' not in request.session:
        messages.error(request, 'Please login first')
        return redirect('log')
        
    email = request.session['email']
    appointments = Appoinment.objects.filter(email=email).order_by('-serDate', '-serTime')
    
    # Add payment status to each appointment
    for appointment in appointments:
        try:
            payment = Payment.objects.get(appointment=appointment)
            appointment.payment_status = payment.status
        except Payment.DoesNotExist:
            appointment.payment_status = 'Not Paid'
    
    return render(request, 'view_appointments.html', {'appointments': appointments})

def stfPage(request):
    return render(request,"stfPage.html")

def homeSer(request):
    if request.method == "POST":
        # Check if user is logged in
        if 'email' not in request.session:
            return redirect('log')
            
        email = request.session['email']
        
        try:
            # Get user's name from their profile
            user = UserP.objects.get(email=email)
            
            # Get form data
            service = request.POST.get('service')
            adult = request.POST.get('adult')
            kitten_puppy = request.POST.get('kitten_puppy')
            date = request.POST.get('date')
            category = request.POST.get('category')
            
            # Validate required fields
            if not all([service, adult, kitten_puppy, date, category]):
                return render(request, "homeSer.html", {
                    "error": "All fields are required"
                })
            
            # Validate service type
            if service != 'veterinary_checkup':
                return render(request, "homeSer.html", {
                    "error": "Invalid service selected"
                })
                
            # Validate date (must be today or future)
            try:
                appointment_date = datetime.strptime(date, '%Y-%m-%d').date()
                today = datetime.now().date()
                if appointment_date < today:
                    return render(request, "homeSer.html", {
                        "error": "Please select a future date"
                    })
            except ValueError:
                return render(request, "homeSer.html", {
                    "error": "Invalid date format"
                })
                
            # Create appointment with unique ID
            appid = random.randint(1000000, 9999999)
            while Appoinment.objects.filter(appid=appid).exists():
                appid = random.randint(1000000, 9999999)
                
            try:
                app = Appoinment(
                    appid=appid,
                    email=email,
                    name=user.fname,
                    serName="Veterinary Checkup",
                    cat=category,
                    phone="",  # Add empty phone field
                    serDate=appointment_date,
                    serTime=datetime.now().time(),
                    num=1,
                    status='Pending'
                )
                app.save()
                return redirect('/bks/')
            except Exception as e:
                return render(request, "homeSer.html", {
                    "error": f"Error creating appointment: {str(e)}"
                })
            
        except UserP.DoesNotExist:
            return redirect('log')
        except Exception as e:
            return render(request, "homeSer.html", {
                "error": "An error occurred. Please try again."
            })
    
    return render(request, "homeSer.html")

def viewtask(request):
    # Check if user is logged in as staff
    if 'email' not in request.session:
        messages.error(request, 'Please login as staff')
        return redirect('staff_login')  # Redirect to staff login

    email = request.session['email']
    rights = request.session.get('rights')
    staff_name = request.session.get('staff_name')

    print(f"Session data - Email: {email}, Rights: {rights}, Staff Name: {staff_name}")  # Debug print

    # Verify this is a staff member
    if rights != 'Staff':
        messages.error(request, 'Access denied. Staff only area.')
        return redirect('staff_login')  # Redirect to staff login

    try:
        # Get all works assigned to this staff member
        tasks = Works.objects.filter(stname=staff_name)
        print(f"Found {tasks.count()} tasks for staff member {staff_name}")  # Debug print

        details = []
        for task in tasks:
            # Use filter instead of get to handle multiple appointments
            appointments = Appoinment.objects.filter(appid=task.appid)
            if appointments.exists():
                # Take the first appointment if multiple exist
                appointment = appointments.first()
                details.append({
                    'ts': task,
                    'app': appointment
                })
            else:
                print(f"Appointment not found for task ID: {task.appid}")  # Debug print
                continue

        return render(request, "viewtask.html", {
            "details": details,
            "staff_name": staff_name
        })

    except Exception as e:
        print(f"Error in viewtask: {str(e)}")  # Debug print
        messages.error(request, f'An error occurred: {str(e)}')
        return redirect('staff_login')  # Redirect to staff login

def task_complete(request, id):
    # Check if user is logged in as staff
    if 'email' not in request.session:
        messages.error(request, 'Please login as staff')
        return redirect('staff_login')

    rights = request.session.get('rights')
    if rights != 'Staff':
        messages.error(request, 'Access denied. Staff only area.')
        return redirect('staff_login')

    try:
        from datetime import datetime
        appointment = Appoinment.objects.get(id=id)
        scheduled_datetime = datetime.combine(appointment.serDate, appointment.serTime)
        if datetime.now() < scheduled_datetime:
            messages.error(request, 'You can only mark as completed after the scheduled time.')
            return redirect('view_task')
        Appoinment.objects.filter(id=id).update(status='Completed')
        messages.success(request, 'Task marked as completed successfully')
        return redirect('view_task')
    except Exception as e:
        messages.error(request, f'Error completing task: {str(e)}')
        return redirect('view_task')

def aboutus(request):
    return render(request,"aboutus.html")

def staffs(request):
    stf=StaffReg.objects.filter(rights='Staff')
    return render(request,'staffs.html',{'stf':stf})

def new_staff(request):
    stf=StaffReg.objects.filter(rights='new staff')
    return render(request,'new_staff.html',{'stf':stf})

def app_staff(request,id):
    StaffReg.objects.filter(id=id).update(rights="Staff")
    return redirect('new_staff')

def rej_staff(request,id):
    StaffReg.objects.filter(id=id).update(rights="Rejected")
    return redirect('new_staff')

def bookings(request):
    email=request.session['email']
    bk=Appoinment.objects.filter(email=email)
    return render(request,'bookings.html',{'bk':bk})

def assign_works(request):
    staff=StaffReg.objects.filter(rights='Staff')
    bk=Appoinment.objects.filter(status__in=["Pending", "Paid"])
    if request.method=='POST':  # Changed from GET to POST
        appid=request.POST.get('appointment_id')
        stf=request.POST.get('stf')
        if appid and stf:
            # Check if work assignment already exists
            if not Works.objects.filter(appid=appid).exists():
                wrk=Works(appid=appid,stname=stf)
                wrk.save()
                Appoinment.objects.filter(appid=appid).update(status='Approved')
    return render(request,'assign_works.html',{'bk':bk,'staff':staff})

def forgot_password(request):
    if request.method == "POST":
        email = request.POST.get('email')
        print(f"Checking email: {email}")  # Debug print
        
        # Check if email exists in UserP or StaffReg
        user_exists = UserP.objects.filter(email=email).exists()
        staff_exists = StaffReg.objects.filter(staffEmail=email).exists()
        
        print(f"User exists: {user_exists}, Staff exists: {staff_exists}")  # Debug print
        
        if user_exists or staff_exists:
            # Generate reset token
            token = str(uuid.uuid4())
            expiry = datetime.now() + timedelta(hours=24)
            
            # Store token in session with expiry
            request.session['reset_token'] = {
                'token': token,
                'email': email,
                'expiry': expiry.strftime('%Y-%m-%d %H:%M:%S'),
                'is_staff': staff_exists
            }
            
            # Send reset email
            reset_link = f"http://{request.get_host()}/reset_password/{token}/"
            email_subject = 'Password Reset Request - PetCare'
            email_message = f'''
            Hello,
            
            You have requested to reset your password for your PetCare account.
            
            Please click the following link to reset your password:
            {reset_link}
            
            This link will expire in 24 hours.
            
            If you did not request this password reset, please ignore this email.
            
            Best regards,
            PetCare Team
            '''
            
            try:
                send_mail(
                    email_subject,
                    email_message,
                    settings.DEFAULT_FROM_EMAIL,
                    [email],
                    fail_silently=False,
                )
                print(f"Reset email sent to {email}")  # Debug print
                return render(request, "forgot_password.html", {
                    "success": "Password reset instructions have been sent to your email."
                })
            except Exception as e:
                print(f"Error sending email: {str(e)}")  # Debug print
                return render(request, "forgot_password.html", {
                    "error": "There was an error sending the reset email. Please try again."
                })
        else:
            print(f"No account found for email: {email}")  # Debug print
            return render(request, "forgot_password.html", {
                "error": "No account found with this email address."
            })
            
    return render(request, "forgot_password.html")

def reset_password(request, token):
    # Get token data from session
    reset_data = request.session.get('reset_token')
    
    if not reset_data or reset_data['token'] != token:
        return render(request, "reset_password.html", {
            "error": "Invalid or expired reset link."
        })
        
    # Check if token is expired
    expiry = datetime.strptime(reset_data['expiry'], '%Y-%m-%d %H:%M:%S')
    if datetime.now() > expiry:
        return render(request, "reset_password.html", {
            "error": "Reset link has expired."
        })
    
    if request.method == "POST":
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        
        if new_password != confirm_password:
            return render(request, "reset_password.html", {
                "error": "Passwords do not match.",
                "token": token
            })
            
        if len(new_password) < 6:
            return render(request, "reset_password.html", {
                "error": "Password must be at least 6 characters long.",
                "token": token
            })
        
        # Update password
        email = reset_data['email']
        if reset_data['is_staff']:
            StaffReg.objects.filter(staffEmail=email).update(spwd=new_password)
        else:
            UserP.objects.filter(email=email).update(password=new_password)
            
        # Clear reset token
        del request.session['reset_token']
        
        return redirect('log')
        
    return render(request, "reset_password.html", {"token": token})

def search(request):
    query = request.GET.get('q', '')
    if query:
        # Search in service name, details and category
        services = AddService.objects.filter(
            Q(serName__icontains=query) |
            Q(serDetails__icontains=query) |
            Q(serCat__icontains=query)
        )
    else:
        services = AddService.objects.all()
    
    return render(request, 'serDetails.html', {'ser': services})

def initiate_payment(request, appointment_id):
    try:
        appointment = Appoinment.objects.get(id=appointment_id)
        service = AddService.objects.get(serName=appointment.serName)
        
        # Calculate amount in paise (Razorpay expects amount in smallest currency unit)
        price = float(service.serPrice.replace(',', '') if isinstance(service.serPrice, str) else service.serPrice)
        num_days = int(appointment.num)
        amount = price * num_days
        amount_in_paise = int(amount * 100)  # Convert to paise
        
        # Create Razorpay order
        order_data = {
            'amount': amount_in_paise,
            'currency': 'INR',
            'receipt': f'order_{appointment_id}',
            'notes': {
                'appointment_id': appointment_id,
                'service_name': service.serName
            }
        }
        
        order = client.order.create(data=order_data)
        
        # Store appointment_id in session for verification
        request.session['appointment_id'] = appointment_id
        
        context = {
            'appointment': appointment,
            'service': service,
            'order_id': order['id'],
            'amount': amount,
            'amount_in_paise': amount_in_paise,
            'razorpay_key_id': settings.RAZORPAY_KEY_ID,
            'callback_url': request.build_absolute_uri(reverse('payment_success'))
        }
        
        return render(request, 'payment.html', context)
        
    except Appoinment.DoesNotExist:
        messages.error(request, 'Appointment not found')
        return redirect('home')
    except AddService.DoesNotExist:
        messages.error(request, 'Service not found')
        return redirect('home')
    except Exception as e:
        messages.error(request, f'Error initiating payment: {str(e)}')
        return redirect('home')

@csrf_exempt
def payment_success(request):
    if request.method == 'POST':
        try:
            payment_id = request.POST.get('razorpay_payment_id')
            order_id = request.POST.get('razorpay_order_id')
            signature = request.POST.get('razorpay_signature')
            appointment_id = request.session.get('appointment_id')

            if not all([payment_id, order_id, signature, appointment_id]):
                raise ValueError('Missing payment details')

            # Verify payment signature
            params_dict = {
                'razorpay_payment_id': payment_id,
                'razorpay_order_id': order_id,
                'razorpay_signature': signature
            }
            client.utility.verify_payment_signature(params_dict)

            # Get appointment and create payment record
            appointment = Appoinment.objects.get(id=appointment_id)
            service = AddService.objects.get(serName=appointment.serName)

            payment = Payment.objects.create(
                appointment=appointment,
                payment_id=payment_id,
                order_id=order_id,
                signature=signature,
                amount=service.serPrice,
                status='completed'
            )

            # Update appointment status
            appointment.status = 'Paid'
            appointment.save()

            # Clear session only after success
            request.session.pop('appointment_id', None)

            return render(request, 'payment_success.html', {
                'payment_id': payment_id,
                'amount': service.serPrice
            })

        except Exception as e:
            messages.error(request, f'Payment verification failed: {str(e)}')
            return redirect('payment_failed')

    # If GET request, redirect to home (not payment_failed)
    return redirect('home')

def payment_failed(request):
    return render(request, 'payment_failed.html')

def delete_appointment(request, id):
    appointment = get_object_or_404(Appoinment, id=id)
    if appointment.email == request.session.get('email'):
        appointment.delete()
    return redirect('view_appointments')

def generate_invoice(request, payment_id):
    try:
        payment = Payment.objects.get(payment_id=payment_id)
        return render(request, 'invoice.html', {'payment': payment})
    except Payment.DoesNotExist:
        messages.error(request, 'Payment not found')
        return redirect('home')