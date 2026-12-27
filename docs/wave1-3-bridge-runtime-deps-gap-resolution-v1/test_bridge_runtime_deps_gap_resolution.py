import json
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
MANIFEST_PATH = os.path.join(HERE, "bridge-runtime-dependencies-manifest.json")
AUDIT_PATH = os.path.join(HERE, "bridge-runtime-deps-gap-audit.json")


class TestBridgeRuntimeDepsGapResolution(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
            cls.manifest = json.load(f)
        with open(AUDIT_PATH, "r", encoding="utf-8") as f:
            cls.audit = json.load(f)

    def test_counts_12_slots_and_20_provider_edges(self):
        self.assertEqual(self.manifest["consumerExtensionCount"], 3)
        self.assertEqual(self.manifest["consumerSlotCount"], 12)
        self.assertEqual(self.manifest["providerEdgeCount"], 20)
        self.assertEqual(len(self.manifest["edges"]), 20)
        slots = {e["consumerSlot"] for e in self.manifest["edges"]}
        self.assertEqual(len(slots), 12)

    def test_manifest_matches_actual_repo_extension_configs_and_smoke_tests(self):
        for c in self.manifest["consumers"]:
            ext = c["extension"]
            cfg_path = os.path.join(REPO_ROOT, "extensions", ext, "extension.json")
            smoke_path = os.path.join(REPO_ROOT, "extensions", ext, "tests", "smoke-test.ps1")
            contract_path = os.path.join(REPO_ROOT, "extensions", ext, "tests", "test-contract.json")
            with open(cfg_path, "r", encoding="utf-8") as f:
                cfg = json.load(f)
            with open(smoke_path, "r", encoding="utf-8") as f:
                smoke = f.read()
            with open(contract_path, "r", encoding="utf-8") as f:
                contract = json.load(f)

            self.assertEqual(cfg["upstream"]["version"], c["version"])
            self.assertEqual(cfg["postgresql"]["majors"], c["pgMajors"])
            for dep in c["runtimeDependencies"]:
                prov = dep["provider"]
                prov_cfg_path = os.path.join(REPO_ROOT, "extensions", prov, "extension.json")
                with open(prov_cfg_path, "r", encoding="utf-8") as f:
                    prov_cfg = json.load(f)
                self.assertEqual(prov_cfg["upstream"]["version"], dep["version"])
                self.assertIn(prov, smoke)
            settings = {s["name"]: s["value"] for s in contract["testSetup"]["settings"]}
            self.assertIn("shared_preload_libraries", settings)
            for lib in c["sharedPreloadLibrariesRequired"]:
                self.assertIn(lib, settings["shared_preload_libraries"])

    def test_create_extension_order_places_providers_before_consumer(self):
        for c in self.manifest["consumers"]:
            order = c["createExtensionOrder"]
            self.assertEqual(order[-1], c["extension"])
            for dep in c["runtimeDependencies"]:
                self.assertIn(dep["provider"], order[:-1])

    def test_numerator_transition_and_zero_execution_governance(self):
        nt = self.audit["numeratorTransition"]
        self.assertEqual(nt["before"], "2/6")
        self.assertEqual(nt["after"], "3/6")
        self.assertEqual(nt["delta"], 1)
        gov = self.audit["governance"]
        for k in [
            "formalInclusionExecuted",
            "publicationExecuted",
            "signingExecuted",
            "mergeExecuted",
            "dispatchExecuted",
            "upstreamSent",
            "pr930Restarted",
        ]:
            self.assertIs(gov[k], False)


if __name__ == "__main__":
    unittest.main()
