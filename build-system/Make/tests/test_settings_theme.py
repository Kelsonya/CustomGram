"""Source integration guards for the shared Settings/profile renderer (UIKit on CI)."""
from pathlib import Path
import unittest


SOURCES = (Path(__file__).resolve().parents[3] / "submodules/TelegramUI/Components"
           / "PeerInfo/PeerInfoScreen/Sources")


class SettingsThemeTests(unittest.TestCase):
    def test_settings_does_not_admit_or_export_profile_material(self):
        screen = (SOURCES / 'PeerInfoScreen.swift').read_text(encoding='utf-8')
        header = (SOURCES / 'PeerInfoHeaderNode.swift').read_text(encoding='utf-8')
        policy = (SOURCES / 'GhostBaseProfileFullscreenBackground.swift').read_text(encoding='utf-8')
        self.assertTrue('guard !isSettings, GhostBaseGlassStyle.allowsTransparentSurfaces' in policy,
                        'Settings currently admits the profile photo renderer')
        for source in (screen, header):
            self.assertNotIn('GhostBaseProfileGlassRuntime.loadSettings()', source)
        self.assertNotIn('makeSettingsBackdropView', screen)

    def test_settings_canvas_and_header_follow_chat_list_theme(self):
        screen = (SOURCES / 'PeerInfoScreen.swift').read_text(encoding='utf-8')
        header = (SOURCES / 'PeerInfoHeaderNode.swift').read_text(encoding='utf-8')
        self.assertTrue('self.presentationData.theme.chatList.backgroundColor' in screen,
                        'Settings does not use the Chats canvas color')
        self.assertTrue('let coverPeer = self.isSettings ? nil : peer' in header,
                        'Settings header still applies the account profile cover')
