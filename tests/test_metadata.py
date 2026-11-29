from unittest.mock import Mock

from PIL import Image, ImageCms

from sabl_images.services.metadata import display_rgba, image_metadata


def test_display_converts_embedded_profile_and_preserves_alpha() -> None:
    image = Image.new("RGBA", (2, 1), (200, 50, 10, 123))
    profile = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB"))
    image.info["icc_profile"] = profile.tobytes()

    result = display_rgba(image)

    assert result.mode == "RGBA"
    assert result.getpixel((0, 0)) == (200, 50, 10, 123)


def test_display_handles_missing_conversion_result(monkeypatch) -> None:
    image = Image.new("RGBA", (2, 1), (20, 40, 60, 80))
    profile = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB"))
    image.info["icc_profile"] = profile.tobytes()
    monkeypatch.setattr(ImageCms, "profileToProfile", Mock(return_value=None))

    result = display_rgba(image)

    assert result.mode == "RGBA"
    assert result.getpixel((0, 0)) == (20, 40, 60, 80)


def test_display_handles_invalid_embedded_profile() -> None:
    image = Image.new("RGBA", (2, 1), (10, 20, 30, 40))
    image.info["icc_profile"] = b"not a profile"

    result = display_rgba(image)

    assert result.getpixel((0, 0)) == (10, 20, 30, 40)


def test_metadata_reads_camera_make_and_model() -> None:
    image = Image.new("RGB", (2, 1))
    image.getexif()[271] = "Example camera"
    image.getexif()[272] = "Model A"

    result = image_metadata(image)

    assert ("Make", "Example camera") in result
    assert ("Model", "Model A") in result
    assert ("ICC profile", "Not embedded") in result
