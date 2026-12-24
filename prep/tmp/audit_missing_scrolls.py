#!/usr/bin/env python3
"""Compare vanilla BG3 class/item spells against vanilla scrolls and Secret Scrolls."""

from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path

SOURCE = Path(r"D:\Modding\BG3\Source")
AUDIT = Path(r"D:\Modding\BG3\_scroll_audit")
LOCA = Path(
    r"D:\Modding\BG3\bg3-modders-multitool-fork\UnpackedData\English\Localization\English\english.loca.xml"
)
MOD_ROOT = Path(r"c:\Users\darkcharl\src\Scrolls")

SPELL_FILES = [
    SOURCE / r"Shared\Public\Shared\Stats\Generated\Data\Spell_Target.txt",
    SOURCE / r"Shared\Public\Shared\Stats\Generated\Data\Spell_Shout.txt",
    SOURCE / r"Shared\Public\Shared\Stats\Generated\Data\Spell_Projectile.txt",
    SOURCE / r"Shared\Public\Shared\Stats\Generated\Data\Spell_ProjectileStrike.txt",
    SOURCE / r"Shared\Public\Shared\Stats\Generated\Data\Spell_Zone.txt",
    SOURCE / r"Shared\Public\Shared\Stats\Generated\Data\Spell_Throw.txt",
    SOURCE / r"Shared\Public\Shared\Stats\Generated\Data\Spell_Teleportation.txt",
    SOURCE / r"Shared\Public\Shared\Stats\Generated\Data\Spell_Rush.txt",
    SOURCE / r"Shared\Public\SharedDev\Stats\Generated\Data\Spell_Target.txt",
    SOURCE / r"Shared\Public\SharedDev\Stats\Generated\Data\Spell_Shout.txt",
    SOURCE / r"Shared\Public\SharedDev\Stats\Generated\Data\Spell_Projectile.txt",
    SOURCE / r"Shared\Public\SharedDev\Stats\Generated\Data\Spell_ProjectileStrike.txt",
    SOURCE / r"Shared\Public\SharedDev\Stats\Generated\Data\Spell_Zone.txt",
    SOURCE / r"Shared\Public\SharedDev\Stats\Generated\Data\Spell_Throw.txt",
    SOURCE / r"Shared\Public\SharedDev\Stats\Generated\Data\Spell_Teleportation.txt",
    SOURCE / r"Shared\Public\SharedDev\Stats\Generated\Data\Spell_Rush.txt",
    SOURCE / r"Shared\Public\SharedDev\Stats\Generated\Data\Spell_Wall.txt",
    SOURCE / r"Gustav\Public\Gustav\Stats\Generated\Data\Spell_Target.txt",
    SOURCE / r"Gustav\Public\Gustav\Stats\Generated\Data\Spell_Shout.txt",
    SOURCE / r"Gustav\Public\Gustav\Stats\Generated\Data\Spell_Projectile.txt",
    SOURCE / r"Gustav\Public\Gustav\Stats\Generated\Data\Spell_ProjectileStrike.txt",
    SOURCE / r"Gustav\Public\Gustav\Stats\Generated\Data\Spell_Zone.txt",
    SOURCE / r"Gustav\Public\Gustav\Stats\Generated\Data\Spell_Throw.txt",
    SOURCE / r"Gustav\Public\Gustav\Stats\Generated\Data\Spell_Teleportation.txt",
    SOURCE / r"Gustav\Public\Gustav\Stats\Generated\Data\Spell_Rush.txt",
    SOURCE / r"Gustav\Public\GustavDev\Stats\Generated\Data\Spell_Target.txt",
    SOURCE / r"Gustav\Public\GustavDev\Stats\Generated\Data\Spell_Shout.txt",
    SOURCE / r"Gustav\Public\GustavDev\Stats\Generated\Data\Spell_Projectile.txt",
    SOURCE / r"Gustav\Public\GustavDev\Stats\Generated\Data\Spell_ProjectileStrike.txt",
    SOURCE / r"Gustav\Public\GustavDev\Stats\Generated\Data\Spell_Zone.txt",
    SOURCE / r"Gustav\Public\GustavDev\Stats\Generated\Data\Spell_Throw.txt",
    SOURCE / r"Gustav\Public\GustavDev\Stats\Generated\Data\Spell_Teleportation.txt",
    SOURCE / r"Gustav\Public\GustavDev\Stats\Generated\Data\Spell_Rush.txt",
    SOURCE / r"Gustav\Public\GustavDev\Stats\Generated\Data\Spell_Wall.txt",
    AUDIT / r"GustavX\Spell_Target.txt",
    AUDIT / r"GustavX\Spell_Shout.txt",
    AUDIT / r"GustavX\Spell_Projectile.txt",
    AUDIT / r"GustavX\Spell_Throw.txt",
    AUDIT / r"GustavX\Spell_Zone.txt",
]

