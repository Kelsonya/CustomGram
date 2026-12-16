import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


POLICY = "submodules/TelegramCore/Sources/PendingMessages/JerkgramScheduledSendPolicy.swift"
# Call sites that decide the legacy `jerkgram.GhostMode.ScheduledSend` delay for a message the user sends
# from the composer, the voice recorder, the share sheet or a standalone sender.
ROUTED = {
    "submodules/TelegramUI/Sources/ChatController.swift": 3,
    "submodules/TelegramUI/Sources/Chat/ChatControllerMediaRecording.swift": 2,
    "submodules/TelegramUI/Sources/ChatControllerNode.swift": 1,
    "submodules/ShareController/Sources/ShareController.swift": 1,
    "submodules/TelegramCore/Sources/PendingMessages/StandaloneSendMessage.swift": 1,
}


class ScheduledSendPolicyWiringTests(unittest.TestCase):
    """Source guards: a CI-less pin that the legacy delay is decided by one policy, not re-derived per site.

    The behaviour itself is covered by `JerkgramScheduledSendPolicyTests` (TelegramCore Tests); these only keep
    the call sites from drifting back to `Date() + 12` without the Saved Messages / secret chat exemptions.
    """

    def test_policy_has_the_exemptions(self):
        policy = read(POLICY)
        self.assertIn("if let explicitScheduleTime", policy)
        self.assertIn("if target != .ordinary", policy)
        self.assertIn("hasExistingSchedule || isSelfDestructing || inScheduledMessages", policy)
        self.assertIn("jerkgram.GhostMode.ScheduledSend", policy)

    def test_explicit_schedule_wins_before_any_exemption(self):
        policy = read(POLICY)
        self.assertLess(policy.index("if let explicitScheduleTime"), policy.index("if target != .ordinary"))

    def test_send_sites_go_through_the_policy(self):
        for rel, minimum in ROUTED.items():
            with self.subTest(file=rel):
                text = read(rel)
                count = len(re.findall(r"JerkgramScheduledSendPolicy\.(?:scheduleTime|delaysSend)\(", text))
                self.assertGreaterEqual(count, minimum, rel)

    def test_no_send_site_adds_a_bare_twelve_seconds(self):
        # The forward paths (ChatControllerForwardMessages, the share sheet's forward batch) keep their own,
        # already Saved-Messages-exempt, 12 s and are pinned by test_saved_forward_schedule.
        for rel in ROUTED:
            with self.subTest(file=rel):
                text = read(rel)
                for line in text.splitlines():
                    if "timeIntervalSince1970) + 12" in line and "ghostBasePostShareScheduleTime" not in line:
                        # transformEnqueueMessages derives `now` back from this base: it is the policy's input.
                        self.assertIn("ghostBaseScheduleBaseTime", line, f"{rel}: {line.strip()}")

    def test_the_share_sheet_knows_the_target_peer(self):
        share = read("submodules/ShareController/Sources/ShareController.swift")
        self.assertIn("sendPaidMessageStars: StarsAmount?, peerId: PeerId) -> [EnqueueMessage]", share)
        self.assertNotIn("transformMessages(messages, showNames: showNames, silently: silently, sendPaidMessageStars: requiresStars[peerId])\n                    shareSignals.append(enqueueMessages", share.replace("\r\n", "\n"))

    def test_standalone_sender_exempts_saved_messages(self):
        core = read("submodules/TelegramCore/Sources/PendingMessages/StandaloneSendMessage.swift")
        self.assertIn("isAccountPeer: peerId == accountPeerId", core)
        self.assertIn("ghostBaseV10SApplyStandaloneSchedule(accountPeerId: accountPeerId, peerId: peerId", core)

    def test_explicit_schedule_is_not_dropped_by_the_composer(self):
        chat = read("submodules/TelegramUI/Sources/ChatController.swift")
        self.assertIn("explicitScheduleTime: scheduleTime", chat)


if __name__ == "__main__":
    unittest.main()
