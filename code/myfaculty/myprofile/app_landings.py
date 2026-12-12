from django.utils.translation import gettext_lazy as _
from django.urls import reverse_lazy

# NOTE: A dictionary where the key is the name of the role and the value is a list containing all the links they can access through their dashboard
# HACK: It somehow creates sth like a unit-based responsible access system for the dashboard

APPS = {
    'department_secretariat': [
        {
            'title': _('Συνεργάτες'),
            'url': reverse_lazy('myprofile:list_associates'),
        },
        {
            'title': _('Προσωπικό'),
            'url': reverse_lazy('myprofile:list_staff'),
        },
    ],
    'hr': [],
    'employee': [],
    'secretariat': [],
    'doctoral_secretariat': [],
    'internal_staff': [
        {
            'title': _('Συνεργάτες'),
            'url': reverse_lazy('myprofile:staff_list_associates'),
        },
    ],
    'phdstuds_staff': [],
    'course_instructor': [],
    'phdapplications_reviewer': [],
    'theses_staff': [],
    'profile_staff': [
        {
            'title': _('Στοιχεία Προφίλ'),
            'url': reverse_lazy('myprofile:staff_profile_update'),
        },
    ],
    'associate': [],
    'doctoral_student': [],
    'theses_student': [],
    'phdapplications_apply': [],
    'change_password': [
        {
            'title': _('Διαχείριση συνθηματικού'),
            'url': reverse_lazy('myprofile:password_change'),
        }
    ],
}