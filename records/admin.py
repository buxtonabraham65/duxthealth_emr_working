
from django.contrib import admin
from .models import (
    Patient,
    VitalSign,
    Consultation,
    Outreach,
    OutreachPatient,
    Note,
)


class OutreachPatientInline(admin.TabularInline):
    model = OutreachPatient
    extra = 0
    autocomplete_fields = ['patient']
    readonly_fields = ['date_added']

    fields = [
        'patient',
        'date_added',
        'added_by',
    ]


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):

    list_display = (
        'full_name',
        'gender',
        'dob',
        'community',
        'phone',
        'date_registered',
        'outreach_count',
    )

    search_fields = (
        'full_name',
        'phone',
        'community',
    )

    list_filter = (
        'gender',
        'community',
    )

    ordering = ('-date_registered',)

    def outreach_count(self, obj):
        return obj.outreach_history.count()

    outreach_count.short_description = 'Outreach Events'


@admin.register(VitalSign)
class VitalSignAdmin(admin.ModelAdmin):

    list_display = (
        'patient',
        'bp_systolic',
        'bp_diastolic',
        'temp_c',
        'bmi',
        'date_recorded',
        'outreach',
    )

    search_fields = ('patient__full_name',)

    list_filter = (
        'date_recorded',
        'outreach',
    )


@admin.register(Consultation)
class ConsultationAdmin(admin.ModelAdmin):

    list_display = (
        'patient',
        'diagnosis',
        'created_at',
        'outreach',
    )

    search_fields = (
        'patient__full_name',
        'diagnosis',
    )

    list_filter = (
        'created_at',
        'outreach',
    )


@admin.register(Outreach)
class OutreachAdmin(admin.ModelAdmin):

    list_display = (
        'location',
        'date',
        'status',
        'patient_count',
        'created_by',
    )

    search_fields = (
        'location',
        'summary',
        'team',
    )

    list_filter = (
        'status',
        'date',
    )

    ordering = ('-date',)

    list_editable = ('status',)

    inlines = [OutreachPatientInline]

    date_hierarchy = 'date'

    actions = [
        'mark_as_completed',
        'mark_as_archived',
        'mark_as_active',
    ]

    def patient_count(self, obj):
        return obj.patients.count()

    patient_count.short_description = 'Registered Patients'

    @admin.action(description='Mark selected outreaches as completed')
    def mark_as_completed(self, request, queryset):
        updated = queryset.update(status=Outreach.STATUS_COMPLETED)

        self.message_user(
            request,
            f'{updated} outreach event(s) marked as completed.'
        )

    @admin.action(description='Archive selected outreaches')
    def mark_as_archived(self, request, queryset):
        updated = queryset.update(status=Outreach.STATUS_ARCHIVED)

        self.message_user(
            request,
            f'{updated} outreach event(s) archived.'
        )

    @admin.action(description='Reactivate selected outreaches')
    def mark_as_active(self, request, queryset):
        updated = queryset.update(status=Outreach.STATUS_ACTIVE)

        self.message_user(
            request,
            f'{updated} outreach event(s) marked as active.'
        )


@admin.register(OutreachPatient)
class OutreachPatientAdmin(admin.ModelAdmin):

    list_display = (
        'patient',
        'outreach',
        'date_added',
        'added_by',
    )

    search_fields = (
        'patient__full_name',
        'outreach__location',
    )

    list_filter = (
        'outreach__status',
        'outreach__date',
    )

    autocomplete_fields = (
        'patient',
        'outreach',
    )


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):

    list_display = (
        'patient',
        'diagnosis',
        'created_at',
    )

    search_fields = (
        'patient__full_name',
        'diagnosis',
    )

    list_filter = ('created_at',)
