---
name: azure-naming
description: Validate and generate Azure resource, subscription, and management group names using a clean-room 7-element CAF convention and deterministic stdlib checker. Use when naming Azure resources, authoring Terraform/Bicep/ARM templates, reviewing Azure PRs, or isolating homelab standalone management groups.
license: Apache-2.0
---

# Azure Naming Validator

Enforce deterministic, Cloud Adoption Framework (CAF) aligned Azure names using the 7-element format and bundled stdlib validator.

## 1. Seven-Element Format

Standard Azure resource name pattern:

```text
<org>-<type>-<descriptor>-<subDescriptor>-<env>-<region>-<nn>
```

| Element | Rule | Example |
|---|---|---|
| `org` | Lowercase alphanumeric organization code (2 to 8 chars) | `acme`, `lab` |
| `type` | CAF resource type abbreviation | `rg`, `vnet`, `kv`, `st`, `app`, `aks`, `log` |
| `descriptor` | Primary capability or workload (lowercase alphanumeric) | `core`, `hub`, `orders` |
| `subDescriptor` | Sub-component or role (lowercase alphanumeric; omit only with hyphen-free compact types) | `api`, `data`, `gw` |
| `env` | Role environment code | `prod`, `stg`, `dev`, `qa`, `sbx`, `mgmt` |
| `region` | Short Azure region code | `eus`, `eus2`, `wus2`, `cus`, `ncus`, `weu`, `global` |
| `nn` | Two-digit zero-padded instance number | `01`, `02`, `10` |

Lowercase letters and digits only inside elements; hyphens separate elements (for storage accounts and container registries that forbid hyphens, concatenate without separators and stay within length limits).

## 2. Subscription and Management Group Guardrails

- **Forbid `platform` and `shared` in subscription names.** Name subscriptions by explicit capability, workload, or landing-zone purpose (for example `sub-identity-prod`, `sub-connectivity-prod`, `sub-orders-dev`).
- **Isolate standalone homelab management groups.** Keep non-production homelab subscriptions in a dedicated `homelab-standalone` management group outside corporate landing-zone hierarchy, inheriting zero corporate policies.

## 3. CAF Type Abbreviations (Common Subset)

| Resource | Abbrev | Max Len | Hyphens |
|---|---|---:|---|
| Resource group | `rg` | 90 | allowed |
| Virtual network | `vnet` | 64 | allowed |
| Subnet | `snet` | 80 | allowed |
| Network security group | `nsg` | 80 | allowed |
| Key Vault | `kv` | 3–24 | allowed |
| Storage account | `st` | 3–24 | forbidden |
| Container registry | `cr` | 50 | forbidden |
| DNS Private Resolver | `dnspr` | 80 | allowed |
| Private endpoint | `pep` | 80 | allowed |
| Recovery Services Vault | `rsv` | 50 | allowed |
| Log Analytics workspace | `log` | 63 | allowed |
| Managed identity | `id` | 128 | allowed |
| App Service | `app` | 60 | allowed |
| AKS cluster | `aks` | 63 | allowed |
| Virtual machine | `vm` | 64 | allowed |

## 4. Run the Deterministic Validator

Run `scripts/validate_azure_name.py` (pure Python stdlib) before committing IaC or PR changes:

```text
python3 -I skills/azure-naming/scripts/validate_azure_name.py resource <name>
python3 -I skills/azure-naming/scripts/validate_azure_name.py subscription <name>
python3 -I skills/azure-naming/scripts/validate_azure_name.py mg <name> --homelab
```

Exit codes: `0` valid, `1` naming violation with reason, `2` usage error.

## 5. Review Checklist

- Verify `type` matches the actual Azure resource type being deployed.
- Verify no hyphens appear in `st` or `cr` names and length stays within Azure limits.
- Verify subscription names contain neither `platform` nor `shared`.
- Verify homelab subscriptions target `homelab-standalone` management group only.
- Never commit real tenant IDs, subscription UUIDs, or private organization names into public templates; use placeholder values.
