"""Unit tests for skills/azure-naming/scripts/validate_azure_name.py."""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "azure-naming" / "scripts" / "validate_azure_name.py"
SPEC = importlib.util.spec_from_file_location("validate_azure_name", SCRIPT)
assert SPEC and SPEC.loader
MOD = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MOD
SPEC.loader.exec_module(MOD)


class ResourceNameTests(unittest.TestCase):
    def test_valid_seven_element_names(self) -> None:
        self.assertEqual(MOD.validate_resource_name("acme-rg-orders-api-prod-eus2-01"), [])
        self.assertEqual(MOD.validate_resource_name("lab-vnet-core-hub-dev-eus-01", "vnet"), [])
        self.assertEqual(MOD.validate_resource_name("ac-kv-a-c-stg-wus2-02", "kv"), [])
        self.assertEqual(MOD.validate_resource_name("acme-dnspr-core-hub-prod-eus2-01", "dnspr"), [])
        self.assertEqual(MOD.validate_resource_name("acme-rsv-bkp-core-prod-eus2-01", "rsv"), [])
        self.assertEqual(MOD.validate_resource_name("acme-pep-sql-api-prod-eus2-01", "pep"), [])

    def test_rejects_noncanonical_pe_and_short_kv_st(self) -> None:
        pe_err = MOD.validate_resource_name("acme-pe-sql-api-prod-eus2-01")
        self.assertTrue(any("CAF abbreviation" in e for e in pe_err))
        kv_short = MOD.validate_resource_name("ab", "kv")
        self.assertTrue(any("below min 3" in e for e in kv_short))
        st_short = MOD.validate_resource_name("ab", "st")
        self.assertTrue(any("below min 3" in e for e in st_short))

    def test_rejects_kv_over_24_chars(self) -> None:
        errors = MOD.validate_resource_name("acme-kv-app-cfg-stg-wus2-02", "kv")
        self.assertTrue(any("exceeds max 24 for type 'kv'" in e for e in errors))

    def test_rejects_wrong_element_count(self) -> None:
        errors = MOD.validate_resource_name("acme-rg-orders-prod-eus2-01")
        self.assertTrue(any("expected 7" in e for e in errors))

    def test_rejects_uppercase(self) -> None:
        errors = MOD.validate_resource_name("Acme-rg-orders-api-prod-eus2-01")
        self.assertTrue(any("lowercase" in e for e in errors))

    def test_rejects_unknown_env_and_region_and_instance(self) -> None:
        errors = MOD.validate_resource_name("acme-rg-orders-api-live-mars-1")
        self.assertTrue(any("env" in e for e in errors))
        self.assertTrue(any("region" in e for e in errors))
        self.assertTrue(any("2-digit" in e for e in errors))

    def test_rejects_unknown_type_and_type_mismatch(self) -> None:
        errors = MOD.validate_resource_name("acme-xyz-orders-api-prod-eus2-01")
        self.assertTrue(any("CAF abbreviation" in e for e in errors))
        errors = MOD.validate_resource_name("acme-rg-orders-api-prod-eus2-01", "vnet")
        self.assertTrue(any("does not match" in e for e in errors))

    def test_compact_storage_account(self) -> None:
        self.assertEqual(MOD.validate_resource_name("acmestordersdeveus01", "st"), [])
        self.assertEqual(MOD.validate_resource_name("acmestordersprodeus201", "st"), [])
        bad_hyphen = MOD.validate_resource_name("acme-st-orders-api-prod-eus2-01", "st")
        self.assertTrue(any("no hyphens" in e for e in bad_hyphen))
        too_long = MOD.validate_resource_name("acmestordersveryverylongprodeus201", "st")
        self.assertTrue(any("exceeds max 24" in e for e in too_long))
        no_suffix = MOD.validate_resource_name("acmestzzzdeveus", "st")
        self.assertTrue(any("<env><region><nn>" in e for e in no_suffix))


class SubscriptionNameTests(unittest.TestCase):
    def test_valid_capability_names(self) -> None:
        self.assertEqual(MOD.validate_subscription_name("sub-connectivity-prod"), [])
        self.assertEqual(MOD.validate_subscription_name("sub-orders-dev"), [])

    def test_forbids_platform_and_shared(self) -> None:
        e1 = MOD.validate_subscription_name("sub-platform-prod")
        self.assertTrue(any("platform" in e for e in e1))
        e2 = MOD.validate_subscription_name("sub-shared-services-dev")
        self.assertTrue(any("shared" in e for e in e2))


class ManagementGroupTests(unittest.TestCase):
    def test_homelab_isolation(self) -> None:
        self.assertEqual(MOD.validate_management_group("homelab-standalone", homelab=True), [])
        bad_hl = MOD.validate_management_group("corp-landing-zones", homelab=True)
        self.assertTrue(any("homelab-standalone" in e for e in bad_hl))
        bad_corp = MOD.validate_management_group("homelab-standalone", homelab=False)
        self.assertTrue(any("reserved" in e for e in bad_corp))
        self.assertEqual(MOD.validate_management_group("corp-landing-zones", homelab=False), [])


class CliExitCodeTests(unittest.TestCase):
    def test_cli_pass_and_fail(self) -> None:
        self.assertEqual(MOD.main(["resource", "acme-rg-core-net-prod-eus2-01"]), 0)
        self.assertEqual(MOD.main(["subscription", "sub-platform-prod"]), 1)
        self.assertEqual(MOD.main(["mg", "homelab-standalone", "--homelab"]), 0)
        self.assertEqual(MOD.main(["mg", "corp-prod", "--homelab"]), 1)


if __name__ == "__main__":
    unittest.main()
