def clean_alt(s):
    """Alt text must not contain [ or ]: they break Medium's markdown image syntax."""
    return s.replace("[", "(").replace("]", ")")
