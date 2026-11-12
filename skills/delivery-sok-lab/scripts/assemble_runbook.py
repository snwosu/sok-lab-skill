#!/usr/bin/env python3
"""Assemble a SOK lab runbook from the skill's modules for a set of intake answers.

Usage:
    python assemble_runbook.py --answers answers.json [--out runbook.md]

Standard library only. The answers file holds:
    environment   non-production | production
    customer      null, or an alias such as CUST-A
    platform      k3s | aks | eks | gke | openshift | other
    smartstore    minio | aws | gcs | other
    architecture  s1 | c3 | m4
    credentials   static | identity   (ignored for minio, which always uses static keys)
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODULES = ROOT / "assets" / "modules"
BACKENDS = ROOT / "assets" / "backends"
PLATFORMS = ROOT / "assets" / "platforms"

ALLOWED = {
    "environment": {"non-production", "production"},
    "platform": {"k3s", "aks", "eks", "gke", "openshift", "other"},
    "smartstore": {"minio", "aws", "gcs", "other"},
    "architecture": {"s1", "c3", "m4"},
    "credentials": {"static", "identity"},
}
DEFAULTS = {"environment": "non-production", "customer": None, "platform": "k3s",
            "smartstore": "minio", "architecture": "s1", "credentials": "static"}

SECTION_NAMES = {
    "02_layout": "0. Lab layout and sizing",
    "03_host_k3s": "1. Prepare the host and install K3s",
    "04_minio": "2. Deploy MinIO",
    "05_operator": "3. CRDs and the Splunk Operator",
    "06_secrets": "4. Secrets and shared values",
    "07_s1": "5. S1",
    "08_c3": "6. C3",
    "09_m4": "7. M4",
    "10_app_framework": "8. App Framework test",
    "11_tests": "9. Ingestion and search tests",
    "12_checklist": "10. Acceptance checklist",
    "13_troubleshooting": "11. Troubleshooting",
    "14_teardown": "12. Teardown",
    "15_verify": "Items to verify on first run",
}


def read(path):
    return Path(path).read_text(encoding="utf-8").rstrip() + "\n"


def validate(answers):
    merged = dict(DEFAULTS)
    merged.update({k: v for k, v in answers.items() if v is not None or k == "customer"})
    for key, allowed in ALLOWED.items():
        if merged[key] not in allowed:
            raise ValueError(f"{key} must be one of {sorted(allowed)}, got {merged[key]!r}")
    customer = merged["customer"]
    if customer is not None and not re.fullmatch(r"CUST-[A-Za-z0-9]+", str(customer)):
        raise ValueError("customer must be null or an alias like CUST-A, never a real name")
    unknown = set(answers) - set(DEFAULTS)
    if unknown:
        raise ValueError(f"unknown answer keys: {sorted(unknown)}")
    return merged


def drop_subsections(text, prefixes):
    """Remove '### ' subsections whose heading starts with one of the prefixes."""
    out, skipping = [], False
    for line in text.splitlines():
        if line.startswith("### "):
            skipping = any(line[4:].startswith(p) for p in prefixes)
        elif line.startswith("## "):
            skipping = False
        if not skipping:
            out.append(line)
    return "\n".join(out).rstrip() + "\n"


def generalize_store(text, credentials):
    """Replace MinIO-specific values with placeholders for a real object store."""
    text = text.replace("endpoint: http://minio.minio.svc.cluster.local:9000", "endpoint: <ENDPOINT>")
    text = text.replace("provider: minio", "provider: <PROVIDER>")
    text = text.replace("storageType: s3", "storageType: <STORAGE_TYPE>")
    text = text.replace("path: smartstore/", "path: <BUCKET>/smartstore/")
    text = text.replace("path: apps/", "path: <BUCKET>/apps/")
    if credentials == "identity":
        text = re.sub(r"(?m)^(\s*)secretRef: s3-secret\s*$",
                      r"\1# secretRef omitted for identity-based access [UNVERIFIED: check the SOK docs]", text)
    text = text.replace('"$MINIO_USER"', '"$S3_ACCESS_KEY"').replace('"$MINIO_PASS"', '"$S3_SECRET_KEY"')
    text = text.replace("the MinIO bucket", "the object-store bucket")
    text = text.replace("and the MinIO pod is `1/1 Running` (section 2)", "and the object store is reachable (section 2)")
    text = text.replace("kubectl delete namespace minio splunk-operator", "kubectl delete namespace splunk-operator")
    return text


def drop_k3s_teardown(text):
    lines = text.splitlines()
    out = []
    for i, line in enumerate(lines):
        if "k3s-uninstall" in line:
            if out and out[-1].startswith("# Or remove K3s"):
                out.pop()
            continue
        out.append(line)
    return "\n".join(out).rstrip() + "\n"


def banners(a):
    lines = []
    if a["environment"] == "production":
        lines.append("> **DRAFT, production variant, not validated.** This runbook was built and run as a throwaway lab. "
                     "It is not production guidance; see the production readiness list below. A Splunk Operator "
                     "subject-matter expert must review it before use.")
    if a["customer"]:
        lines.append(f"> **Prepared for {a['customer']}.** Replace every `<PLACEHOLDER>` and resolve every `[UNVERIFIED]` "
                     "line before use. Keep this file in the customer's folder and SharePoint; do not commit it, and never put "
                     "real customer names, hosts, IPs, account ids, bucket names or credentials in committed files.")
    return lines


def build(answers):
    a = validate(answers)
    arch, platform, store = a["architecture"], a["platform"], a["smartstore"]

    header = read(MODULES / "00_header.md").splitlines()
    names = {"s1": "S1", "c3": "C3", "m4": "M4"}
    where = "K3s" if platform == "k3s" else platform.upper() if platform != "other" else "Kubernetes"
    backend = {"minio": "MinIO", "aws": "Amazon S3", "gcs": "GCS", "other": "S3-compatible store"}[store]
    kind = "Lab Runbook" if a["environment"] == "non-production" else "Deployment Runbook (draft)"
    title = f"# SOK {kind}: {where} + {backend} + Splunk Operator ({names[arch]} via Helm)"
    intro = "\n".join(header[1:]).strip()
    if platform != "k3s":
        intro = intro.replace(
            "Platform: **Linux only** (physical host, cloud VM or any Linux VM). Commands assume Ubuntu 22.04/24.04.",
            f"Platform: a Kubernetes cluster ({platform}). Commands assume a Linux or macOS shell with `kubectl` and `helm`.")

    seq = ["02_layout"]
    seq.append("03_host_k3s" if platform == "k3s" else f"platform:{platform}")
    seq.append("04_minio" if store == "minio" else f"backend:{store}")
    seq += ["05_operator", "06_secrets"]
    seq.append({"s1": "07_s1", "c3": "08_c3", "m4": "09_m4"}[arch])
    if arch in ("c3", "m4"):
        seq.append("10_app_framework")
    seq += ["11_tests", "12_checklist", "13_troubleshooting", "14_teardown", "15_verify"]

    omitted = [label for name, label in SECTION_NAMES.items()
               if name not in seq and name not in ("03_host_k3s", "04_minio")]
    if platform != "k3s":
        omitted.append("1. K3s install (replaced by the platform section)")
    if store != "minio":
        omitted.append("2. MinIO deployment (replaced by the backend section)")

    config = ["## Selected configuration", "",
              "| Choice | Value |", "|---|---|",
              f"| Environment | {a['environment']} |",
              f"| Customer | {a['customer'] or 'internal only'} |",
              f"| Kubernetes platform | {platform} |",
              f"| SmartStore backend | {store} |",
              f"| Architecture | {arch.upper()} |"]
    if store != "minio":
        config.append(f"| Object-store credentials | {a['credentials']} |")

    head = [title] + banners(a) + ["\n".join(config)]
    if omitted:
        head.append("Sections left out for this configuration (numbers elsewhere are kept from the baseline so "
                    "cross-references still hold): " + "; ".join(omitted) + ".")
    head.append(intro)
    if a["environment"] == "production":
        head.append(read(MODULES / "production_draft.md").strip())

    sections = []
    for item in seq:
        if item.startswith("platform:"):
            text = read(PLATFORMS / f"{item.split(':', 1)[1]}.md")
        elif item.startswith("backend:"):
            text = read(BACKENDS / f"{item.split(':', 1)[1]}.md")
        else:
            text = read(MODULES / f"{item}.md")
            if item == "02_layout" and platform != "k3s":
                text = text.replace('Linux host "sok-lab" (Ubuntu, x86_64 or arm64)', f"Kubernetes cluster ({platform})")
                text = text.replace("K3s (single node, local-path StorageClass)",
                                    "cluster nodes and the storage class from section 1")
            if item == "06_secrets" and arch != "s1":
                text = text.replace("# default is S1; for C3 or M4 set NS=splunk-c3 or NS=splunk-m4 instead",
                                    "# namespace for this architecture")
                text = text.replace("splunk-s1", f"splunk-{arch}")
            if item in ("08_c3", "09_m4"):
                text = "\n".join(l for l in text.splitlines() if "S1-only lab" not in l) + "\n"
            if item == "11_tests":
                drop = []
                if arch != "s1":
                    drop += ["S1 quick test data", "S1 resilience test", "Why S1 has no high availability"]
                if arch != "c3":
                    drop.append("C3 ingestion and search test")
                if drop:
                    text = drop_subsections(text, drop)
            if item == "12_checklist" and arch != "c3":
                text = drop_subsections(text, ["How to check each C3 item"])
            if item == "14_teardown" and platform != "k3s":
                text = drop_k3s_teardown(text)
            if store != "minio":
                text = generalize_store(text, a["credentials"])
                if item == "10_app_framework":
                    text = text.replace(
                        "## 8. App Framework test (C3 and M4)",
                        "## 8. App Framework test (C3 and M4)\n\n> With a real object store, upload the test app to "
                        "`<BUCKET>/apps/base/` using your provider's CLI. The MinIO `port-forward`, `curl` upload and "
                        "listing commands below do not apply; keep the app build steps.", 1)
        sections.append(text.strip())

    text = "\n\n".join(head) + "\n\n---\n\n" + "\n\n---\n\n".join(sections) + "\n"
    return text, omitted


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--answers", required=True, help="JSON file with the intake answers")
    ap.add_argument("--out", help="output Markdown file (default: stdout)")
    args = ap.parse_args(argv)
    answers = json.loads(Path(args.answers).read_text(encoding="utf-8"))
    try:
        text, omitted = build(answers)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        print(f"wrote {out}", file=sys.stderr)
    else:
        sys.stdout.write(text)
    print("omitted sections: " + ("; ".join(omitted) or "none"), file=sys.stderr)
    left = len(re.findall(r"(?i)minio", text))
    placeholders = sorted(set(re.findall(r"<(?:ENDPOINT|PROVIDER|STORAGE_TYPE|BUCKET)>", text)))
    unverified = text.count("[UNVERIFIED")
    print(f"minio mentions left: {left}; placeholders: {', '.join(placeholders) or 'none'}; "
          f"[UNVERIFIED] markers: {unverified}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
