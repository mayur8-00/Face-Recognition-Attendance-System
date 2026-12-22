
from django import forms
from .models import Person


class PersonForm(forms.ModelForm):

    class Meta:
        model = Person

        fields = [
            "full_name",
            "employee_id",
            "email",
            "phone",
            "department",
            "designation",
            "joining_date",
        ]

        widgets = {
            "full_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter full name"
            }),

            "employee_id": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter employee ID"
            }),

            "email": forms.EmailInput(attrs={
                "class": "form-control",
                "placeholder": "Enter email address"
            }),

            "phone": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter phone number"
            }),

            "department": forms.Select(attrs={
                "class": "form-select"
            }),

            "designation": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "e.g. Python Developer"
            }),

            "joining_date": forms.DateInput(attrs={
                "class": "form-control",
                "type": "date"
            }),
        }

    def clean_phone(self):
        phone = self.cleaned_data.get("phone", "").strip()

        if phone and not phone.isdigit():
            raise forms.ValidationError(
                "Phone number must contain digits only."
            )

        if phone and len(phone) != 10:
            raise forms.ValidationError(
                "Enter a valid 10-digit phone number."
            )

        return phone
