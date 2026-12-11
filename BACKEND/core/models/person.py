from django.db import models
from core.utils import uppercase_fields


class Person(models.Model):

    GENDER_CHOICES = [
        ("MALE", "Male"),
        ("FEMALE", "Female"),
        ("PREFER_NOT_TO_SAY", "Prefer not to say"),
    ]

    # Personal information
    first_name = models.CharField(max_length=100)

    middle_name = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    last_name = models.CharField(max_length=100)

    suffix = models.CharField(
        max_length=20,
        blank=True,
        null=True
    )

    date_of_birth = models.DateField(
        null=True,
        blank=True
    )

    gender = models.CharField(
        max_length=20,
        choices=GENDER_CHOICES,
        null=True,
        blank=True
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    @property
    def full_name(self):
        parts = [
            self.first_name,
            self.middle_name,
            self.last_name,
            self.suffix,
        ]
        return " ".join(part for part in parts if part)

    def __str__(self):
        return self.full_name

    def save(self, *args, **kwargs):
        uppercase_fields(
            self,
            [
                "first_name",
                "middle_name",
                "last_name",
                "suffix",
                "gender",
            ]
        )

        super().save(*args, **kwargs)
