from datetime import datetime, timedelta

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone

from .booking import all_start_times
from .models import Service, User


class SignUpForm(UserCreationForm):
    is_provider = forms.BooleanField(required=False, label="I want to offer services")

    class Meta:
        model = User
        fields = ["username", "email", "is_provider"]


class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = ["title", "category", "city", "description", "price", "duration_minutes", "is_active"]


class BookingForm(forms.Form):
    date = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))
    time = forms.TypedChoiceField(
        choices=[(t.strftime("%H:%M"), t.strftime("%H:%M")) for t in all_start_times()],
        coerce=lambda v: datetime.strptime(v, "%H:%M").time(),
    )
    address = forms.CharField(max_length=200)
    note = forms.CharField(max_length=500, required=False, widget=forms.Textarea(attrs={"rows": 3}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        today = timezone.localdate()
        self.fields["date"].widget.attrs.update(min=today.isoformat(), max=(today + timedelta(days=60)).isoformat())

    def clean_date(self):
        day = self.cleaned_data["date"]
        today = timezone.localdate()
        if not today <= day <= today + timedelta(days=60):
            raise forms.ValidationError("Choose a date within the next 60 days.")
        return day
