import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[3]


def source(path):
    return (ROOT / path).read_text(encoding='utf-8')


class CustomGramUI(unittest.TestCase):
    def test_icon_inventory_and_completion(self):
        build = source('Telegram/BUILD')
        self.assertIn('for name in alternate_icon_folders', build.split('primary_app_icon = "CustomGram"')[1].split('resources =')[0])
        icons = build.split('alternate_icon_folders = [')[1].split(']')[0]
        for name in icons.split('"')[1::2]:
            self.assertTrue(list((ROOT / 'Telegram/Telegram-iOS' / (name + '.alticon')).glob('*.png')), name)
        controller = source('submodules/SettingsUI/Sources/Themes/ThemeSettingsController.swift')
        update = controller.split('requestSetAlternateIconName(')[1].split('}, editTheme:')[0]
        self.assertTrue('if success' in update and 'currentAppIconName.set(icon.name)' in update)

    def test_single_entry_and_reachable_submenus(self):
        ui = 'Wraithgram/WGSettingsUI/Sources/'
        self.assertEqual(source(ui + 'WGSettingsUI.swift').count('WGSettingsTabHooks.rows.register('), 1)
        peer = source('submodules/TelegramUI/Components/PeerInfo/PeerInfoScreen/Sources/PeerInfoSettingsItems.swift')
        self.assertFalse('items[.ghostbase]!.append(' in peer)
        screen = source(ui + 'Screens/WGMenuScreen.swift')
        self.assertFalse('if category == .swiftgram {' in screen)
        self.assertTrue('makeClassicSettingsController' in screen)
        self.assertTrue('id: .swiftgramPro, section: .swiftgramTabs' in source(ui + 'Model/WGMenuSkeleton.swift'))
        for lang in ('en', 'ru', 'uk', 'ar'):
            labels = json.loads(source(f'Wraithgram/Strings/{lang}/menu.json'))
            self.assertNotIn('Swiftgram', ' '.join(labels.values()))
            self.assertTrue(labels['menu.root.classicSettings'])

    def test_chat_toolbar(self):
        key = 'interface.inputBar.formattingToolbar'
        self.assertTrue(f'"{key}", default: true' in source('Wraithgram/Features/Interface/Sources/Settings/InterfaceSettings.swift'))
        self.assertTrue(f'rowsById["{key}"]' in source('Wraithgram/WGSettingsUI/Sources/Screens/WGMenuScreen.swift'))
        toolbar = source('Wraithgram/Features/Interface/Sources/Input/WGFormattingToolbar.swift')
        for item in ('UIScrollView', 'performFormatAction(.code)', 'formatAttributesDate(panel)', 'panel.insertText(', 'performFormatAction(.clearFormatting)'):
            self.assertTrue(item in toolbar, item)
