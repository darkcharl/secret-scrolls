#!/usr/bin/env python

""" Bumps a BG3 mod's meta.lsx version and packages PAK/ into release/*.pak (+ .zip) via divine.exe """

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

from version import decimal_to_version, version_to_decimal

DEFAULT_DIVINE_PATHS = [
    r"D:\Modding\BG3\LsLib\Tools\Divine.exe",
]

VERSION_ATTR_PATTERN = re.compile(
    r'(<attribute id="Version(?:64)?" type="int(?:32|64)" value=")(\d+)(")'
)


def extract_attribute(text: str, attribute_id: str) -> str:
    """ Reads a single attribute's value="..." out of an LSX attribute tag """
    pattern = re.compile(rf'<attribute id="{re.escape(attribute_id)}"[^>]*\bvalue="([^"]*)"')
    match = pattern.search(text)
    if not match:
        raise ValueError(f"attribute '{attribute_id}' not found")
    return match.group(1)


def find_meta_lsx(project_root: Path) -> Path:
    """ Locates the single meta.lsx under PAK/Mods/*/meta.lsx """
    matches = list(project_root.glob("PAK/Mods/*/meta.lsx"))
    if not matches:
        raise FileNotFoundError(f"no meta.lsx found under {project_root / 'PAK' / 'Mods'}")
    if len(matches) > 1:
        raise FileNotFoundError(
            f"multiple meta.lsx found under {project_root / 'PAK' / 'Mods'}: {matches}")
    return matches[0]


def find_divine(explicit: str = None) -> Path:
    """ Resolves divine.exe path from an explicit arg, env var, or known install paths """
    if explicit:
        path = Path(explicit)
        if not path.is_file():
            raise FileNotFoundError(f"divine.exe not found at {path}")
        return path

    env_path = os.environ.get("DIVINE_EXE")
    if env_path and Path(env_path).is_file():
        return Path(env_path)

    for candidate in DEFAULT_DIVINE_PATHS:
        if Path(candidate).is_file():
            return Path(candidate)

    raise FileNotFoundError(
        "divine.exe not found; pass --divine or set the DIVINE_EXE environment variable")


def bump_version(version: tuple, component: str) -> tuple:
    """ Bumps one component of a (major, minor, revision, build) tuple, resetting lower components """
    major, minor, revision, build = version
    if component == "major":
        return (major + 1, 0, 0, 0)
    if component == "minor":
        return (major, minor + 1, 0, 0)
    if component == "revision":
        return (major, minor, revision + 1, 0)
    return (major, minor, revision, build + 1)


def parse_version(version: str) -> tuple:
    """ Parses a 'major.minor.revision.build' string into a tuple of ints """
    parts = version.split('.')
    if len(parts) != 4:
        raise ValueError(f"expected major.minor.revision.build, got '{version}'")
    return tuple(int(p) for p in parts)


def format_version(version: tuple) -> str:
    return '.'.join(str(v) for v in version)


def read_module_info_versions(text: str):
    """
    Returns (prefix, module_info_text, matches) where matches are the Version
    attribute regex matches found within the ModuleInfo node (own attribute
    and its nested PublishVersion attribute). Versions outside of ModuleInfo
    (e.g. a Dependencies/ModuleShortDesc referencing another mod) are excluded.
    """
    marker = '<node id="ModuleInfo">'
    module_info_idx = text.index(marker)
    prefix, module_info_text = text[:module_info_idx], text[module_info_idx:]
    matches = list(VERSION_ATTR_PATTERN.finditer(module_info_text))
    if len(matches) != 2:
        raise ValueError(
            f"expected 2 Version attributes in ModuleInfo (own + PublishVersion), found {len(matches)}")
    values = {int(m.group(2)) for m in matches}
    if len(values) != 1:
        raise ValueError(f"ModuleInfo and PublishVersion versions disagree: {values}")
    return prefix, module_info_text, matches


def write_version(meta_path: Path, new_value: int) -> int:
    """ Replaces the ModuleInfo + PublishVersion version values, returns the old value """
    text = meta_path.read_text(encoding="utf-8")
    prefix, module_info_text, matches = read_module_info_versions(text)
    old_value = int(matches[0].group(2))
    new_module_info_text = VERSION_ATTR_PATTERN.sub(
        rf'\g<1>{new_value}\g<3>', module_info_text)
    meta_path.write_text(prefix + new_module_info_text, encoding="utf-8")
    return old_value


def pack(divine_exe: Path, source: Path, destination: Path):
    destination.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(divine_exe), "-g", "bg3",
        "-a", "create-package",
        "-s", str(source),
        "-d", str(destination),
        "-l", "all",
    ]
    subprocess.run(cmd, check=True)


