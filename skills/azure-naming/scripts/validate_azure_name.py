#!/usr/bin/env python3
"""Clean-room deterministic validator for 7-element CAF Azure names.

Pure Python standard library (zero external dependencies).
Validates:
  - resource: <org>-<type>-<descriptor>-<subDescriptor>-<env>-<region>-<nn>
  - subscription: forbids "platform" and "shared" tokens
  - mg: validates management group names and homelab-standalone isolation
"""

from __future__ import annotations

import argparse
import re
import sys

CAF_RESOURCE_RULES: dict[str, tuple[int, bool]] = {
    "rg": (90, True),
    "vnet": (64, True),
    "snet": (80, True),
    "nsg": (80, True),
    "kv": (24, True),
    "st": (24, False),
    "cr": (50, False),
    "log": (63, True),
    "id": (128, True),
    "app": (60, True),
    "aks": (63, True),
    "vm": (64, True),
    "pip": (80, True),
    "func": (60, True),
    "sql": (63, True),
    "dnspr": (80, True),
    "rsv": (50, True),
    "pep": (80, True),
}

VALID_ENVS = frozenset({"prod", "stg", "dev", "qa", "sbx", "mgmt", "test"})
VALID_REGIONS = frozenset({
    "eus", "eus2", "wus", "wus2", "wus3", "cus", "ncus", "scus",
    "weu", "neu", "uks", "ukw", "can", "cae", "global",
})
FORBIDDEN_SUB_TOKENS = frozenset({"platform", "shared"})
HOMELAB_MG = "homelab-standalone"

TOKEN_RE = re.compile(r"^[a-z0-9]+$")
NN_RE = re.compile(r"^[0-9]{2}$")
COMPACT_SUFFIX_RE = re.compile(
    rf"(?:{'|'.join(sorted(VALID_ENVS, key=len, reverse=True))})"
    rf"(?:{'|'.join(sorted(VALID_REGIONS, key=len, reverse=True))})"
    r"[0-9]{2}$"
)
MIN_LEN_RULES: dict[str, int] = {"kv": 3, "st": 3}
MG_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,88}[a-z0-9])?$")


def validate_resource_name(name: str, resource_type: str | None = None) -> list[str]:
    """Validate a 7-element hyphenated Azure resource name or compact st/cr name."""
    errors: list[str] = []
    if not name:
        return ["name must be non-empty"]
    if name != name.lower():
        errors.append("name must be lowercase")

    if resource_type in CAF_RESOURCE_RULES:
        max_len, allow_hyphens = CAF_RESOURCE_RULES[resource_type]
        min_len = MIN_LEN_RULES.get(resource_type, 1)
        if len(name) < min_len:
            errors.append(f"length {len(name)} is below min {min_len} for type '{resource_type}'")
        if len(name) > max_len:
            errors.append(f"length {len(name)} exceeds max {max_len} for type '{resource_type}'")
        if not allow_hyphens:
            if "-" in name or not TOKEN_RE.fullmatch(name):
                errors.append(f"type '{resource_type}' must be lowercase alphanumeric with no hyphens")
            if not COMPACT_SUFFIX_RE.search(name):
                errors.append(
                    f"compact '{resource_type}' name must end with <env><region><nn> "
                    "(recognized env, short region code, and 2-digit instance)"
                )
            return errors

    parts = name.split("-")
    if len(parts) != 7:
        errors.append(
            f"expected 7 hyphen-separated elements "
            f"<org>-<type>-<descriptor>-<subDescriptor>-<env>-<region>-<nn>, got {len(parts)}"
        )
        return errors

    org, rtype, desc, sub_desc, env, region, nn = parts

    if not (2 <= len(org) <= 8) or not TOKEN_RE.fullmatch(org):
        errors.append(f"org '{org}' must be 2-8 lowercase alphanumeric characters")
    if rtype not in CAF_RESOURCE_RULES:
        errors.append(f"type '{rtype}' is not a recognized CAF abbreviation")
    else:
        max_len, allow_hyphens = CAF_RESOURCE_RULES[rtype]
        if not allow_hyphens:
            errors.append(f"type '{rtype}' forbids hyphens; use compact lowercase alphanumeric form")
        min_len = MIN_LEN_RULES.get(rtype, 1)
        if len(name) < min_len:
            errors.append(f"length {len(name)} is below min {min_len} for type '{rtype}'")
        if len(name) > max_len:
            errors.append(f"length {len(name)} exceeds max {max_len} for type '{rtype}'")
    if resource_type is not None and rtype != resource_type:
        errors.append(f"name type '{rtype}' does not match expected type '{resource_type}'")
    if not TOKEN_RE.fullmatch(desc):
        errors.append(f"descriptor '{desc}' must be lowercase alphanumeric")
    if not TOKEN_RE.fullmatch(sub_desc):
        errors.append(f"subDescriptor '{sub_desc}' must be lowercase alphanumeric")
    if env not in VALID_ENVS:
        errors.append(f"env '{env}' must be one of: {', '.join(sorted(VALID_ENVS))}")
    if region not in VALID_REGIONS:
        errors.append(f"region '{region}' must be a recognized short Azure region code")
    if not NN_RE.fullmatch(nn):
        errors.append(f"instance '{nn}' must be a 2-digit zero-padded number (e.g. 01)")

    return errors


