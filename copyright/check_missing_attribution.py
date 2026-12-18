"""Report flag and portrait images missing attribution in the copyright tables."""

import sys

if __package__:
    from .sort_statuses import COPYRIGHT_DIR, alphabetical_key, parse_status_row
else:
    from sort_statuses import COPYRIGHT_DIR, alphabetical_key, parse_status_row


IMAGE_EXTENSIONS = {".avif", ".bmp", ".gif", ".jpeg", ".jpg", ".png", ".svg", ".tga", ".webp"}
MISSING_STATUSES = {"", "-", "—", "?", "n/a", "none", "tbd", "uncredited", "unknown"}


def read_attributed_names(status_file, name_heading):
    """Collect asset names with a creator, source status, or license entry."""
    names = set()
    for line in status_file.read_text(encoding="utf-8").splitlines():
        row = parse_status_row(line)
        if row is None:
            continue
        name, status = row
        if name not in {name_heading, "---"} and status.casefold() not in MISSING_STATUSES:
            names.add(name)
    return names


def report_missing_attribution(asset_folder, status_file, name_heading):
    """Print the images missing a filled-in row and return their count."""
    if not asset_folder.is_dir():
        raise FileNotFoundError(f"Asset folder not found: {asset_folder}")

    attributed_names = read_attributed_names(status_file, name_heading)
    images = [
        path.relative_to(asset_folder)
        for path in asset_folder.rglob("*")
        if path.suffix.casefold() in IMAGE_EXTENSIONS and path.is_file()
    ]
    missing = [path for path in images if path.stem not in attributed_names]

    print(f"{asset_folder.name}: {len(missing)} of {len(images)} images missing attribution "
          f"in {status_file.name}")
    for path in sorted(missing, key=lambda path: alphabetical_key(path.as_posix())):
        print(f"- {path.as_posix()}")
    return len(missing)


def main():
    missing_count = 0
    try:
        for asset_type, name_heading in (("flags", "Flag name"), ("portraits", "Portrait name")):
            missing_count += report_missing_attribution(
                COPYRIGHT_DIR.parent / asset_type,
                COPYRIGHT_DIR / f"{asset_type}_copyright_status.md",
                name_heading,
            )
    except (OSError, UnicodeError) as error:
        print(f"Attribution check failed: {error}", file=sys.stderr)
        return 2
    return int(missing_count > 0)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
