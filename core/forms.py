
from django import forms
from .models import WasteRecord


class StudentLoginForm(forms.Form):
    name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Enter your name"
        })
    )

    room_number = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Enter room number"
        })
    )


class WasteRecordForm(forms.ModelForm):
    class Meta:
        model = WasteRecord
        fields = ["meal", "quantity_kg", "cost_per_kg", "notes"]
        widgets = {
            "meal": forms.Select(attrs={"class": "form-control"}),
            "quantity_kg": forms.NumberInput(attrs={
                "class": "form-control",
                "step": "0.01",
                "min": "0.01"
            }),
            "cost_per_kg": forms.NumberInput(attrs={
                "class": "form-control",
                "step": "0.01",
                "min": "0"
            }),
            "notes": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3
            }),
        }
