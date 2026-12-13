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
        self.assertNotIn('classicSettings', screen)
        self.assertIn('rowsById["ghostMode.group"]', screen)
        self.assertIn('rowsById["customgram.browser"]', screen)
        skeleton = source(ui + 'Model/WGMenuSkeleton.swift')
        for tab, (section, _) in {'swiftgramChatList': ('appearance', 210), 'swiftgramTabs': ('appearance', 310), 'swiftgramChat': ('messages', 350), 'swiftgramMedia': ('media', 410), 'swiftgramStories': ('media', 500), 'swiftgramProfiles': ('appearance', 610), 'swiftgramNetwork': ('more', 150), 'swiftgramPro': ('more', 350)}.items():
            self.assertEqual(skeleton.count(f'id: .{tab}, section: .{section}Tabs,'), 1)
        self.assertNotIn('section: .swiftgramTabs,', skeleton)
        browser = source('submodules/SettingsUI/Sources/Data and Storage/WebBrowserSettingsController.swift')
        self.assertIn('["safari", "chrome"]', browser)
        self.assertNotIn('WGExtrasPolicy.allowsMoreBrowsers', browser)
        for lang in ('en', 'ru', 'uk', 'ar'):
            labels = json.loads(source(f'Wraithgram/Strings/{lang}/menu.json'))
            self.assertNotIn('Swiftgram', ' '.join(labels.values()))
            self.assertTrue(labels['menu.root.browser'])
            self.assertNotIn('menu.root.classicSettings', labels)

    def test_chat_toolbar(self):
        key = 'interface.inputBar.formattingToolbar'
        self.assertTrue(f'"{key}", default: true' in source('Wraithgram/Features/Interface/Sources/Settings/InterfaceSettings.swift'))
        self.assertTrue(f'rowsById["{key}"]' in source('Wraithgram/WGSettingsUI/Sources/Screens/WGMenuScreen.swift'))
        toolbar = source('Wraithgram/Features/Interface/Sources/Input/WGFormattingToolbar.swift')
        for item in ('UIScrollView', 'performFormatAction(.code)', 'formatAttributesDate(panel)', 'panel.insertText(', 'performFormatAction(.clearFormatting)'):
            self.assertTrue(item in toolbar, item)
