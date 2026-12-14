"""Source integration guards for the shared Settings/profile renderer (UIKit on CI)."""
from pathlib import Path
import unittest


SOURCES = (Path(__file__).resolve().parents[3] / "submodules/TelegramUI/Components"
           / "PeerInfo/PeerInfoScreen/Sources")


class SettingsThemeTests(unittest.TestCase):
    def test_profile_client_and_adjacent_shortcuts_share_native_row_separators(self):
        root = Path(__file__).resolve().parents[3]
        client = (root / 'Wraithgram/WGSettingsUI/Sources/WGSettingsUI.swift').read_text(encoding='utf-8')
        items = (SOURCES / 'PeerInfoSettingsItems.swift').read_text(encoding='utf-8')
        self.assertIn('placement: .belowMyProfile', client)
        self.assertIn('section == .shortcuts, result.last?.0 == AnyHashable(SettingsSection.myProfile)', items)
        self.assertIn('result[result.count - 1].1.append(contentsOf: sectionItems)', items)
        # The renderer reuses nodes by ID within a card; verify the real built-in IDs.
        import re
        ids = re.findall(r'items\[\.(?:shortcuts|myProfile)\]!\.append\(PeerInfoScreenDisclosureItem\(id: (\d+)', items)
        self.assertGreater(len(ids), 2)
        self.assertEqual(len(set(ids)), len(ids))

    def test_regular_settings_cards_own_their_fill_and_corner_geometry(self):
        screen = (SOURCES / 'PeerInfoScreen.swift').read_text(encoding='utf-8')
        container = (SOURCES / 'PeerInfoScreenItemSectionContainerNode.swift').read_text(encoding='utf-8')
        self.assertEqual(screen.count('isSettingsCard: self.isSettings'), 1,
                         'Only regular Settings sections should opt in, not editing/profile sections')
        self.assertIn('if self.isSettingsCard {', container)
        self.assertIn('itemBlocksBackgroundColor.withAlphaComponent(1.0)', container)
        self.assertIn('if ownsCardCorners {\n                itemHeight = PresentationResourcesItemList.withGhostBaseGlassCornerFillerSuppressed', container)
        self.assertIn('if ownsCardCorners {\n            let containsBio', container)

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