SPELLLIST_FILES = [
    SOURCE / r"Shared\Public\Shared\Lists\SpellLists.lsx",
    SOURCE / r"Shared\Public\SharedDev\Lists\SpellLists.lsx",
    AUDIT / r"GustavX\SpellLists.lsx",
]

ITEM_STAT_FILES = [
    SOURCE / r"Shared\Public\Shared\Stats\Generated\Data\Armor.txt",
    SOURCE / r"Shared\Public\Shared\Stats\Generated\Data\Weapon.txt",
    SOURCE / r"Shared\Public\Shared\Stats\Generated\Data\Object.txt",
    SOURCE / r"Shared\Public\SharedDev\Stats\Generated\Data\Armor.txt",
    SOURCE / r"Shared\Public\SharedDev\Stats\Generated\Data\Weapon.txt",
    SOURCE / r"Shared\Public\SharedDev\Stats\Generated\Data\Object.txt",
    SOURCE / r"Gustav\Public\Gustav\Stats\Generated\Data\Armor.txt",
    SOURCE / r"Gustav\Public\Gustav\Stats\Generated\Data\Weapon.txt",
    SOURCE / r"Gustav\Public\Gustav\Stats\Generated\Data\Object.txt",
    SOURCE / r"Gustav\Public\GustavDev\Stats\Generated\Data\Armor.txt",
    SOURCE / r"Gustav\Public\GustavDev\Stats\Generated\Data\Weapon.txt",
    SOURCE / r"Gustav\Public\GustavDev\Stats\Generated\Data\Object.txt",
    AUDIT / r"GustavX\Armor.txt",
    AUDIT / r"GustavX\Weapon.txt",
]

PASSIVE_FILES = [
    SOURCE / r"Shared\Public\Shared\Stats\Generated\Data\Passive.txt",
    SOURCE / r"Shared\Public\SharedDev\Stats\Generated\Data\Passive.txt",
    SOURCE / r"Gustav\Public\Gustav\Stats\Generated\Data\Passive.txt",
    SOURCE / r"Gustav\Public\GustavDev\Stats\Generated\Data\Passive.txt",
    AUDIT / r"GustavX\Passive.txt",
]

STATUS_FILES = [
    SOURCE / r"Shared\Public\Shared\Stats\Generated\Data\Status_BOOST.txt",
    SOURCE / r"Shared\Public\SharedDev\Stats\Generated\Data\Status_BOOST.txt",
    SOURCE / r"Gustav\Public\Gustav\Stats\Generated\Data\Status_BOOST.txt",
    SOURCE / r"Gustav\Public\GustavDev\Stats\Generated\Data\Status_BOOST.txt",
    AUDIT / r"GustavX\Status_BOOST.txt",
]

OBJECT_FILES = [
    SOURCE / r"Shared\Public\Shared\Stats\Generated\Data\Object.txt",
    SOURCE / r"Shared\Public\SharedDev\Stats\Generated\Data\Object.txt",
    SOURCE / r"Gustav\Public\Gustav\Stats\Generated\Data\Object.txt",
    SOURCE / r"Gustav\Public\GustavDev\Stats\Generated\Data\Object.txt",
]

ROOT_TEMPLATE_FILES = [
    SOURCE / r"Shared\Public\Shared\RootTemplates\_merged.lsx",
    SOURCE / r"Shared\Public\SharedDev\RootTemplates\_merged.lsx",
    SOURCE / r"Gustav\Public\Gustav\RootTemplates\_merged.lsx",
    SOURCE / r"Gustav\Public\GustavDev\RootTemplates\_merged.lsx",
]

ENTRY_RE = re.compile(r'^new entry "([^"]+)"')
USING_RE = re.compile(r'^using "([^"]+)"')
DATA_RE = re.compile(r'^data "([^"]+)" "(.*)"\s*$')
UNLOCK_RE = re.compile(r"UnlockSpell\(([^)]+)\)")
LOCA_RE = re.compile(r'<content contentuid="([^"]+)" version="[^"]*">(.*?)</content>')
SPELLLIST_RE = re.compile(
    r'<attribute id="Name" type="FixedString" value="([^"]+)"/>\s*'
    r'<attribute id="Spells" type="LSString" value="([^"]*)"/>\s*'
    r'<attribute id="UUID" type="guid" value="([^"]+)"/>',
    re.S,
)

