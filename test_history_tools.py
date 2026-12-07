import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PyQt6 import QtCore, QtWidgets
from desktop_wallet import Snapshot, Wallet
from dingo_wallet import create_phrase
from dingo_qt import MainWindow
from history_tools import decimal_amount, export_csv, spreadsheet_text


class HistoryTests(unittest.TestCase):
    def test_exact_amounts_and_spreadsheet_escaping(self):
        self.assertEqual(decimal_amount(-1), '-0.00000001')
        self.assertEqual(decimal_amount(9007199254740993), '90071992.54740993')
        self.assertEqual(decimal_amount(0), '0.00000000')
        for value in ('=1+1', ' +SUM(A1)', '-1+2', '@SUM(A1)', '\tformula', '\nformula'):
            self.assertTrue(spreadsheet_text(value).startswith("'"))
        self.assertEqual(spreadsheet_text('Обычный перевод'), 'Обычный перевод')

    def test_csv_unicode_quotes_pending_and_atomic_failure(self):
        record = dict(txid='ab'*32, timestamp=None, confirmations=0,
                      description='=1+1,"Перевод"\nновая строка', amount=-1, balance=9007199254740993)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'history.csv'
            export_csv(path, [record], 'DINGO')
            self.assertTrue(path.read_bytes().startswith(b'\xef\xbb\xbf'))
            with path.open(encoding='utf-8-sig', newline='') as handle:
                result = list(csv.DictReader(handle))
            self.assertEqual(result[0]['description'], "'" + record['description'])
            self.assertEqual(result[0]['amount'], '-0.00000001')
            self.assertEqual(result[0]['balance'], '90071992.54740993')
            self.assertEqual(result[0]['date_utc'], '')
            original = path.read_bytes()
            with patch('history_tools.os.replace', side_effect=PermissionError('locked')):
                with self.assertRaises(PermissionError):
                    export_csv(path, [], 'DINGO')
            self.assertEqual(path.read_bytes(), original)
            self.assertEqual(list(Path(tmp).glob('.history-*')), [])
            record['timestamp'], record['confirmations'] = 1704067200, 6
            export_csv(path, [record], 'DINGO')
            self.assertIn('2024-01-01T00:00:00+00:00', path.read_text(encoding='utf-8-sig'))

    def test_window_filter_refresh_and_export(self):
        app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
        with TemporaryDirectory() as tmp, patch.object(MainWindow, 'refresh'):
            directory = Path(tmp)
            wallet = Wallet.create(directory / 'wallet', create_phrase(), 'password', 'mainnet')
            settings = QtCore.QSettings(str(directory / 'ui.ini'), QtCore.QSettings.Format.IniFormat)
            window = MainWindow(wallet, directory, settings)
            try:
                panel = window.history_panel
                self.assertFalse(panel.export_button.isEnabled())
                address = wallet.address(0, 0)
                first, second = 'ab'*32, 'cd'*32
                wallet.document['labels'] = {first: 'Магазин', second: 'Savings'}
                window.snapshot = Snapshot(100000000, 0, [], [1, 0])
                window.snapshot.addresses = [(0, 0, address, 100000000, 2)]
                window.snapshot.transactions = [
                    dict(txid=first, confirmations=0, vin=[dict(addresses=[address], value=200000000)],
                         vout=[dict(addresses=[address], value=100000000)]),
                    dict(txid=second, confirmations=9, blockTime=1704067200, vin=[],
                         vout=[dict(addresses=[address], value=200000000)]),
                ]
                window.paint_data()
                self.assertEqual(len(panel.visible_records()), 2)
                panel.search.setText('  МАГАЗИН  ')
                self.assertEqual([r['txid'] for r in panel.visible_records()], [first])
                window.paint_data()
                self.assertEqual(len(panel.visible_records()), 1)
                self.assertEqual(panel.visible_records()[0]['amount'], -100000000)
                self.assertEqual(panel.visible_records()[0]['balance'], 100000000)
                self.assertEqual(window.history.topLevelItem(0).data(0, QtCore.Qt.ItemDataRole.UserRole)['txid'], first)
                target = directory / 'export.csv'
                with patch.object(QtWidgets.QFileDialog, 'getSaveFileName', return_value=(str(target), 'CSV (*.csv)')):
                    panel.export_button.click()
                with target.open(encoding='utf-8-sig', newline='') as handle:
                    rows = list(csv.DictReader(handle))
                self.assertEqual([r['txid'] for r in rows], [first])
                self.assertEqual(rows[0]['amount'], '-1.00000000')
                panel.search.setText(second.upper())
                self.assertEqual([r['txid'] for r in panel.visible_records()], [second])
                self.assertEqual(panel.visible_records()[0]['balance'], 200000000)
                panel.search.setText('no match')
                self.assertFalse(panel.export_button.isEnabled())
                panel.search.clear()
                self.assertEqual(len(panel.visible_records()), 2)
                with patch.object(QtWidgets.QFileDialog, 'getSaveFileName', return_value=('', '')), patch('history_tools.export_csv') as write:
                    panel.save_csv()
                    write.assert_not_called()
                with patch.object(QtWidgets.QFileDialog, 'getSaveFileName', return_value=(str(target), '')), patch('history_tools.export_csv', side_effect=PermissionError('locked')), patch.object(QtWidgets.QMessageBox, 'warning') as warning:
                    panel.save_csv()
                    warning.assert_called_once()
            finally:
                window.close()

