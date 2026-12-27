"""Build web previews from a renders folder. Requires Pillow."""

import argparse
import json
import re
from pathlib import Path

from PIL import Image

PT_TITLES = {
    "Feasible": "Feasible", "Orbit": "Orbit", "Move": "Move",
    "BlackHole1_OIDN": "Black Hole 1", "BlackHole2": "Black Hole 2",
    "BlackHole3": "Black Hole 3", "Heart": "Heart", "Penrose": "Penrose",
    "Cornell_noIS_noES": "Cornell Box", "Cornell_IS_noES": "Importance Sampling",
    "Cornell_IS_ES": "Explicit Sampling",
}
TWO_D_TITLES = {
    "RainbowBlackHole": "Rainbow & Black Hole", "Jimbo": "Jimbo",
    "Jimbo2": "Jimbo II", "WhiteHole": "White Hole", "Acid": "Acid",
}


def curated_paths(folder, category):
    if category == "PT":
        output = folder / "PathTracer_1009918001" / "output"
        return [(output / f"{name}.png", title) for name, title in PT_TITLES.items()]
    if category == "2DRT":
        output = folder / "light2D_1009918001" / "Light2D" / "renders"
        return [(output / f"{name}.jpg", title) for name, title in TWO_D_TITLES.items()]
    root = folder / "RayTracer_1009918001"
    selections = [
        (root / "crystal_dof.png", "Crystal · Depth of Field"),
        (root / "renders/crystal.png", "Crystal · Color"),
    ]
    excluded = re.compile(
        r"crystal|earth|rainbow|_off|^temp|^dof_2$|-ppm$|^diffuse$|"
        r"^signature$|^specular$|^full(?:_|$)|^thegreaterfull$|^alpha2?$|^antialiasing",
        re.I,
    )
    for directory in (root, root / "renders", root / "testImg"):
        for path in sorted(directory.glob("*.png")):
            if not excluded.search(path.stem):
                selections.append((path, path.stem.replace("_", " ")))
    selections.append((root / "renders/TheGreaterFull.png", "Test"))
    return selections


def build(source: Path, output: Path) -> None:
    works = []
    media = output / "selected-media"
    media.mkdir(exist_ok=True)
    for category in ("PT", "2DRT", "RT_phong"):
        folder = source / category
        if not folder.is_dir():
            raise FileNotFoundError(folder)
        for path, title in curated_paths(folder, category):
            stem = f"{category}-{len(works):04d}"
            image_name = f"{stem}.webp"
            thumb_name = f"{stem}-thumb.webp"
            with Image.open(path) as asset:
                asset.thumbnail((1200, 1200))
                asset.convert("RGB").save(media / image_name, quality=84)
                asset.thumbnail((160, 160))
                asset.convert("RGB").save(media / thumb_name, quality=77)
            works.append({
                "category": category,
                "title": title,
                "image": f"selected-media/{image_name}",
                "thumb": f"selected-media/{thumb_name}",
                "reference": "selected-media/jimbo-photo.jpg" if title.startswith("Jimbo") else None,
            })
    photo = source / "2DRT/light2D_1009918001/Light2D/Jimbo_photo.jpg"
    with Image.open(photo) as asset:
        asset.thumbnail((1200, 1200))
        asset.convert("RGB").save(media / "jimbo-photo.jpg", quality=90)
    (output / "gallery-data.js").write_text(
        "const galleryWorks = " + json.dumps(works, indent=2) + ";\n",
        encoding="utf-8",
    )
    print(f"Built {len(works)} gallery entries.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    build(parser.parse_args().source, Path(__file__).resolve().parent)