def validate_subscription_name(name: str) -> list[str]:
    """Validate an Azure subscription name, forbidding 'platform' and 'shared'."""
    errors: list[str] = []
    if not name or not name.strip():
        return ["subscription name must be non-empty"]
    if name != name.lower():
        errors.append("subscription name must be lowercase")
    if not MG_RE.fullmatch(name):
        errors.append("subscription name must use lowercase alphanumeric characters and single hyphens")

    tokens = set(re.split(r"[^a-z0-9]+", name.lower()))
    forbidden_hits = sorted(tokens & FORBIDDEN_SUB_TOKENS)
    if forbidden_hits:
        errors.append(
            f"subscription name forbids generic token(s): {', '.join(forbidden_hits)} "
            "(name by explicit capability or workload instead)"
        )
    return errors


def validate_management_group(name: str, homelab: bool = False) -> list[str]:
    """Validate a management group name and enforce homelab-standalone isolation."""
    errors: list[str] = []
    if not name:
        return ["management group name must be non-empty"]
    if not MG_RE.fullmatch(name):
        errors.append("management group name must be lowercase alphanumeric/hyphen (max 90 chars)")
    if homelab and name != HOMELAB_MG:
        errors.append(
            f"homelab workloads must use isolated management group '{HOMELAB_MG}', got '{name}'"
        )
    if not homelab and name == HOMELAB_MG:
        errors.append(
            f"'{HOMELAB_MG}' is reserved for isolated homelab subscriptions only"
        )
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="kind", required=True)

    p_res = sub.add_parser("resource", help="Validate an Azure resource name")
    p_res.add_argument("name", help="Candidate resource name")
    p_res.add_argument("--type", dest="resource_type", help="Expected CAF resource abbreviation")

    p_sub = sub.add_parser("subscription", help="Validate an Azure subscription name")
    p_sub.add_argument("name", help="Candidate subscription name")

    p_mg = sub.add_parser("mg", help="Validate a management group name")
    p_mg.add_argument("name", help="Candidate management group name")
    p_mg.add_argument("--homelab", action="store_true", help="Enforce homelab-standalone isolation")

    args = parser.parse_args(argv)

    if args.kind == "resource":
        errors = validate_resource_name(args.name, args.resource_type)
    elif args.kind == "subscription":
        errors = validate_subscription_name(args.name)
    elif args.kind == "mg":
        errors = validate_management_group(args.name, args.homelab)
    else:
        return 2

    if errors:
        for err in errors:
            print(f"FAIL: {err}")
        return 1
    print(f"PASS: {args.kind} '{args.name}'")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
