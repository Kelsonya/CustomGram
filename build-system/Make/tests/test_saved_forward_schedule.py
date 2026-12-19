import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


class SavedForwardScheduleTests(unittest.TestCase):
    def test_forwards_and_shares_use_only_unified_send_delay_with_saved_messages_exempt(self):
        forward = (ROOT / "submodules/TelegramUI/Sources/ChatControllerForwardMessages.swift").read_text(encoding="utf-8")
        share = (ROOT / "submodules/ShareController/Sources/ShareController.swift").read_text(encoding="utf-8")
        enqueue = (ROOT / "submodules/TelegramCore/Sources/PendingMessages/EnqueueMessage.swift").read_text(encoding="utf-8")
        policy = (ROOT / "Wraithgram/Features/Shared/Sources/GhostMode/GhostPolicy.swift").read_text(encoding="utf-8")

        self.assertNotIn("jerkgram.GhostMode.ScheduledSend", forward)
        self.assertNotIn("timeIntervalSince1970) + 12", forward)
        self.assertNotIn("jerkgram.GhostMode.ScheduledSend", share)
        self.assertNotIn("timeIntervalSince1970) + 12", share)
        self.assertIn("wgApplyOutgoingSendDelay(", enqueue)
        self.assertIn("isAccountPeer: peerId == accountPeerId", policy)


if __name__ == "__main__":
    unittest.main()
