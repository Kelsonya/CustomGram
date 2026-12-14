import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


class SavedForwardScheduleTests(unittest.TestCase):
    def test_legacy_delay_never_schedules_saved_messages(self):
        forward = (ROOT / "submodules/TelegramUI/Sources/ChatControllerForwardMessages.swift").read_text(encoding="utf-8")
        share = (ROOT / "submodules/ShareController/Sources/ShareController.swift").read_text(encoding="utf-8")
        self.assertIn("ghostBaseSH1ScheduledSendEnabled && !shouldDivert && peer.id != strongSelf.context.account.peerId", forward)
        self.assertIn("ghostBasePostShareScheduledEnabled && peerId != currentContext.context.account.peerId", share)
