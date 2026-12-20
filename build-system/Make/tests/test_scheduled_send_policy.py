import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


SEND_SITES = (
    "submodules/TelegramUI/Sources/ChatController.swift",
    "submodules/TelegramUI/Sources/ChatControllerNode.swift",
    "submodules/TelegramUI/Sources/ChatControllerForwardMessages.swift",
    "submodules/TelegramUI/Sources/Chat/ChatControllerMediaRecording.swift",
    "submodules/TelegramUI/Components/VideoMessageCameraScreen/Sources/VideoMessageCameraScreen.swift",
    "submodules/TelegramUI/Components/Stories/StoryContainerScreen/Sources/StoryItemSetContainerViewSendMessage.swift",
    "submodules/ShareController/Sources/ShareController.swift",
    "submodules/TelegramCore/Sources/PendingMessages/StandaloneSendMessage.swift",
    "submodules/TelegramCore/Sources/Account/Account.swift",
)


class UnifiedSendDelayWiringTests(unittest.TestCase):
    """Source guards for the single unified send delay (`WGSendDelayPolicy` / `WGOutgoingHooks`)."""

    def test_legacy_duplicate_policy_and_send_hooks_are_retired(self):
        self.assertFalse((ROOT / "submodules/TelegramCore/Sources/PendingMessages/JerkgramScheduledSendPolicy.swift").exists())
        self.assertFalse((ROOT / "submodules/TelegramCore/Tests/JerkgramScheduledSendPolicyTests.swift").exists())
        for rel in SEND_SITES:
            with self.subTest(file=rel):
                text = read(rel)
                self.assertNotIn("jerkgram.GhostMode.ScheduledSend", text)
                self.assertNotIn("JerkgramScheduledSendPolicy", text)
                self.assertNotIn("timeIntervalSince1970) + 12", text)

    def test_classic_settings_exposes_no_duplicate_scheduled_send_toggle(self):
        classic = read("submodules/SettingsUI/Sources/GhostBase/GhostBaseSettingsController.swift")
        self.assertNotIn(".toggle(0, 9, GhostBaseKey.scheduledSend", classic)
        self.assertNotIn(".toggle(ghost, 9, GhostBaseKey.scheduledSend", classic)
        self.assertNotIn("if key == GhostBaseKey.scheduledSend", classic)

        archive = read("submodules/SettingsUI/Sources/Jerkgram/JerkgramArchiveFlowController.swift")
        self.assertNotIn('suiteName: "group.com.jerkgram.ios"', archive)
        self.assertIn('values.removeValue(forKey: "jerkgram.GhostMode.ScheduledSend")', archive)

        migrations = read("Wraithgram/Features/GhostMode/Sources/GhostMigrations.swift")
        self.assertIn('"sendDelay.retireJerkgram.v1"', migrations)
        self.assertIn(".setting.jerkgram.GhostMode.ScheduledSend", migrations)

    def test_wg_policy_exempts_saved_messages_secret_chats_bots_paid_and_all_ttl_media(self):
        policy = read("Wraithgram/Features/Shared/Sources/GhostMode/GhostPolicy.swift")
        decision = read("Wraithgram/Features/Shared/Sources/GhostMode/WGSendDelaySeconds.swift")
        self.assertIn("isAccountPeer: peerId == accountPeerId", policy)
        self.assertIn("isSecretChat: peerId.namespace == Namespaces.Peer.SecretChat", policy)
        self.assertIn("if attribute is OutgoingScheduleInfoMessageAttribute", policy)
        self.assertIn("if attribute is PaidStarsMessageAttribute", policy)
        self.assertIn("if attribute is AutoremoveTimeoutMessageAttribute", policy)
        self.assertIn("if attribute is AutoclearTimeoutMessageAttribute", policy)
        self.assertNotIn("attribute.timeout == viewOnceTimeout", policy)
        self.assertIn("if !enabled || mustSendImmediately || isAccountPeer || isSecretChat || isBot", decision)

    def test_ui_transitions_query_will_delay_send_so_composer_never_stalls(self):
        hooks = read("Wraithgram/WGHooks/Core/WGOutgoingHooks.swift")
        self.assertIn("public static func willDelaySend(", hooks)

        chat = read("submodules/TelegramUI/Sources/ChatController.swift")
        self.assertIn("func wgWillDelaySend(", chat)
        self.assertIn("WGOutgoingHooks.willDelaySend(", chat)
        self.assertIn("if wgIsDelayedSend {", chat)

        node = read("submodules/TelegramUI/Sources/ChatControllerNode.swift")
        self.assertIn("let wgIsDelayedSend = WGOutgoingHooks.willDelaySend(", node)
        self.assertLess(
            node.index("let peerId = effectivePresentationInterfaceState.chatLocation.peerId"),
            node.index("let wgIsDelayedSend = WGOutgoingHooks.willDelaySend("),
        )
        self.assertIn("if !wgIsDelayedSend {", node)
        self.assertIn("if wgIsDelayedSend {", node)

        recording = read("submodules/TelegramUI/Sources/Chat/ChatControllerMediaRecording.swift")
        self.assertIn("self.wgWillDelaySend(isSelfDestructing: isViewOnce)", recording)
        self.assertIn("self.wgWillDelaySend(explicitScheduleTime: scheduleTime", recording)
        self.assertIn("strongSelf.wgWillDelaySend(isSelfDestructing: viewOnce)", recording)

        camera = read("submodules/TelegramUI/Components/VideoMessageCameraScreen/Sources/VideoMessageCameraScreen.swift")
        self.assertIn("self.delaysSend(self.cameraState.isViewOnceEnabled)", camera)

        stories = read("submodules/TelegramUI/Components/Stories/StoryContainerScreen/Sources/StoryItemSetContainerViewSendMessage.swift")
        self.assertNotIn("ghostBaseStoryEffectiveScheduleTime", stories)
        self.assertIn("WGOutgoingHooks.willDelaySend(", stories)
        self.assertIn("isScheduled: scheduleTime != nil || wgIsDelayedSend", stories)


if __name__ == "__main__":
    unittest.main()
