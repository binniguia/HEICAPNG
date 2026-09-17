from pathlib import Path
from dataclasses import dataclass, field
import os
import tempfile

from PIL import Image
from pillow_heif import register_heif_opener


register_heif_opener()


def find_heic_files(folder: Path) -> list[Path]:
    output_folder = folder / "PNG"

    files = []

    for source in folder.rglob("*"):
        if not source.is_file():
            continue

        if source.suffix.lower() != ".heic":
            continue

        if output_folder in source.parents:
            continue

        files.append(source)

    return files


def convert_heic_to_png(source: Path, destination: Path):
    destination.parent.mkdir(parents=True, exist_ok=True)
    # Publish only a complete PNG, preserving an existing file on failure.
    descriptor, temporary = tempfile.mkstemp(suffix=".png", dir=destination.parent)
    os.close(descriptor)
    try:
        with Image.open(source) as image:
            image.save(temporary, "PNG")
        os.replace(temporary, destination)
    finally:
        Path(temporary).unlink(missing_ok=True)


def get_destination(source: Path, folder: Path) -> Path:
    output_folder = folder / "PNG"

    relative_path = source.relative_to(folder)

    destination = output_folder / relative_path
    return destination.with_suffix(".png")


def unique_destination(destination: Path) -> Path:
    candidate = destination
    index = 1
    while candidate.exists():
        candidate = destination.with_name(f"{destination.stem}_{index}{destination.suffix}")
        index += 1
    return candidate


@dataclass
class ConversionResult:
    converted: int = 0
    skipped: list[str] = field(default_factory=list)
    failed: list[tuple[str, str]] = field(default_factory=list)


def convert_batch(files, folder, resolve_conflict, report_progress):
    """Run a batch; callbacks keep UI decisions separate from conversion."""
    result = ConversionResult()
    policy = None
    for index, source in enumerate(files, 1):
        relative = str(source.relative_to(folder))
        try:
            destination = get_destination(source, folder)
            action = "overwrite"
            if destination.exists():
                if policy is None:
                    action, remember = resolve_conflict(source, destination)
                    if remember:
                        policy = action
                else:
                    action = policy
            if action == "skip":
                result.skipped.append(relative)
            else:
                if action == "unique":
                    destination = unique_destination(destination)
                convert_heic_to_png(source, destination)
                result.converted += 1
        except Exception as error:
            result.failed.append((relative, str(error)))
        report_progress(index, len(files))
    return result

