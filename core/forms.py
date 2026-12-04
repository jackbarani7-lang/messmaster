from django import forms
from django.contrib.auth.forms import (
    AuthenticationForm,
    UserCreationForm
)
from django.contrib.auth.models import User
from django.db import transaction
from django.utils import timezone

from .models import Student, WasteRecord


class StudentLoginForm(AuthenticationForm):
    pass


class StudentRegistrationForm(UserCreationForm):

    name = forms.CharField(max_length=100)
    room_number = forms.CharField(max_length=20)
    phone = forms.CharField(
        max_length=15,
        required=False
    )

    class Meta:
        model = User
        fields = [
            "username",
            "name",
            "room_number",
            "phone",
            "password1",
            "password2"
        ]

    def clean_room_number(self):
        room = self.cleaned_data["room_number"].strip()

        if Student.objects.filter(
            room_number__iexact=room
        ).exists():
            raise forms.ValidationError(
                "Room number already registered."
            )

        return room

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=False)

        if commit:
            user.save()

            Student.objects.create(
                user=user,
                name=self.cleaned_data["name"],
                room_number=self.cleaned_data["room_number"],
                phone=self.cleaned_data["phone"]
            )

        return user


class WasteRecordForm(forms.ModelForm):

    class Meta:
        model = WasteRecord
        fields = [
            "meal",
            "quantity_kg",
            "cost_per_kg",
            "notes"
        ]

    def clean_meal(self):
        meal = self.cleaned_data["meal"]

        if meal.date > timezone.localdate():
            raise forms.ValidationError(
                "Cannot record future food waste."
            )

        return meal