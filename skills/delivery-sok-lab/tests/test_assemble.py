import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import assemble_runbook as ar  # noqa: E402


def build(**answers):
    text, omitted = ar.build(answers)
    return text, omitted


class BaselineTest(unittest.TestCase):
    def test_baseline_is_lab_k3s_minio_s1(self):
        text, omitted = build()
        self.assertIn("## 1. Prepare the Linux host and install K3s", text)
        self.assertIn("## 2. Deploy MinIO", text)
        self.assertIn("## 5. S1: single server", text)
        self.assertNotIn("## 6. C3", text)
        self.assertNotIn("DRAFT, production variant", text)
        self.assertNotIn("<ENDPOINT>", text)
        self.assertIn("provider: minio", text)
        self.assertIn("S1 resilience test", text)
        self.assertIn("6. C3", "; ".join(omitted))


class BranchTest(unittest.TestCase):
    def test_aws_replaces_minio_section_and_values(self):
        text, _ = build(smartstore="aws", platform="eks")
        self.assertNotIn("## 2. Deploy MinIO", text)
        self.assertIn("## 2. Object store: Amazon S3", text)
        self.assertIn("endpoint: <ENDPOINT>", text)
        self.assertIn("provider: <PROVIDER>", text)
        self.assertIn("path: <BUCKET>/smartstore/s1/", text)
        self.assertNotIn("provider: minio", text)
        self.assertNotIn("kubectl delete namespace minio", text)

    def test_identity_drops_secretref_lines(self):
        text, _ = build(smartstore="gcs", platform="gke", credentials="identity")
        self.assertIn("secretRef omitted for identity-based access", text)
        self.assertNotIn("secretRef: s3-secret", text)

    def test_static_keeps_secretref(self):
        text, _ = build(smartstore="aws", credentials="static")
        self.assertIn("secretRef: s3-secret", text)

    def test_non_k3s_drops_host_install_and_k3s_teardown(self):
        text, _ = build(platform="aks")
        self.assertNotIn("## 1. Prepare the Linux host and install K3s", text)
        self.assertIn("## 1. Prepare the Kubernetes cluster (AKS)", text)
        self.assertNotIn("k3s-uninstall", text)

    def test_c3_adds_app_framework_and_namespace(self):
        text, _ = build(architecture="c3")
        self.assertIn("## 6. C3", text)
        self.assertIn("## 8. App Framework test", text)
        self.assertNotIn("## 5. S1", text)
        self.assertIn("NS=splunk-c3", text)
        self.assertNotIn("S1-only lab", text)
        self.assertNotIn("### S1 resilience test", text)
        self.assertNotIn("### Why S1 has no high availability", text)

    def test_c3_carries_lab_fixes(self):
        text, _ = build(architecture="c3")
        self.assertIn("### C3 ingestion and search test", text)
        self.assertIn("### How to check each C3 item", text)
        self.assertIn("/opt/splunk/bin/splunk show shcluster-status", text)
        self.assertIn("splunk-shc1-search-head-0 -- /opt/splunk/bin/splunk show shcluster-status", text)
        self.assertIn('limits:   { cpu: "4",    memory: "6Gi" }', text)
        self.assertIn("cat > c3-values.yaml <<'EOF'", text)
        self.assertNotIn("mc alias set", text)
        self.assertNotIn("dl.min.io", text)

    def test_c3_only_subsections_dropped_elsewhere(self):
        for arch in ("s1", "m4"):
            text, _ = build(architecture=arch)
            self.assertNotIn("### C3 ingestion and search test", text)
            self.assertNotIn("### How to check each C3 item", text)

    def test_m4_selected(self):
        text, _ = build(architecture="m4")
        self.assertIn("## 7. M4", text)
        self.assertNotIn("## 6. C3", text)


class VariantTextTest(unittest.TestCase):
    def test_title_follows_the_choices(self):
        base, _ = build()
        self.assertTrue(base.startswith("# SOK Lab Runbook: K3s + MinIO"))
        aws, _ = build(platform="eks", smartstore="aws", architecture="c3")
        self.assertTrue(aws.startswith("# SOK Lab Runbook: EKS + Amazon S3"))
        self.assertIn("(C3 via Helm)", aws.splitlines()[0])
        prod, _ = build(environment="production")
        self.assertIn("Deployment Runbook (draft)", prod.splitlines()[0])

    def test_cloud_backend_uses_neutral_credential_variables(self):
        text, _ = build(smartstore="aws", platform="eks")
        self.assertIn('"$S3_ACCESS_KEY"', text)
        self.assertNotIn('"$MINIO_USER"', text)

    def test_cloud_backend_app_framework_note(self):
        text, _ = build(smartstore="gcs", platform="gke", architecture="c3")
        self.assertIn("upload the test app to `<BUCKET>/apps/base/`", text)

    def test_platform_line_not_linux_only_off_k3s(self):
        text, _ = build(platform="aks")
        self.assertNotIn("**Linux only**", text)

    def test_no_customer_name_in_modules(self):
        for path in list(ar.MODULES.glob("*.md")) + list(ar.BACKENDS.glob("*.md")) + list(ar.PLATFORMS.glob("*.md")):
            self.assertNotIn("orange", path.read_text(encoding="utf-8").lower(), path.name)


class BannerTest(unittest.TestCase):
    def test_production_adds_draft_banner_and_readiness_list(self):
        text, _ = build(environment="production")
        self.assertIn("DRAFT, production variant, not validated", text)
        self.assertIn("## Production readiness (DRAFT, not validated)", text)

    def test_customer_alias_in_banner(self):
        text, _ = build(customer="CUST-A")
        self.assertIn("Prepared for CUST-A", text)

    def test_internal_has_no_customer_banner(self):
        text, _ = build()
        self.assertNotIn("Prepared for", text)


class ValidationTest(unittest.TestCase):
    def test_bad_value_rejected(self):
        with self.assertRaises(ValueError):
            ar.validate({"platform": "docker-desktop"})

    def test_real_customer_name_rejected(self):
        with self.assertRaises(ValueError):
            ar.validate({"customer": "Acme Corp"})

    def test_unknown_key_rejected(self):
        with self.assertRaises(ValueError):
            ar.validate({"colour": "teal"})


class ModuleFilesTest(unittest.TestCase):
    def test_every_branch_file_exists(self):
        for name in ("aws", "gcs", "other"):
            self.assertTrue((ar.BACKENDS / f"{name}.md").is_file(), name)
        for name in ("aks", "eks", "gke", "openshift", "other"):
            self.assertTrue((ar.PLATFORMS / f"{name}.md").is_file(), name)

    def test_every_combination_builds(self):
        for env in ar.ALLOWED["environment"]:
            for platform in ar.ALLOWED["platform"]:
                for store in ar.ALLOWED["smartstore"]:
                    for arch in ar.ALLOWED["architecture"]:
                        text, _ = build(environment=env, platform=platform,
                                        smartstore=store, architecture=arch)
                        self.assertTrue(text.startswith("# SOK "))


if __name__ == "__main__":
    unittest.main()
