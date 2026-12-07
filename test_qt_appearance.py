import unittest
from PyQt6 import QtCore, QtGui, QtWidgets as W
from qt_appearance import configure_appearance, apply_palette


def luminance(color):
    values = [color.redF(), color.greenF(), color.blueF()]
    values = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in values]
    return sum(a * b for a, b in zip(values, (.2126, .7152, .0722)))


class AppearanceTests(unittest.TestCase):
    def test_light_dark_and_system_theme_keep_fields_readable(self):
        app = W.QApplication.instance() or W.QApplication([])
        configure_appearance(app)
        self.assertEqual(app.style().objectName().lower(), 'fusion')
        role = QtGui.QPalette.ColorRole
        try:
            for scheme in (QtCore.Qt.ColorScheme.Light, QtCore.Qt.ColorScheme.Dark):
                apply_palette(app, scheme)
                edit = W.QLineEdit('123.456')
                palette = edit.palette()
                fg, bg = luminance(palette.color(role.Text)), luminance(palette.color(role.Base))
                self.assertGreater((max(fg, bg) + .05) / (min(fg, bg) + .05), 7)
                self.assertNotEqual(palette.color(role.Window), palette.color(role.Base))
                self.assertNotEqual(palette.color(role.Mid), palette.color(role.Base))
                self.assertEqual(palette.color(role.Base).lightness() < 128, scheme == QtCore.Qt.ColorScheme.Dark)
                edit.close()
        finally:
            apply_palette(app, app.styleHints().colorScheme())
