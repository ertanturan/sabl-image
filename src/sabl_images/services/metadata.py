from io import BytesIO

from PIL import ExifTags, Image, ImageCms


def image_metadata(image: Image.Image) -> tuple[tuple[str, str], ...]:
    entries = [("Colour mode", image.mode)]
    profile = image.info.get("icc_profile")
    entries.append(("ICC profile", "Embedded" if profile else "Not embedded"))
    try:
        exif = image.getexif()
        for tag, value in exif.items():
            if tag not in (34665, 34853, 37500) and not isinstance(value, bytes):
                entries.append((ExifTags.TAGS.get(tag, str(tag)), str(value)[:500]))
        for tag, value in exif.get_ifd(34665).items():
            if not isinstance(value, bytes):
                entries.append((ExifTags.TAGS.get(tag, str(tag)), str(value)[:500]))
    except (OSError, ValueError, TypeError, KeyError, SyntaxError):
        pass
    return tuple(entries)


def display_rgba(image: Image.Image) -> Image.Image:
    profile = image.info.get("icc_profile")
    rgba = image.convert("RGBA")
    if not isinstance(profile, bytes) or not profile:
        return rgba
    try:
        source = ImageCms.getOpenProfile(BytesIO(profile))
        target = ImageCms.createProfile("sRGB")
        base = image if image.mode in ("RGB", "CMYK", "LAB", "L") else image.convert("RGB")
        corrected = ImageCms.profileToProfile(base, source, target, outputMode="RGB")
        if corrected is None:
            return rgba
        corrected.putalpha(rgba.getchannel("A"))
        return corrected
    except (ImageCms.PyCMSError, OSError, ValueError, TypeError):
        return rgba
