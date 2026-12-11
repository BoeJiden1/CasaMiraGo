
import uuid
from pathlib import Path

from django.conf import settings
from supabase import create_client


def get_supabase_client():
    """
    Create and return a Supabase client.
    """

    if not settings.SUPABASE_URL or not settings.SUPABASE_SECRET_KEY:
        raise ValueError(
            "Supabase Storage credentials are not configured."
        )

    return create_client(
        settings.SUPABASE_URL,
        settings.SUPABASE_SECRET_KEY,
    )


def upload_verification_document(file, resident_id):
    """
    Upload a resident verification document to Supabase Storage.
    """

    client = get_supabase_client()

    extension = Path(file.name).suffix.lower()

    allowed_extensions = [
        ".jpg",
        ".jpeg",
        ".png",
        ".pdf",
    ]

    if extension not in allowed_extensions:
        raise ValueError("Unsupported document file type.")

    unique_filename = f"{uuid.uuid4()}{extension}"

    file_path = f"residents/{resident_id}/{unique_filename}"

    file_content = file.read()

    client.storage.from_(
        settings.SUPABASE_STORAGE_BUCKET
    ).upload(
        path=file_path,
        file=file_content,
        file_options={
            "content-type": file.content_type,
            "upsert": "false",
        },
    )

    return file_path


def generate_verification_document_url(file_path, expires_in=300):
    """
    Generate a temporary signed URL for a private verification document.
    Default expiration: 300 seconds (5 minutes).
    """

    client = get_supabase_client()

    response = client.storage.from_(
        settings.SUPABASE_STORAGE_BUCKET
    ).create_signed_url(
        file_path,
        expires_in,
    )

    signed_url = response.get("signedURL")

    if not signed_url:
        raise ValueError(
            "Unable to generate verification document URL."
        )

    return signed_url
