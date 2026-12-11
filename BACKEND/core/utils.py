def uppercase_fields(instance, fields):
    """
    Convert selected text fields to uppercase
    before saving a model instance.
    """

    for field in fields:
        value = getattr(instance, field, None)

        if isinstance(value, str):
            setattr(instance, field, value.strip().upper())
