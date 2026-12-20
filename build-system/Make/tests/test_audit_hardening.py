import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


class AuditHardeningTests(unittest.TestCase):
    """Source guards for the CustomGram audit fixes: StateReplay Anti-Delete/Edit hooks,
    Account.swift Ghost Mode presence alignment, VLESS core bundling in CI, and fast Postbox checks.
    """

    def test_state_replay_wires_all_anti_delete_and_edit_history_hooks(self):
        replay = read("submodules/TelegramCore/Sources/State/Sync/StateReplay+Messages.swift")
        self.assertIn("wgGlobalMessageIdsToDelete(ids, source: .remoteUpdate", replay)
        self.assertIn("wgMessageIdsToDelete(ids, source: .remoteUpdate", replay)
        self.assertIn("wgDeleteMessagesInRange(transaction: transaction", replay)
        self.assertIn("wgEditedMessageAttributes(", replay)
        # Keep StateSync recent-deletion reconciliation intact for in-flight history/dialog fills.
        self.assertIn("deletedMessageIds.append(contentsOf: ids.map { .global($0) })", replay)
        self.assertIn("contentsOf: ids.map { .messageId($0) }", replay)

    def test_account_online_presence_applies_wg_override_to_network_layer_too(self):
        account = read("submodules/TelegramCore/Sources/Account/Account.swift")
        self.assertIn("let effectiveOnlinePresenceSignal = wgOnlinePresenceSignal(ghostBasePresenceSignal", account)
        self.assertIn("shouldKeepOnlinePresence: effectiveOnlinePresenceSignal", account)
        self.assertIn("network.isUserOnline.set(effectiveOnlinePresenceSignal)", account)
        self.assertNotIn("network.isUserOnline.set(ghostBasePresenceSignal)", account)

    def test_ci_workflows_build_vless_core_prefetch_bazel_and_run_postbox_guard(self):
        build_wf = read(".github/workflows/build.yml")
        compile_wf = read(".github/workflows/compile.yml")
        checks_wf = read(".github/workflows/checks.yml")

        self.assertIn("Wraithgram/Features/Vless/Core/build-core.sh", build_wf)
        self.assertIn("Wraithgram/Features/Vless/Core/verify-core.sh build-output/ipa/CustomGram-for-resign.ipa", build_wf)
        self.assertIn("Prefetch Bazel (retry)", build_wf)
        self.assertIn("--retry 8 --retry-all-errors", build_wf)

        self.assertIn("Wraithgram/Features/Vless/Core/build-core.sh --simulator", compile_wf)
        self.assertIn("python3 build-system/Make/PostboxImportCheck.py", checks_wf)


if __name__ == "__main__":
    unittest.main()
