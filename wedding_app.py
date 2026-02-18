import sys
import os
import sqlite3
import pandas as pd
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget, QMessageBox, QTableWidgetItem, QHeaderView
from PySide6.QtUiTools import QUiLoader
from PySide6.QtCore import QFile, Qt
from database import init_db, add_guest, get_all_guests, get_totals, get_guest_by_name, update_guest, delete_guest

class WeddingApp(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # Load UI
        loader = QUiLoader()
        ui_file = QFile("wedding.ui")
        ui_file.open(QFile.ReadOnly)
        self.ui = loader.load(ui_file, self)
        ui_file.close()
        
        self.setCentralWidget(self.ui)
        self.setWindowTitle("កម្មវិធីកត់ចំណងដៃ")
        
        # Connect buttons
        self.ui.btnadd.clicked.connect(self.save_guest)
        self.ui.btnshow.clicked.connect(self.open_update_window)
        
        # Setup Table
        self.setup_table()
        self.refresh_data()
        
        # Export labels (as buttons)
        self.ui.toexcel.mousePressEvent = self.export_to_excel
        self.ui.topdf.mousePressEvent = self.export_to_pdf

    def setup_table(self):
        self.ui.datatable.setColumnCount(6)
        self.ui.datatable.setHorizontalHeaderLabels(["ID", "ឈ្មោះភ្ញៀវ", "លុយខ្មែរ", "លុយដុល្លា", "ទីលំនៅ", "ផ្សេងៗ"])
        self.ui.datatable.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

    def refresh_data(self):
        guests = get_all_guests()
        self.ui.datatable.setRowCount(0)
        for row_number, row_data in enumerate(guests):
            self.ui.datatable.insertRow(row_number)
            for column_number, data in enumerate(row_data):
                self.ui.datatable.setItem(row_number, column_number, QTableWidgetItem(str(data)))
        
        # Update totals
        total_guests, total_khmer, total_dollar = get_totals()
        self.ui.totalname.setText(f"ចំនួនភ្ញៀវ: {total_guests}")
        self.ui.totalkhmer.setText(f"លុយខ្មែរ: {total_khmer:,}៛")
        self.ui.totaldollar.setText(f"លុយដុល្លា: {total_dollar:,.2f}$")

    def save_guest(self):
        name = self.ui.txtname.text()
        khmer = self.ui.txtkhmer.text() or "0"
        dollar = self.ui.txtdollar.text() or "0"
        address = self.ui.txtaddress.text()
        other = self.ui.txtother.text()
        
        if not name:
            QMessageBox.warning(self, "កំហុស", "សូមបញ្ចូលឈ្មោះភ្ញៀវ!")
            return
            
        try:
            add_guest(name, int(khmer), float(dollar), address, other)
            self.refresh_data()
            self.clear_inputs()
            QMessageBox.information(self, "ជោគជ័យ", "បានរក្សាទុកពត៌មានភ្ញៀវរួចរាល់!")
        except Exception as e:
            QMessageBox.critical(self, "កំហុស", f"មិនអាចរក្សាទុកបានទេ: {str(e)}")

    def clear_inputs(self):
        self.ui.txtname.clear()
        self.ui.txtkhmer.clear()
        self.ui.txtdollar.clear()
        self.ui.txtaddress.clear()
        self.ui.txtother.clear()

    def open_update_window(self, event=None):
        self.update_window = UpdateWindow(self)
        self.update_window.show()

    def export_to_excel(self, event):
        try:
            guests = get_all_guests()
            df = pd.DataFrame(guests, columns=["ID", "ឈ្មោះភ្ញៀវ", "លុយខ្មែរ", "លុយដុល្លា", "ទីលំនៅ", "ផ្សេងៗ"])
            df.to_excel("Wedding_Guests.xlsx", index=False)
            QMessageBox.information(self, "ជោគជ័យ", "បាននាំចេញទៅ Excel រួចរាល់ (Wedding_Guests.xlsx)")
        except Exception as e:
            QMessageBox.critical(self, "កំហុស", f"មិនអាចនាំចេញបានទេ: {str(e)}")

    def export_to_pdf(self, event):
        QMessageBox.information(self, "ដំណឹង", "មុខងារនាំចេញជា PDF កំពុងរៀបចំ...")

class UpdateWindow(QWidget):
    def __init__(self, main_app):
        super().__init__()
        self.main_app = main_app
        
        loader = QUiLoader()
        ui_file = QFile("client.ui")
        ui_file.open(QFile.ReadOnly)
        self.ui = loader.load(ui_file, self)
        ui_file.close()
        
        self.setWindowTitle("កែប្រែពត៌មានភ្ញៀវ")
        
        # Load guest names into combo box
        self.refresh_names()
        
        # Connect signals
        self.ui.listname.currentTextChanged.connect(self.load_guest_details)
        self.ui.btnupdate.clicked.connect(self.update_data)
        self.ui.btndelete.clicked.connect(self.delete_data)

    def refresh_names(self):
        self.ui.listname.clear()
        guests = get_all_guests()
        for guest in guests:
            self.ui.listname.addItem(guest[1]) # Name is at index 1

    def load_guest_details(self, name):
        if not name: return
        guest = get_guest_by_name(name)
        if guest:
            self.current_guest_id = guest[0]
            self.ui.ckhmer.setText(str(guest[2]))
            self.ui.cdollar.setText(str(guest[3]))
            self.ui.caddress.setText(guest[4])
            self.ui.cother.setText(guest[5])

    def update_data(self):
        khmer = self.ui.ckhmer.text() or "0"
        dollar = self.ui.cdollar.text() or "0"
        address = self.ui.caddress.text()
        other = self.ui.cother.text()
        
        try:
            update_guest(self.current_guest_id, int(khmer), float(dollar), address, other)
            self.main_app.refresh_data()
            QMessageBox.information(self, "ជោគជ័យ", "បានកែប្រែរួចរាល់!")
        except Exception as e:
            QMessageBox.critical(self, "កំហុស", f"មិនអាចកែប្រែបានទេ: {str(e)}")

    def delete_data(self):
        reply = QMessageBox.question(self, 'បញ្ជាក់', 'តើអ្នកពិតជាចង់លុបភ្ញៀវនេះមែនទេ?', 
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            try:
                delete_guest(self.current_guest_id)
                self.refresh_names()
                self.main_app.refresh_data()
                QMessageBox.information(self, "ជោគជ័យ", "បានលុបរួចរាល់!")
            except Exception as e:
                QMessageBox.critical(self, "កំហុស", f"មិនអាចលុបបានទេ: {str(e)}")

if __name__ == "__main__":
    init_db()
    app = QApplication(sys.argv)
    window = WeddingApp()
    window.show()
    sys.exit(app.exec())
