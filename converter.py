from pathlib import Path
from dataclasses import dataclass, field
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
import os
import tempfile

from PIL import Image
from pillow_heif import register_heif_opener


register_heif_opener(decode_threads=1)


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
            image.save(temporary, "PNG", compress_level=3)
        os.replace(temporary, destination)
    finally:
        Path(temporary).unlink(missing_ok=True)


def get_destination(source: Path, folder: Path) -> Path:
    output_folder = folder / "PNG"

    relative_path = source.relative_to(folder)

    destination = output_folder / relative_path
    return destination.with_suffix(".png")


def unique_destination(destination: Path, reserved=()) -> Path:
    candidate = destination
    index = 1
    while candidate.exists() or candidate in reserved:
        candidate = destination.with_name(f"{destination.stem}_{index}{destination.suffix}")
        index += 1
    return candidate


@dataclass
class ConversionResult:
    converted: int = 0
    skipped: list[str] = field(default_factory=list)
    failed: list[tuple[str, str]] = field(default_factory=list)


def conversion_workers():
    """Keep memory/CPU usage bounded, including machines with unknown CPU count."""
    return min(2, os.cpu_count() or 1)


def convert_batch(files, folder, resolve_conflict, report_progress):
    """Coordinate conflicts serially and keep at most two conversions in flight."""
    result = ConversionResult()
    policy = None
    processed = 0
    pending = {}
    total = len(files)

    def progress():
        nonlocal processed
        processed += 1
        report_progress(processed, total)

    def finish(future):
        relative, destination = pending.pop(future)
        try:
            future.result()
            result.converted += 1
        except Exception as error:
            result.failed.append((relative, str(error)))
        progress()

    workers = conversion_workers()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for source in files:
            if len(pending) >= workers:
                completed, _ = wait(pending, return_when=FIRST_COMPLETED)
                for future in completed:
                    finish(future)
            relative = str(source.relative_to(folder))
            destination = get_destination(source, folder)
            # A previous source may map to this same output. Finish it before
            # deciding whether to overwrite, rename or skip the next source.
            for future, (_, active_destination) in list(pending.items()):
                if active_destination == destination:
                    finish(future)
            try:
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
                    progress()
                    continue
                if action == "unique":
                    destination = unique_destination(destination, {d for _, d in pending.values()})
                future = pool.submit(convert_heic_to_png, source, destination)
                pending[future] = (relative, destination)
            except Exception as error:
                result.failed.append((relative, str(error)))
                progress()
        while pending:
            completed, _ = wait(pending, return_when=FIRST_COMPLETED)
            for future in completed:
                finish(future)
    return result
