from .models import StaffMember, Associate, Student, DoctorateApplicant, Employee, AdminStaff
from django.conf import settings
import re
from django import forms
from django.utils.safestring import mark_safe
from django.utils.translation import gettext_lazy as _
from scopes.utils import get_secreteriat_scope
from scopes.models import HrStaff
from myprofile.app_landings import APPS
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404

User = get_user_model()

# NOTE: A really useful python module for checking  "whether someone has the access to  "
# most important functions -> is_internal_user(), is_hr_user(), get_user_roles()

def is_hr_user(user):
    return HrStaff.objects.filter(user=user).exists() or user.is_superuser


def is_handled_by_hr(user):
    staff_member = StaffMember.objects.filter(user=user)
    admin_member = AdminStaff.objects.filter(user=user)

    if admin_member.exists():
        employee = Employee.objects.filter(admin_staff=admin_member.first())
    elif staff_member.exists():
        employee = Employee.objects.filter(faculty_staff=staff_member.first())
    else:
        return False

    return employee.exists()


def is_internal_user(user):
    return user.email.endswith(settings.INTERNAL_DOMAIN)


def is_external_user(user):
    return not is_internal_user(user)


def is_staff_member(user):
    s = StaffMember.objects.filter(user=user)
    return s.count() == 1


def is_internal_staff_member(user):
    s = StaffMember.objects.filter(user=user, is_internal=True)
    return s.count() == 1


def is_external_staff_member(user):
    s = StaffMember.objects.filter(user=user, is_internal=False)
    return s.count() == 1


def is_associate(user):
    s = Associate.objects.filter(user=user)
    return s.count() == 1

def is_doctoral_student(user):
    return False

def is_secreteriat(user):
    scope = get_secreteriat_scope(user)
    return (scope['departments'].count() > 0) | (scope['programs'].count() > 0)


def is_department_secreteriat(user):
    scope = get_secreteriat_scope(user)
    return scope['departments'].count() > 0


def likely_student_username(user):
    uid = user.username
    return (
        uid.startswith('it') or uid.startswith('csi') or uid.startswith('ap')
    ) and not (uid in ('itsec', 'applied', 'apresvelou'))


def is_student(user):
    s = Student.objects.filter(user=user)
    return s.count() == 1


def get_user_roles(user):
    # Returns a list with all the roles that a user has (owns). 
   
    roles = []

    if isinstance(user, str):
        user = User.objects.get(username=user)

    if not user or not user.is_authenticated:
        return ['anonymous']

    scope = get_secreteriat_scope(user)

    if scope['departments'].exists():
        return ['department_secretariat']

    if scope['programs'].exists():
        return ['secretariat']

    employee = Employee.objects.get_from_user(user)
    if employee:
        roles.append('employee')

    staff = StaffMember.objects.filter(user=user).first()
    if staff:
        if staff.is_internal:
            roles.append('internal_staff')
        else:
            roles.append('external_staff')

    if Associate.objects.filter(user=user).exists():
        roles.append('associate')

    if Student.objects.filter(user=user).exists():
        roles.append('student')

    roles.append('logged_in')
    return roles


def cond_append_if_not_in(cond, l, lnew):
    if cond:
        for el in lnew:
            if el not in l:
                l.append(el)


def app_urls(user):
    if user.is_superuser:
        return APPS['hr'] + APPS['department_secretariat']

    if is_hr_user(user):
        return APPS['hr']

    if is_department_secreteriat(user):
        return APPS['department_secretariat']

    if is_secreteriat(user):
        return APPS['secretariat']

    urls = []
    cond_append_if_not_in(is_handled_by_hr(user), urls, APPS['employee'])
    cond_append_if_not_in(is_internal_staff_member(user), urls, APPS['internal_staff'])
    cond_append_if_not_in(is_associate(user), urls, APPS['associate'])
    cond_append_if_not_in(is_staff_member(user), urls, APPS['profile_staff'])
    cond_append_if_not_in(is_external_user(user), urls, APPS['change_password'])
    return urls


def check_password_complexity(p):
    no_special_chars = 0
    for ch in settings.PASSWORD_SPECIAL_CHARS:
        no_special_chars += p.count(ch)

    has_uppercase = re.search(r'[A-Z]', p)
    has_lowercase = re.search(r'[a-z]', p)
    has_digit = re.search(r'\d', p)

    return has_digit, has_lowercase, has_uppercase, no_special_chars


def validate_password(password1, password2):
    if len(password1) < settings.MIN_LENGTH:
        raise forms.ValidationError(
            _('Πρέπει να χρησιμοποιήσετε τουλάχιστον %d χαρακτήρες για κωδικό') % settings.MIN_LENGTH
        )

    if password1 != password2:
        raise forms.ValidationError(_('Οι δύο κωδικοί δεν ταιριάζουν!'))

    no_special_chars = 0
    for ch in settings.PASSWORD_SPECIAL_CHARS:
        no_special_chars += password1.count(ch)

    has_uppercase = re.search(r'[A-Z]', password1)
    has_lowercase = re.search(r'[a-z]', password1)
    has_digit = re.search(r'\d', password1)
    has_valid_chars = all(
        ch.isupper() or ch.islower() or ch.isdigit() or ch in settings.PASSWORD_SPECIAL_CHARS
        for ch in password1
    )

    msgs = []
    if not has_valid_chars:
        msgs.append(
            _('Χρησιμοποιήστε μόνο ψηφία από 0 εώς 9, λατινικούς ή τους ειδικούς χαρακτήρες που αναφέρονται παραπάνω.')
        )

    if not has_digit:
        msgs.append(_('Δεν έχετε χρησιμοποιήσει τουλάχιστον ένα ψηφίο από 0 εώς 9'))

    if not has_uppercase:
        msgs.append(_('Δεν έχετε χρησιμοποιήσει τουλάχιστον ένα λατινικό κεφαλαίο γράμμα'))

    if not has_lowercase:
        msgs.append(_('Δεν έχετε χρησιμοποιήσει τουλάχιστον ένα λατινικό πεζό γράμμα'))

    if no_special_chars < 2:
        msgs.append(_('Δεν έχετε χρησιμοποιήσει τουλάχιστον δύο ειδικούς χαρακτήρες'))

    errors = ''
    for msg in msgs:
        errors += """
        <li> <p> %s </p> </li>
        """ % msg

    if errors != '':
        errors = "<ul>" + errors + "</ul>"
        raise forms.ValidationError(mark_safe(errors))


def can_download(parts, request_user):
    # Σημ.: ο φάκελος 'hrms_imports' δεν επιτρέπεται να κατέβει μέσω web.
    app_name = parts[0]

    if app_name in ('workexperience', 'hrms'):
        if not request_user.is_authenticated:
            return False

        if is_hr_user(request_user):
            return True

        file_username = parts[2]
        file_user = get_object_or_404(User, username=file_username)
        return file_user == request_user

    return True