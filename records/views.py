
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Q

from .models import (
    Patient,
    VitalSign,
    Consultation,
    Outreach,
    OutreachPatient,
)

from .forms import (
    PatientForm,
    VitalSignForm,
    ConsultationForm,
    NoteForm,
)

from .decorators import role_required


# ==========================================================
# DASHBOARD / HOME
# ==========================================================

@login_required
@role_required(['admin', 'outreach_0fficer'])
def home(request):

    patient_count = Patient.objects.count()
    vitals_count = VitalSign.objects.count()
    consultation_count = Consultation.objects.count()

    active_outreach_count = Outreach.objects.filter(
        status=Outreach.STATUS_ACTIVE
    ).count()

    planned_outreach_count = Outreach.objects.filter(
        status=Outreach.STATUS_PLANNED
    ).count()

    completed_outreach_count = Outreach.objects.filter(
        status=Outreach.STATUS_COMPLETED
    ).count()

    return render(request, 'home.html', {
        'patient_count': patient_count,
        'vitals_count': vitals_count,
        'consultation_count': consultation_count,
        'active_outreach_count': active_outreach_count,
        'planned_outreach_count': planned_outreach_count,
        'completed_outreach_count': completed_outreach_count,
    })


# ==========================================================
# REGISTER NEW PATIENT
# ==========================================================

@login_required
@role_required(['admin', 'outreach_0fficer'])
def register_patient(request):

    if request.method == 'POST':

        form = PatientForm(request.POST)

        if form.is_valid():

            patient = form.save(commit=False)
            patient.created_by = request.user

            selected_outreach = form.cleaned_data.get('outreach')

            # Keep the existing relationship for compatibility
            # with your current patient records and other views.
            patient.outreach = selected_outreach

            patient.save()

            # Also create the new participation relationship.
            if selected_outreach:

                OutreachPatient.objects.get_or_create(
                    patient=patient,
                    outreach=selected_outreach,
                    defaults={
                        'added_by': request.user,
                    }
                )

            messages.success(
                request,
                'Patient registered successfully.'
            )

            return redirect('patient_list')

        messages.error(
            request,
            'Please correct the errors in the registration form.'
        )

    else:
        form = PatientForm()

    return render(
        request,
        'patients/register.html',
        {'form': form}
    )


# ==========================================================
# VIEW ALL PATIENTS
# FILTER PATIENTS BY OUTREACH WHEN SELECTED
# ==========================================================

@login_required
@role_required(['admin', 'outreach_0fficer'])
def patient_list(request):

    patients = Patient.objects.all().order_by('-date_registered')

    outreach_id = request.GET.get('outreach')

    selected_outreach = None

    if outreach_id:

        selected_outreach = get_object_or_404(
            Outreach,
            id=outreach_id
        )

        patients = patients.filter(
            Q(outreach=selected_outreach) |
            Q(outreach_history__outreach=selected_outreach)
        ).distinct()

    outreaches = Outreach.objects.all().order_by('-date')

    return render(
        request,
        'patients/list.html',
        {
            'patients': patients,
            'outreaches': outreaches,
            'selected_outreach': selected_outreach,
        }
    )


# ==========================================================
# VIEW ONE OUTREACH AND ITS ASSOCIATED RECORDS
# ==========================================================

@login_required
@role_required(['admin', 'outreach_0fficer'])
def outreach_detail(request, outreach_id):

    selected_outreach = get_object_or_404(
        Outreach,
        id=outreach_id
    )

    # Include patients linked through the new relationship
    # and patients still linked through the old field.
    patients = Patient.objects.filter(
        Q(outreach=selected_outreach) |
        Q(outreach_history__outreach=selected_outreach)
    ).distinct().order_by('full_name')

    vitals = VitalSign.objects.filter(
        outreach=selected_outreach
    ).select_related(
        'patient'
    ).order_by('-date_recorded')

    consultations = Consultation.objects.filter(
        outreach=selected_outreach
    ).select_related(
        'patient'
    ).order_by('-created_at')

    context = {
        'selected_outreach': selected_outreach,
        'patients': patients,
        'vitals': vitals,
        'consultations': consultations,
        'patient_count': patients.count(),
        'vitals_count': vitals.count(),
        'consultation_count': consultations.count(),
    }

    return render(
        request,
        'outreach/detail.html',
        context
    )


# ==========================================================
# RECORD NEW VITAL SIGNS
# ==========================================================

@login_required
@role_required(['admin', 'outreach_0fficer'])
def add_vitals(request):

    if request.method == 'POST':

        form = VitalSignForm(request.POST)

        if form.is_valid():

            vitals = form.save(commit=False)

            vitals.recorded_by = request.user

            selected_outreach = form.cleaned_data.get('outreach')

            vitals.outreach = selected_outreach

            vitals.save()

            # Link the patient to this outreach if selected.
            if selected_outreach:

                OutreachPatient.objects.get_or_create(
                    patient=vitals.patient,
                    outreach=selected_outreach,
                    defaults={
                        'added_by': request.user,
                    }
                )

            messages.success(
                request,
                'Vital signs recorded successfully.'
            )

            return redirect('add_consultation')

        messages.error(
            request,
            'Please correct the errors in the vital signs form.'
        )

    else:
        form = VitalSignForm()

    return render(
        request,
        'vitals/add_vitals.html',
        {'form': form}
    )


