
from django.db import models
from django.contrib.auth.models import User


class Outreach(models.Model):

    STATUS_PLANNED = 'planned'
    STATUS_ACTIVE = 'active'
    STATUS_COMPLETED = 'completed'
    STATUS_ARCHIVED = 'archived'

    STATUS_CHOICES = [
        (STATUS_PLANNED, 'Planned'),
        (STATUS_ACTIVE, 'Active'),
        (STATUS_COMPLETED, 'Completed'),
        (STATUS_ARCHIVED, 'Archived'),
    ]

    location = models.CharField(max_length=200)
    date = models.DateField()

    team = models.TextField(
        help_text="Names of volunteers or staff"
    )

    summary = models.TextField(
        blank=True,
        null=True
    )

    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PLANNED
    )

    def __str__(self):
        return f"{self.location} - {self.date.strftime('%Y-%m-%d')}"

    @property
    def is_available_for_registration(self):
        return self.status in [
            self.STATUS_PLANNED,
            self.STATUS_ACTIVE
        ]


class Patient(models.Model):

    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
    ]

    full_name = models.CharField(max_length=100)

    dob = models.DateField(
        verbose_name="Date of Birth"
    )

    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES
    )

    phone = models.CharField(
        max_length=20,
        blank=True
    )

    community = models.CharField(max_length=100)

    allergies = models.TextField(blank=True)

    medical_history = models.TextField(blank=True)

    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True
    )

    date_registered = models.DateTimeField(
        auto_now_add=True
    )

    # Existing relationship retained for compatibility
    # with your current patient registration view.
    outreach = models.ForeignKey(
        Outreach,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    # New relationship: a patient can attend multiple outreaches.
    outreaches = models.ManyToManyField(
        Outreach,
        through='OutreachPatient',
        related_name='patients',
        blank=True
    )

    def __str__(self):
        return self.full_name


class OutreachPatient(models.Model):
    """
    Connects patients to individual outreach events.

    This allows one patient to participate in multiple
    outreach events without creating duplicate patient records.
    """

    outreach = models.ForeignKey(
        Outreach,
        on_delete=models.CASCADE,
        related_name='participants'
    )

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='outreach_history'
    )

    date_added = models.DateTimeField(
        auto_now_add=True
    )

    added_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    class Meta:
        ordering = ['-date_added']

        constraints = [
            models.UniqueConstraint(
                fields=['outreach', 'patient'],
                name='unique_patient_per_outreach'
            )
        ]

    def __str__(self):
        return f"{self.patient.full_name} - {self.outreach.location}"


class VitalSign(models.Model):

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE
    )

    bp_systolic = models.IntegerField(
        blank=True,
        null=True,
        verbose_name="Systolic BP"
    )

    bp_diastolic = models.IntegerField(
        blank=True,
        null=True,
        verbose_name="Diastolic BP"
    )

    temp_c = models.FloatField(
        blank=True,
        null=True,
        verbose_name="Temperature (°C)"
    )

    heart_rate = models.IntegerField(
        blank=True,
        null=True
    )

    spo2 = models.IntegerField(
        blank=True,
        null=True,
        verbose_name="SpO₂ (%)"
    )

    glucose = models.FloatField(
        blank=True,
        null=True,
        verbose_name="Glucose (mmol/L)"
    )

    weight = models.FloatField(
        blank=True,
        null=True,
        help_text="In kilograms"
    )

    height = models.FloatField(
        blank=True,
        null=True,
        help_text="In centimeters"
    )

    bmi = models.FloatField(
        blank=True,
        null=True,
        help_text="Auto-calculated"
    )

    date_recorded = models.DateTimeField(
        auto_now_add=True
    )

    recorded_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True
    )

    outreach = models.ForeignKey(
        Outreach,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    def save(self, *args, **kwargs):

        if self.height and self.weight and self.height > 0:
            self.bmi = round(
                self.weight / ((self.height / 100) ** 2),
                2
            )
        else:
            self.bmi = None

        super().save(*args, **kwargs)

    def __str__(self):
        return (
            f"Vitals for {self.patient.full_name} "
            f"on {self.date_recorded.strftime('%Y-%m-%d')}"
        )


class Consultation(models.Model):

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE
    )

    notes = models.TextField()

    diagnosis = models.TextField()

    prescription = models.TextField(blank=True)

    referred_to = models.CharField(
        max_length=100,
        blank=True
    )

    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    outreach = models.ForeignKey(
        Outreach,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    def __str__(self):
        return (
            f"Consultation for {self.patient.full_name} "
            f"on {self.created_at.strftime('%Y-%m-%d')}"
        )


class Note(models.Model):

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE
    )

    diagnosis = models.CharField(
        max_length=500,
        null=True,
        blank=True
    )

    notes = models.TextField()

    referred_to = models.CharField(
        max_length=100,
        blank=True
    )

    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return (
            f"Consultation for {self.patient.full_name} "
            f"on {self.created_at.strftime('%Y-%m-%d')}"
        )
