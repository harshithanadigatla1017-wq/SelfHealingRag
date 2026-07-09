def calculate_confidence(chunks):
    """
    Very simple confidence calculation based on
    the number of retrieved chunks.
    """

    if not chunks:
        return 0

    if len(chunks) >= 5:
        return 98

    if len(chunks) == 4:
        return 95

    if len(chunks) == 3:
        return 90

    if len(chunks) == 2:
        return 80

    return 70