def find_existing_zip(release_dir: Path, default_name: str) -> Path:
    """ Reuses the single existing .zip in release/, if any, so re-releases update it in place """
    existing = list(release_dir.glob("*.zip"))
    if len(existing) > 1:
        raise FileNotFoundError(
            f"multiple .zip files found in {release_dir}, pass --zip-name to disambiguate: {existing}")
    if existing:
        return existing[0]
    return release_dir / f"{default_name}.zip"


def build_info_json(*, mod_name: str, uuid: str, folder_name: str, description: str,
                     version: str, md5: str = "") -> str:
    data = {
        "mods": [
            {
                "modName": mod_name,
                "UUID": uuid,
                "folderName": folder_name,
                "Description": description,
                "version": version,
                "MD5": md5,
            }
        ]
    }
    return json.dumps(data, indent=2)


def md5_of(path: Path) -> str:
    digest = hashlib.md5()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def write_zip(zip_path: Path, pak_path: Path, info_json: str):
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(pak_path, arcname=pak_path.name)
        zf.writestr("info.json", info_json)


def main():
    parser = argparse.ArgumentParser(
        description="Bumps a BG3 mod's meta.lsx version and packages it into release/*.pak")
    parser.add_argument("project_root", nargs="?", default=None,
                        help="mod project root, containing PAK/ and release/ "
                             "(defaults to the parent of this script when it lives in release/)")

    bump_group = parser.add_mutually_exclusive_group()
    bump_group.add_argument("--major", action="store_const", dest="component", const="major")
    bump_group.add_argument("--minor", action="store_const", dest="component", const="minor")
    bump_group.add_argument("--revision", action="store_const", dest="component", const="revision")
    bump_group.add_argument("--build", action="store_const", dest="component", const="build")
    bump_group.add_argument("--set-version", metavar="MAJOR.MINOR.REVISION.BUILD",
                             help="set an explicit version instead of bumping")
    bump_group.add_argument("--keep-version", action="store_const", dest="component", const="keep",
                             help="don't touch the version, just (re)pack and (re)zip the current one")
    parser.set_defaults(component="build")

    parser.add_argument("--divine", help="path to divine.exe")
    parser.add_argument("--pak-name", help="output .pak filename, without extension (defaults to mod folder name)")
    parser.add_argument("--zip-name", help="output .zip filename, without extension "
                                            "(defaults to the existing release/*.zip, or --pak-name)")
    parser.add_argument("--skip-pack", action="store_true", help="only bump the version, skip packaging")
    parser.add_argument("--skip-zip", action="store_true", help="skip building/updating the release .zip")
    parser.add_argument("--md5", action="store_true", help="compute and embed the .pak's MD5 hash in info.json")
    parser.add_argument("--dry-run", action="store_true", help="print planned changes without writing or packing")
    args = parser.parse_args()

    if args.project_root:
        project_root = Path(args.project_root).resolve()
    else:
        script_dir = Path(__file__).resolve().parent
        parent = script_dir.parent
        project_root = parent if (parent / "PAK").is_dir() else Path.cwd()
    meta_path = find_meta_lsx(project_root)
    mod_folder = meta_path.parent.name

    text = meta_path.read_text(encoding="utf-8")
    _, module_info_text, matches = read_module_info_versions(text)
    current_value = int(matches[0].group(2))
    current_version = decimal_to_version(current_value)
    uuid = extract_attribute(module_info_text, "UUID")
    description = extract_attribute(module_info_text, "Description")

    if args.set_version:
        new_version = parse_version(args.set_version)
    elif args.component == "keep":
        new_version = current_version
    else:
        new_version = bump_version(current_version, args.component)
    new_value = version_to_decimal(format_version(new_version))

    pak_name = args.pak_name or mod_folder
    destination = project_root / "release" / f"{pak_name}.pak"
    release_dir = project_root / "release"
    zip_destination = (release_dir / f"{args.zip_name}.zip" if args.zip_name
                        else find_existing_zip(release_dir, pak_name))

    print(f"meta.lsx:  {meta_path}")
    print(f"version:   {format_version(current_version)} -> {format_version(new_version)}")
    print(f"version64: {current_value} -> {new_value}")
    print(f"pak:       {destination}")
    if not args.skip_zip:
        print(f"zip:       {zip_destination}")

    if args.dry_run:
        print("dry run, no changes made")
        return

    if new_value != current_value:
        write_version(meta_path, new_value)

    if args.skip_pack:
        return

    divine_exe = find_divine(args.divine)
    pack(divine_exe, project_root / "PAK", destination)

    if not args.skip_zip:
        md5 = md5_of(destination) if args.md5 else ""
        info_json = build_info_json(
            mod_name=mod_folder, uuid=uuid, folder_name=mod_folder,
            description=description, version=format_version(new_version), md5=md5)
        write_zip(zip_destination, destination, info_json)

    print("done")


if __name__ == "__main__":
    main()
