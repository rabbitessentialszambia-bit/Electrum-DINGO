"""Local history filtering and spreadsheet-safe, atomic CSV export."""
import csv
from datetime import datetime, timezone
import io
import os
from pathlib import Path
import tempfile

from PyQt6 import QtCore, QtWidgets as W
from dingo_i18n import tr

EXPORT_ROLE = int(QtCore.Qt.ItemDataRole.UserRole) + 1


def decimal_amount(value):
    """All supported coins have eight decimals; never round through a float."""
    value = int(value)
    return ("-" if value < 0 else "") + f"{abs(value) // 100_000_000}.{abs(value) % 100_000_000:08d}"


def spreadsheet_text(value):
    text = str(value)
    # Descriptions are user controlled. Quoting CSV alone does not stop formulas.
    return "'" + text if text.lstrip().startswith(("=", "+", "-", "@")) or text.startswith(("\t", "\r", "\n")) else text


def export_csv(path, records, ticker):
    """Replace the destination only after a complete export has been written."""
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(["txid", "date_utc", "confirmations", "description", "amount", "balance", "currency"])
    for record in records:
        timestamp = record["timestamp"]
        date = datetime.fromtimestamp(timestamp, timezone.utc).isoformat() if timestamp else ""
        writer.writerow([record["txid"], date, record["confirmations"], spreadsheet_text(record["description"]),
                         decimal_amount(record["amount"]), decimal_amount(record["balance"]), ticker])
    target = Path(path)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8-sig", newline="", dir=target.parent,
                                         prefix=".history-", suffix=".tmp", delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(buffer.getvalue())
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, target)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


class HistoryPanel(W.QWidget):
    def __init__(self, tree, ticker, parent=None):
        super().__init__(parent)
        self.tree, self.ticker = tree, ticker
        layout = W.QVBoxLayout(self)
        toolbar = W.QHBoxLayout()
        self.search = W.QLineEdit()
        self.search.setPlaceholderText(tr("Search history…"))
        self.search.setToolTip(tr("Description") + " / TXID")
        self.search.setClearButtonEnabled(True)
        self.export_button = W.QPushButton(tr("Export CSV…"))
        self.export_button.setEnabled(False)
        toolbar.addWidget(self.search, 1)
        toolbar.addWidget(self.export_button)
        layout.addLayout(toolbar)
        layout.addWidget(tree)
        self.search.textChanged.connect(self.apply_filter)
        self.export_button.clicked.connect(self.save_csv)

    def visible_records(self):
        return [item.data(0, EXPORT_ROLE) for i in range(self.tree.topLevelItemCount())
                if not (item := self.tree.topLevelItem(i)).isHidden()]

    def apply_filter(self):
        query = self.search.text().strip().casefold()
        for i in range(self.tree.topLevelItemCount()):
            item = self.tree.topLevelItem(i)
            record = item.data(0, EXPORT_ROLE)
            text = record["txid"] + " " + " ".join(item.text(c) for c in range(self.tree.columnCount()))
            item.setHidden(query not in text.casefold())
        self.export_button.setEnabled(bool(self.visible_records()))

    def save_csv(self):
        records = self.visible_records()
        if not records:
            return
        path, _ = W.QFileDialog.getSaveFileName(self, tr("Export CSV…"), f"{self.ticker}-history.csv", "CSV (*.csv)")
        if not path:
            return
        try:
            export_csv(path, records, self.ticker)
        except (OSError, ValueError, OverflowError) as exc:
            W.QMessageBox.warning(self, tr("Export CSV…"), str(exc))
