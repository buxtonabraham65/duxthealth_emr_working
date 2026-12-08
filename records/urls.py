
from django.urls import path
from . import views


urlpatterns = [

    # Dashboard
    path(
        'records/',
        views.home,
        name='home'
    ),

    # Patient management
    path(
        'register/',
        views.register_patient,
        name='register_patient'
    ),

    path(
        'patients/',
        views.patient_list,
        name='patient_list'
    ),

    # Outreach details and associated patients
    path(
        'outreach/<int:outreach_id>/',
        views.outreach_detail,
        name='outreach_detail'
    ),

    # Vital signs
    path(
        'vitals/add/',
        views.add_vitals,
        name='add_vitals'
    ),

    path(
        'vitals/',
        views.vitals_list,
        name='vitals_list'
    ),

    # Consultations
    path(
        'consultations/add/',
        views.add_consultation,
        name='add_consultation'
    ),

    path(
        'consultations/',
        views.consultation_list,
        name='consultation_list'
    ),

    # Patient notes
    path(
        'note/',
        views.note,
        name='note'
    ),

    # Outreach reports
    path(
        'reports/outreach/detailed/',
        views.detailed_outreach_report,
        name='outreach_detailed_report'
    ),

    path(
        'reports/outreach/anonymous/',
        views.anonymous_outreach_report,
        name='outreach_anonymous_report'
    ),

]
