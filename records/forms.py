
from django import forms

from .models import (
    Patient,
    VitalSign,
    Consultation,
    Note,
    Outreach,
)


# Only planned and active events are available
# for new clinical and patient-registration workflows.
AVAILABLE_OUTREACH_STATUSES = [
    Outreach.STATUS_PLANNED,
    Outreach.STATUS_ACTIVE,
]


def available_outreaches():
    return Outreach.objects.filter(
        status__in=AVAILABLE_OUTREACH_STATUSES
    ).order_by('-date')


class PatientForm(forms.ModelForm):

    dob = forms.DateField(
        label="Date of Birth",
        required=True,
        input_formats=[
            "%d/%m/%Y",
            "%Y-%m-%d",
            "%d-%m-%Y",
        ],
        widget=forms.TextInput(attrs={
            "class": "form-control dob-input",
            "id": "id_dob",
            "placeholder": "DD/MM/YYYY",
            "autocomplete": "bday",
            "inputmode": "numeric",
        })
    )

    outreach = forms.ModelChoiceField(
        queryset=available_outreaches(),
        required=False,
        label="Outreach Event",
        empty_label="Select an outreach event",
        widget=forms.Select(attrs={
            "class": "form-control"
        })
    )

    class Meta:

        model = Patient

        fields = [
            'full_name',
            'dob',
            'gender',
            'phone',
            'community',
            'allergies',
            'medical_history',
            'outreach',
        ]

        widgets = {

            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': "Enter patient's full name",
            }),

            'gender': forms.Select(attrs={
                'class': 'form-control',
            }),

            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter phone number',
            }),

            'community': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': "Enter patient's community",
            }),

            'allergies': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter known allergies, if any',
            }),

            'medical_history': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter relevant medical history',
            }),
        }


class VitalSignForm(forms.ModelForm):

    outreach = forms.ModelChoiceField(
        queryset=available_outreaches(),
        required=False,
        label="Outreach Event",
        empty_label="Select an outreach event",
        widget=forms.Select(attrs={
            'class': 'form-control',
        })
    )

    class Meta:

        model = VitalSign

        exclude = [
            'recorded_by',
            'date_recorded',
            'bmi',
        ]


class ConsultationForm(forms.ModelForm):

    outreach = forms.ModelChoiceField(
        queryset=available_outreaches(),
        required=False,
        label="Outreach Event",
        empty_label="Select an outreach event",
        widget=forms.Select(attrs={
            'class': 'form-control',
        })
    )

    class Meta:

        model = Consultation

        exclude = [
            'created_by',
            'created_at',
        ]


class NoteForm(forms.ModelForm):

    class Meta:

        model = Note

        exclude = [
            'created_by',
            'created_at',
        ]
