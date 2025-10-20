import json
from django.shortcuts import render
from django.http import JsonResponse , HttpResponse
from django.views.decorators.csrf import csrf_exempt
# Create your views here.
from .models import Employee,Client,Department,Designation
from django.db.models import Max
from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.hashers import check_password
from .models import TFSusers
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views import View
import jwt
import datetime


   

def get_next_employee_number(request):
    max_number = Employee.objects.aggregate(Max('id'))['id__max']
    next_number = (max_number or 0) + 1
    # Format to 5 digits with leading zeros
    formatted_number = "TFS"+f"{next_number:05d}"
    return JsonResponse({'next_employee_number': formatted_number})


@csrf_exempt  # only for testing; better to use CSRF token in production
def add_employee(request):
    if request.method == "POST":
        # Extract normal fields
        first_name = request.POST.get("firstName")
        last_name = request.POST.get("lastName")
        date_of_birth = request.POST.get("DateOfBirth")
        phone = request.POST.get("phone")
        department = request.POST.get("department")
        designation = request.POST.get("position")
        site = request.POST.get("site")
        employee_id = request.POST.get("employeeId")
        start_date = request.POST.get("startDate")
        status = request.POST.get("status")
        aadhar_number = request.POST.get("aadhar")
        email = request.POST.get("email")
        pan_number = request.POST.get("panNumber")
        bank_account_number = request.POST.get("bankAccountNumber")
        ifsc_code = request.POST.get("ifscCode")
        alternate_mobile_number = request.POST.get("alternateMobileNumber")
        permanent_address = request.POST.get("permanentAddress")
        village = request.POST.get("village")
        permanent_district = request.POST.get("permanentDistrict")
        permanent_state = request.POST.get("permanentState")
        postal_pin_code = request.POST.get("postalPinCode")
        present_address = request.POST.get("presentAddress")
        address_line1 = request.POST.get("addressLine1")
        address_line2 = request.POST.get("addressLine2")
        present_district = request.POST.get("presentDistrict")
        present_state = request.POST.get("presentState")
        distance_from_work_location = request.POST.get("distanceFromWorkLocation")
        referred_by = request.POST.get("referredBy")
        need_accommodation = request.POST.get("needAccommodation")
        source_by = request.POST.get("sourceBy")
        notes = request.POST.get("notes")

        # Extract files
        aadhar_photo = request.FILES.get("aadharCardPhoto")
        pan_photo = request.FILES.get("panCardPhoto")
        bank_passbook_photo = request.FILES.get("bankPassbookPhoto")
        employee_photo = request.FILES.get("employeePhoto")

        # Save to DB
        employee = Employee.objects.create(
            first_name=first_name,
            last_name=last_name,
            date_of_birth=date_of_birth,
            phone=phone,
            department=department,
            designation=designation,
            site=site,
            employee_id=employee_id,
            start_date=start_date,
            date_of_resignation="",
            status=status,
            email=email,
            aadhar_number=aadhar_number,
            pan_number=pan_number,
            bank_account_number=bank_account_number,
            ifsc_code=ifsc_code,
            alternate_mobile_number=alternate_mobile_number,
            permanent_address=permanent_address,
            village=village,
            permanent_district=permanent_district,
            permanent_state=permanent_state,
            postal_pin_code=postal_pin_code,
            present_address=present_address,
            address_line1=address_line1,
            address_line2=address_line2,
            present_district=present_district,
            present_state=present_state,
            distance_from_work_location=distance_from_work_location,
            referred_by=referred_by,
            need_accommodation=need_accommodation,
            source_by=source_by,
            notes=notes,
            aadhar_card_photo=aadhar_photo,
            pan_card_photo=pan_photo,
            bank_passbook_photo=bank_passbook_photo,
            employee_photo=employee_photo,
        )

        return JsonResponse({
            "id": employee.id,
            "firstName": employee.first_name,
            "lastName": employee.last_name,
            "status": "success"
        }, status=201)
    return JsonResponse({"error": "Invalid method"}, status=405)


def get_clientDetails(request):
    if request.method == "GET":
        Clients = Client.objects.all().values(
            "id", "client_name", "address", "contact_person", "contact_email", "contact_phone", "created_at", "updated_at", "company_belongs"
        )

        # Convert QuerySet to list and add full file URLs
        Client_list = list(Clients)
     

        return JsonResponse(Client_list, safe=False, status=200)
    return JsonResponse({"error": "Invalid method"}, status=405)

def get_departments_by_client(request, client_id):
    departments = Department.objects.filter(client_id=client_id).values("id", "department_name")
    return JsonResponse(list(departments), safe=False, status=200)
    return JsonResponse({"error": "Invalid method"}, status=405)

def get_designations_by_department(request, department_id):
    designations = Designation.objects.filter(department_id=department_id).values("id", "designation_name")
    return JsonResponse(list(designations), safe=False)



def get_employee(request): 
    if request.method == "GET":
        employees = Employee.objects.all().values(
            "id", "first_name", "last_name","date_of_birth", "phone", "department", "designation",
            "site", "employee_id", "start_date","date_of_resignation", "email","aadhar_number", "pan_number",
            "bank_account_number", "ifsc_code", "alternate_mobile_number",
            "permanent_address", "village", "permanent_district", "permanent_state",
            "postal_pin_code", "present_address", "address_line1", "address_line2",
            "present_district", "present_state", "distance_from_work_location",
            "referred_by", "need_accommodation", "source_by", "notes","status",
            "aadhar_card_photo", "pan_card_photo", "bank_passbook_photo", "employee_photo"
        )

        # Convert QuerySet to list and add full file URLs
        employee_list = list(employees)
        for emp in employee_list:
            for file_field in ["aadhar_card_photo", "pan_card_photo", "bank_passbook_photo", "employee_photo"]:
                if emp[file_field]:
                    emp[file_field] = request.build_absolute_uri(settings.MEDIA_URL + emp[file_field])
                else:
                    emp[file_field] = None

        return JsonResponse(employee_list, safe=False, status=200)
    return JsonResponse({"error": "Invalid method"}, status=405)


@csrf_exempt
def login_view(request):
    if request.method != "POST":
        return JsonResponse({"detail": "Only POST method is allowed"}, status=405)

    try:
        data = json.loads(request.body.decode('utf-8'))
        username = data.get("username")
        password = data.get("password")
        role = data.get("role")

        # Find user
        try:
            user = TFSusers.objects.get(username=username, is_active=True)
        except TFSusers.DoesNotExist:
            return JsonResponse({"detail": "Invalid username or password"}, status=400)

        # Verify password
        if user.Password != password:
            return JsonResponse({"detail": "Invalid username or password"}, status=400)

        # Verify role
        if user.role != role:
            return JsonResponse({
                "detail": f"Role mismatch. Your account role is {user.role}"
            }, status=400)

        # If username, password, and role match
        return JsonResponse({
            "message": "Login successful",
            "user": {
                "username": user.username,
                "role": user.role,
                "email": user.Email
            }
        })

    except json.JSONDecodeError:
        return JsonResponse({"detail": "Invalid JSON"}, status=400)
    except Exception as e:
        return JsonResponse({"detail": str(e)}, status=500)