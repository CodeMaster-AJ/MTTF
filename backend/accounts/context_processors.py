from .roles import has_role


def workspace_roles(request):
    """Make the same role names available on every workspace page."""
    if not request.user.is_authenticated:
        return {}
    return {
        'reception': has_role(request.user, 'Receptionist'),
        'patient_role': request.user.groups.filter(name='Patient').exists(),
        'nurse': has_role(request.user, 'Nurse'),
        'housekeeper': has_role(request.user, 'Housekeeper'),
        'pharmacist': has_role(request.user, 'Pharmacist'),
        'manager': has_role(request.user, 'Manager'),
        'doctor': has_role(request.user, 'Doctor'),
    }
