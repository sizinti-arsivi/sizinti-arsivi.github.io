from PIL import Image

from sizinti.covers import SIZE, TEMPLATE_SIZE, straighten


def test_straighten_maps_the_template_to_a_flat_cover():
    im = Image.new("RGB", TEMPLATE_SIZE, "white")
    im.paste((200, 0, 0), (40, 40, 200, 180))  # the cover area is red
    flat = straighten(im)
    assert flat.size == SIZE
    assert flat.getpixel((SIZE[0] // 2, SIZE[1] // 2)) == (200, 0, 0)


def test_straighten_refuses_other_images():
    import pytest

    with pytest.raises(ValueError):
        straighten(Image.new("RGB", (100, 100)))
