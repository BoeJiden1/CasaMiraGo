
from django.db import models

from .person import Person
from .resident import ResidentProfile
from .representative_application import RepresentativeApplication

from core.utils import uppercase_fields


class ResidentVerificationDocument(models.Model):

    DOCUMENT_TYPES = [
        ("GOVERNMENT_ID", "Government ID"),
        ("PROOF_OF_OWNERSHIP", "Proof of Ownership"),
        ("UTILITY_BILL", "Utility Bill"),
        ("AUTHORIZATION_LETTER", "Authorization Letter"),
        ("OTHER", "Other"),
    ]

    VERIFICATION_STATUS = [
        ("PENDING", "Pending"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
    ]

    # Person whose information is being verified.
    # Null for documents attached to a representative application.
    person = models.ForeignKey(
        Person,
        on_delete=models.PROTECT,
        related_name="verification_documents",
        null=True,
        blank=True,
    )

    # Resident account that uploaded the document.
    uploaded_by = models.ForeignKey(
        ResidentProfile,
        on_delete=models.PROTECT,
        related_name="uploaded_documents",
    )

    # Application associated with homeowner-related evidence.
    representative_application = models.ForeignKey(
        RepresentativeApplication,
        on_delete=models.PROTECT,
        related_name="verification_documents",
        null=True,
        blank=True,
    )

    document_type = models.CharField(
        max_length=30,
        choices=DOCUMENT_TYPES,
    )

    document_name = models.CharField(max_length=150)

    file_path = models.CharField(max_length=500)

    verification_status = models.CharField(
        max_length=20,
        choices=VERIFICATION_STATUS,
        default="PENDING",
    )

    admin_remarks = models.TextField(
        blank=True,
        null=True,
    )

    reviewed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):

        if self.person:
            subject = self.person.full_name

        elif self.representative_application:
            subject = (
                f"Representative Application "
                f"#{self.representative_application.id}"
            )

        else:
            subject = "Unassigned Document"

        return f"{self.document_name} - {subject}"

    def save(self, *args, **kwargs):

        uppercase_fields(
            self,
            [
                "document_type",
                "document_name",
                "verification_status",
                "admin_remarks",
            ],
        )

        super().save(*args, **kwargs)
