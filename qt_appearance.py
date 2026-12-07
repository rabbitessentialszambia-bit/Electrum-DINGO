"""Consistent Qt controls without mixing native Windows light and dark colors."""
from PyQt6 import QtCore, QtGui


def apply_palette(app, scheme):
    palette = app.style().standardPalette()
    role = QtGui.QPalette.ColorRole
    dark = scheme == QtCore.Qt.ColorScheme.Dark
    colors = {
        role.Window: '#292d33' if dark else '#efefef',
        role.WindowText: '#ededed' if dark else '#202020',
        role.Base: '#1e2228' if dark else '#ffffff',
        role.AlternateBase: '#272c33' if dark else '#f5f5f5',
        role.Text: '#ededed' if dark else '#202020',
        role.Button: '#363c45' if dark else '#e5e5e5',
        role.ButtonText: '#ededed' if dark else '#202020',
        role.Mid: '#777f8a' if dark else '#949494',
        role.Dark: '#14171c' if dark else '#808080',
        role.Light: '#555e6a' if dark else '#ffffff',
        role.Shadow: '#101216' if dark else '#696969',
        role.Highlight: '#285eaa' if dark else '#2465b1',
        role.HighlightedText: '#ffffff',
        role.PlaceholderText: '#aeb6c2' if dark else '#626262',
        role.ToolTipBase: '#363c45' if dark else '#ffffdc',
        role.ToolTipText: '#ededed' if dark else '#202020',
        role.Link: '#8bbcff' if dark else '#0055aa',
        role.LinkVisited: '#c4a0ed' if dark else '#663399',
    }
    for key, value in colors.items():
        palette.setColor(key, QtGui.QColor(value))
    for key in (role.Text, role.WindowText, role.ButtonText):
        palette.setColor(QtGui.QPalette.ColorGroup.Disabled, key,
                         QtGui.QColor('#969da8' if dark else '#707070'))
    app.setPalette(palette)


def configure_appearance(app):
    # Native Windows styles can paint white controls over a dark Qt palette.
    # Fusion draws both the control frame and its contents from the same palette.
    app.setStyle('Fusion')
    hints = app.styleHints()
    apply_palette(app, hints.colorScheme())
    hints.colorSchemeChanged.connect(lambda scheme: apply_palette(app, scheme))