# ==========================================================
# VIEW ALL VITAL SIGNS
# ==========================================================

@login_required
@role_required(['admin', 'outreach_0fficer'])
def vitals_list(request):

    vitals = VitalSign.objects.select_related(
        'patient',
        'outreach'
    ).order_by('-date_recorded')

    return render(
        request,
        'vitals/list.html',
        {'vitals': vitals}
    )


# ==========================================================
# ADD NEW CONSULTATION
# ==========================================================

@login_required
@role_required(['admin', 'outreach_0fficer'])
def add_consultation(request):

    if request.method == 'POST':

        form = ConsultationForm(request.POST)

        if form.is_valid():

            consult = form.save(commit=False)

            consult.created_by = request.user

            selected_outreach = form.cleaned_data.get('outreach')

            consult.outreach = selected_outreach

            consult.save()

            # Link the patient to this outreach if selected.
            if selected_outreach:

                OutreachPatient.objects.get_or_create(
                    patient=consult.patient,
                    outreach=selected_outreach,
                    defaults={
                        'added_by': request.user,
                    }
                )

            messages.success(
                request,
                'Consultation saved successfully.'
            )

            return redirect('home')

        messages.error(
            request,
            'Please correct the errors in the consultation form.'
        )

    else:
        form = ConsultationForm()

    return render(
        request,
        'consultations/add_consultation.html',
        {'form': form}
    )


# ==========================================================
# VIEW ALL CONSULTATIONS
# ==========================================================

@login_required
@role_required(['admin', 'outreach_0fficer'])
def consultation_list(request):

    consultations = Consultation.objects.select_related(
        'patient',
        'outreach'
    ).order_by('-created_at')

    return render(
        request,
        'consultations/list.html',
        {'consultations': consultations}
    )


# ==========================================================
# ADD PATIENT NOTES
# ==========================================================

@login_required
@role_required(['admin', 'outreach_0fficer'])
def note(request):

    if request.method == 'POST':

        form = NoteForm(request.POST)

        if form.is_valid():

            patient_note = form.save(commit=False)

            patient_note.created_by = request.user

            patient_note.save()

            messages.success(
                request,
                'Patient note saved successfully.'
            )

            return redirect('home')

        messages.error(
            request,
            'Please correct the errors in the note form.'
        )

    else:
        form = NoteForm()

    return render(
        request,
        'patients/note.html',
        {'form': form}
    )


# ==========================================================
# DETAILED OUTREACH REPORT - ADMIN ONLY
# ==========================================================

@staff_member_required
def detailed_outreach_report(request):

    outreach_id = request.GET.get('outreach')

    outreaches = Outreach.objects.all().order_by('-date')

    if outreach_id:

        selected_outreach = get_object_or_404(
            Outreach,
            id=outreach_id
        )

        patients = Patient.objects.filter(
            Q(outreach=selected_outreach) |
            Q(outreach_history__outreach=selected_outreach)
        ).distinct()

        vitals = VitalSign.objects.filter(
            outreach=selected_outreach
        ).select_related('patient')

        consultations = Consultation.objects.filter(
            outreach=selected_outreach
        ).select_related('patient')

    else:

        selected_outreach = None

        patients = Patient.objects.all()
        vitals = VitalSign.objects.all()
        consultations = Consultation.objects.all()

    context = {
        'outreaches': outreaches,
        'selected_outreach': selected_outreach,
        'patients': patients,
        'vitals': vitals,
        'consultations': consultations,
    }

    return render(
        request,
        'reports/outreach_detailed_report.html',
        context
    )


# ==========================================================
# ANONYMOUS OUTREACH REPORT - ADMIN ONLY
# ==========================================================

@staff_member_required
def anonymous_outreach_report(request):

    outreach_id = request.GET.get('outreach_id')

    all_outreaches = Outreach.objects.all().order_by('-date')

    outreach_data = []

    if outreach_id:

        outreaches = Outreach.objects.filter(
            id=outreach_id
        )

        selected_outreach_id = int(outreach_id)

    else:

        outreaches = all_outreaches

        selected_outreach_id = None

    for outreach in outreaches:

        vitals = VitalSign.objects.filter(
            outreach=outreach
        )

        consultations = Consultation.objects.filter(
            outreach=outreach
        )

        outreach_data.append({
            'outreach': outreach,
            'vitals': vitals,
            'consultations': consultations,
        })

    context = {
        'all_outreaches': all_outreaches,
        'selected_outreach_id': selected_outreach_id,
        'outreach_data': outreach_data,
    }

    return render(
        request,
        'reports/outreach_anonymous_report.html',
        context
    )