CLASS_LIST_SKIP = re.compile(
    r"channel divinity|wild shape|maneuver|arcane shot|dirty trick|starry form|"
    r"bladesong|panache|divine strike|hound of ill omen|shadow walk|"
    r"elemental cleaver|mighty impel|boot of the giants|intoxicating|"
    r"drunken technique|sobering|champion.?challenge|turn the tide|"
    r"righteous clarity|mantle of majesty|hexblade 1$|starry map|"
    r"sneak attack|cunning action|second wind|action surge|companions|"
    r"horde breaker|arcane recovery",
    re.I,
)

CLASS_FEATURE_SPELLS = {
    "Shout_TurnUndead",
    "Shout_PreserveLife",
    "Shout_RadianceOfTheDawn",
    "Target_InvokeDuplicity",
    "Target_BlessingOfTheTrickster",
    "Target_HexbladesCurse",
    "Shout_Bladesong",
    "Target_HoundOfIllOmen",
    "Target_ShadowWalk",
    "Target_MantleOfMajesty",
    "Target_Panache",
    "Shout_ArcaneRecovery",
}


def parse_stats(path: Path) -> dict[str, dict]:
    entries: dict[str, dict] = {}
    if not path.exists():
        return entries
    current = None
    with path.open(encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            line = raw.rstrip("\n")
            m = ENTRY_RE.match(line)
            if m:
                current = {"name": m.group(1), "using": None, "data": {}}
                entries[current["name"]] = current
                continue
            if current is None:
                continue
            m = USING_RE.match(line)
            if m:
                current["using"] = m.group(1)
                continue
            m = DATA_RE.match(line)
            if m:
                current["data"][m.group(1)] = m.group(2)
    return entries


def resolve_entry(name: str, db: dict[str, dict], seen: set[str] | None = None) -> dict:
    seen = seen or set()
    if name in seen or name not in db:
        return {}
    seen.add(name)
    entry = db[name]
    merged = {}
    if entry.get("using"):
        merged.update(resolve_entry(entry["using"], db, seen))
    merged.update(entry["data"])
    return merged


def load_spells() -> dict[str, dict]:
    db: dict[str, dict] = {}
    for path in SPELL_FILES:
        db.update(parse_stats(path))
    resolved = {}
    for name in db:
        data = resolve_entry(name, db)
        data["_id"] = name
        resolved[name] = data
    return resolved


def load_loca() -> dict[str, str]:
    text = LOCA.read_text(encoding="utf-8", errors="replace")
    return {m.group(1): re.sub("<[^>]+>", "", m.group(2)) for m in LOCA_RE.finditer(text)}


def display_name(spell_id: str, spell: dict, loca: dict[str, str]) -> str:
    raw = spell.get("DisplayName", "")
    handle = raw.split(";")[0] if raw else ""
    if handle in loca:
        return loca[handle]
    pretty = re.sub(r"^(Target|Shout|Projectile|Zone|Wall|Throw|Teleportation|Rush)_", "", spell_id)
    return pretty.replace("_", " ")


def is_spell(data: dict) -> bool:
    flags = data.get("SpellFlags", "")
    return "IsSpell" in flags.split(";")


def container_id(data: dict) -> str:
    return data.get("SpellContainerID", "") or ""


def is_child_spell(spell_id: str, data: dict) -> bool:
    cid = container_id(data)
    return bool(cid) and cid != spell_id


def load_spell_lists() -> list[tuple[str, list[str]]]:
    collected = {}
    for path in SPELLLIST_FILES:
        text = path.read_text(encoding="utf-8", errors="replace")
        for m in SPELLLIST_RE.finditer(text):
            collected[m.group(3)] = (m.group(1), [s for s in m.group(2).split(";") if s])
    return list(collected.values())


def class_spells(lists: list[tuple[str, list[str]]]) -> dict[str, set[str]]:
    mapping: dict[str, set[str]] = defaultdict(set)
    for name, spells in lists:
        if CLASS_LIST_SKIP.search(name):
            continue
        if not re.search(
            r"cantrip|spell|slevel|domain|oath|circle|expanded|magical secrets|racial|"
            r"tiefling|drow|duergar|gith|half-elf|high elf|forest|deep gnome|"
            r"asmodeus|mephistopheles|zariel|seldarine|cleric|wizard|sorcerer|"
            r"warlock|bard|druid|ranger|paladin|eldritch|scroll list",
            name,
            re.I,
        ):
            continue
        for spell in spells:
            mapping[spell].add(name)
    return mapping


def parse_unlocks_from_stats(paths: list[Path]) -> dict[str, set[str]]:
    grants: dict[str, set[str]] = defaultdict(set)
    for path in paths:
        db = parse_stats(path)
        for name, entry in db.items():
            blob = " ".join(entry["data"].values())
            for m in UNLOCK_RE.finditer(blob):
                spell = m.group(1).split(",")[0].strip()
                grants[spell].add(name)
    return grants


def load_passives_and_statuses():
    passives = {}
    statuses = {}
    for path in PASSIVE_FILES:
        passives.update(parse_stats(path))
    for path in STATUS_FILES:
        statuses.update(parse_stats(path))
    return passives, statuses


def expand_item_grants(item_grants, passives, statuses):
    extra = defaultdict(set)
    passive_unlocks = {}
    for name in passives:
        data = resolve_entry(name, passives)
        blob = " ".join(str(v) for v in data.values())
        found = [m.group(1).split(",")[0].strip() for m in UNLOCK_RE.finditer(blob)]
        if found:
            passive_unlocks[name] = found
    status_unlocks = {}
    for name in statuses:
        data = resolve_entry(name, statuses)
        blob = " ".join(str(v) for v in data.values())
        found = [m.group(1).split(",")[0].strip() for m in UNLOCK_RE.finditer(blob)]
        if found:
            status_unlocks[name] = found

    for path in ITEM_STAT_FILES:
        db = parse_stats(path)
        for item in db:
            data = resolve_entry(item, db)
            blob = " ".join(str(v) for v in data.values())
            for passive, found in passive_unlocks.items():
                if re.search(rf"\b{re.escape(passive)}\b", blob):
                    for spell in found:
                        extra[spell].add(item)
            for status, found in status_unlocks.items():
                if re.search(rf"\b{re.escape(status)}\b", blob):
                    for spell in found:
                        extra[spell].add(item)
    merged = defaultdict(set)
    for src in (item_grants, extra):
        for spell, items in src.items():
            merged[spell].update(items)
    return merged


def parse_object_scrolls() -> dict[str, dict]:
    scrolls = {}
    for path in OBJECT_FILES:
        db = parse_stats(path)
        for name in db:
            if not name.startswith("OBJ_Scroll"):
                continue
            scrolls[name] = resolve_entry(name, db)
    return scrolls


def parse_scroll_skill_ids(paths: list[Path]) -> dict[str, str]:
    mapping = {}
    stats_re = re.compile(r'id="Stats" type="FixedString" value="([^"]+)"')
    name_re = re.compile(r'id="Name" type="LSString" value="([^"]+)"')
    skill_re = re.compile(r'id="SkillID" type="FixedString" value="([^"]+)"')
    for path in paths:
        if not path.exists():
            continue
        current_stats = None
        current_name = None
        with path.open(encoding="utf-8", errors="replace") as fh:
            for line in fh:
                m = stats_re.search(line)
                if m:
                    current_stats = m.group(1)
                m = name_re.search(line)
                if m:
                    current_name = m.group(1)
                m = skill_re.search(line)
                if m and (current_stats or current_name):
                    skill = m.group(1)
                    if current_stats:
                        mapping[current_stats] = skill
                    if current_name:
                        mapping[current_name] = skill
    return mapping


def normalize_spell(spell_id: str, spells: dict[str, dict]) -> str:
    data = spells.get(spell_id, {})
    cid = container_id(data)
    if cid:
        return cid
    return spell_id


def main():
    print("Loading data...")
    spells = load_spells()
    loca = load_loca()
    lists = load_spell_lists()
    class_map = class_spells(lists)
    item_direct = parse_unlocks_from_stats(ITEM_STAT_FILES)
    passives, statuses = load_passives_and_statuses()
    item_map = expand_item_grants(item_direct, passives, statuses)
    vanilla_scrolls = parse_object_scrolls()
    vanilla_skills = parse_scroll_skill_ids(ROOT_TEMPLATE_FILES)

    usable_vanilla = {}
    deleted_vanilla = {}
    for name, data in vanilla_scrolls.items():
        cats = data.get("ObjectCategory", "")
        skill = vanilla_skills.get(name)
        if not skill:
            short = name.replace("OBJ_Scroll_", "")
            skill = vanilla_skills.get(f"LOOT_SCROLL_{short}")
        rec = {"stats": name, "skill": skill, "cats": cats}
        if "ToBeDeleted" in cats:
            deleted_vanilla[name] = rec
        else:
            usable_vanilla[name] = rec

    covered = set()
    for rec in usable_vanilla.values():
        if rec["skill"]:
            sid = rec["skill"]
            covered.add(sid)
            covered.add(normalize_spell(sid, spells))

    secret_skills = set()
    extended_skills = set()
    sec_dir = MOD_ROOT / r"SecretScrolls\PAK\Public\SecretScrolls\RootTemplates"
    ext_dir = MOD_ROOT / r"SecretScrollsExtended\PAK\Public\SecretScrollsExtended\RootTemplates"
    for p in sec_dir.glob("*.lsx"):
        text = p.read_text(encoding="utf-8", errors="replace")
        m = re.search(r'id="SkillID" type="FixedString" value="([^"]+)"', text)
        if m:
            secret_skills.add(m.group(1))
            covered.add(m.group(1))
            covered.add(normalize_spell(m.group(1), spells))
    for p in ext_dir.glob("*.lsx"):
        text = p.read_text(encoding="utf-8", errors="replace")
        m = re.search(r'id="SkillID" type="FixedString" value="([^"]+)"', text)
        if m:
            extended_skills.add(m.group(1))
            covered.add(m.group(1))
            covered.add(normalize_spell(m.group(1), spells))

    def covered_spell(spell_id: str) -> bool:
        if spell_id in covered:
            return True
        norm = normalize_spell(spell_id, spells)
        if norm in covered:
            return True
        data = spells.get(spell_id, {})
        cid = container_id(data)
        return bool(cid) and cid in covered

    missing_class = []
    for spell_id, list_names in sorted(class_map.items()):
        data = spells.get(spell_id)
        if not data:
            missing_class.append((spell_id, "MISSING_STATS", sorted(list_names), "", ""))
            continue
        if is_child_spell(spell_id, data):
            continue
        if covered_spell(spell_id):
            continue
        flags = data.get("SpellFlags", "")
        level = data.get("Level", "0")
        school = data.get("SpellSchool", "")
        name = display_name(spell_id, data, loca)
        kind = (
            "class-feature"
            if (spell_id in CLASS_FEATURE_SPELLS or "IsSpell" not in flags.split(";"))
            else "class-spell"
        )
        missing_class.append((spell_id, kind, sorted(list_names), name, f"L{level} {school}".strip()))

    missing_item = []
    for spell_id, items in sorted(item_map.items()):
        data = spells.get(spell_id)
        if not data:
            missing_item.append((spell_id, "MISSING_STATS", sorted(items), "", ""))
            continue
        if is_child_spell(spell_id, data):
            continue
        if covered_spell(spell_id):
            continue
        name = display_name(spell_id, data, loca)
        level = data.get("Level", "0")
        school = data.get("SpellSchool", "")
        missing_item.append(
            (
                spell_id,
                "item-spell" if is_spell(data) else "item-ability",
                sorted(items)[:8],
                name,
                f"L{level} {school}".strip(),
            )
        )

    print("\n=== COUNTS ===")
    print(f"spells parsed: {len(spells)}")
    print(f"class list spells: {len(class_map)}")
    print(f"item-granted spells: {len(item_map)}")
    print(f"usable vanilla scrolls: {len(usable_vanilla)}")
    print(f"deleted vanilla scrolls: {len(deleted_vanilla)}")
    print(f"secret skills: {len(secret_skills)}")
    print(f"extended skills: {len(extended_skills)}")

    print("\n=== DELETED VANILLA SCROLLS ===")
    for name, rec in sorted(deleted_vanilla.items()):
        print(f"  {name} -> {rec['skill']}")

    print("\n=== MISSING CLASS SPELLS ===")
    for row in missing_class:
        print(" | ".join(str(x) for x in row))

    print("\n=== MISSING ITEM SPELLS ===")
    for row in missing_item:
        print(" | ".join(str(x) for x in row))

    print("\n=== EXAMPLE: Exhort the Risen ===")
    sid = "Target_MAG_Myrkulites_CommandUndead"
    print("in spells", sid in spells)
    print("display", display_name(sid, spells.get(sid, {}), loca))
    print("item grants", sorted(item_map.get(sid, [])))
    print("covered", covered_spell(sid))
    print("is spell", is_spell(spells.get(sid, {})))

    out = Path(r"c:\Users\darkcharl\src\Scrolls\SecretScrolls\prep\tmp\missing_report.txt")
    with out.open("w", encoding="utf-8") as fh:
        fh.write("MISSING CLASS\n")
        for row in missing_class:
            fh.write(" | ".join(str(x) for x in row) + "\n")
        fh.write("\nMISSING ITEM\n")
        for row in missing_item:
            fh.write(" | ".join(str(x) for x in row) + "\n")
    print(f"\nWrote {out}")


if __name__ == "__main__":
    main()
