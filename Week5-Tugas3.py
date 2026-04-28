import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QTextEdit, QFileDialog,
    QMessageBox, QToolBar, QStatusBar, QDialog,
    QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton, QLabel,
    QFontDialog
)
from PySide6.QtGui import QAction, QKeySequence


# ================= FIND & REPLACE =================
class FindReplaceDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Find & Replace")

        layout = QVBoxLayout()

        self.find_input = QLineEdit()
        self.replace_input = QLineEdit()

        layout.addWidget(QLabel("Find:"))
        layout.addWidget(self.find_input)
        layout.addWidget(QLabel("Replace:"))
        layout.addWidget(self.replace_input)

        self.btn_find = QPushButton("Find Next")
        self.btn_replace = QPushButton("Replace")
        self.btn_replace_all = QPushButton("Replace All")

        btn_layout = QHBoxLayout()
        btn_layout.addWidget(self.btn_find)
        btn_layout.addWidget(self.btn_replace)
        btn_layout.addWidget(self.btn_replace_all)

        layout.addLayout(btn_layout)
        self.setLayout(layout)


# ================= MAIN APP =================
class Notepad(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Untitled - Notepad")
        self.resize(800, 600)

        self.text_edit = QTextEdit()
        self.setCentralWidget(self.text_edit)

        self.file_path = None
        self.is_modified = False

        self.create_menu()
        self.create_toolbar()
        self.create_statusbar()
        self.apply_style()

        self.text_edit.textChanged.connect(self.on_text_changed)
        self.text_edit.cursorPositionChanged.connect(self.update_status)

    # ================= MENU =================
    def create_menu(self):
        menu = self.menuBar()

        # FILE
        file_menu = menu.addMenu("File")
        file_menu.addAction("New", self.new_file, QKeySequence.New)
        file_menu.addAction("Open", self.open_file, QKeySequence.Open)
        file_menu.addAction("Save", self.save_file, QKeySequence.Save)
        file_menu.addAction("Save As", self.save_as)

        # EDIT
        edit_menu = menu.addMenu("Edit")
        edit_menu.addAction("Undo", self.text_edit.undo, QKeySequence.Undo)
        edit_menu.addAction("Redo", self.text_edit.redo, QKeySequence.Redo)
        edit_menu.addSeparator()
        edit_menu.addAction("Cut", self.text_edit.cut, QKeySequence.Cut)
        edit_menu.addAction("Copy", self.text_edit.copy, QKeySequence.Copy)
        edit_menu.addAction("Paste", self.text_edit.paste, QKeySequence.Paste)
        edit_menu.addAction("Select All", self.text_edit.selectAll, QKeySequence.SelectAll)

        find_action = QAction("Find & Replace", self)
        find_action.setShortcut("Ctrl+F")
        find_action.triggered.connect(self.open_find_dialog)
        edit_menu.addAction(find_action)

        # FORMAT
        format_menu = menu.addMenu("Format")

        font_action = QAction("Font", self)
        font_action.triggered.connect(self.select_font)

        self.wrap_action = QAction("Word Wrap", self, checkable=True)
        self.wrap_action.setChecked(True)
        self.wrap_action.triggered.connect(self.toggle_wrap)

        format_menu.addAction(font_action)
        format_menu.addAction(self.wrap_action)

        # HELP
        help_menu = menu.addMenu("Help")
        help_menu.addAction("About", self.show_about)

    # ================= TOOLBAR =================
    def create_toolbar(self):
        toolbar = QToolBar()
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        toolbar.addAction("📄 New", self.new_file)
        toolbar.addAction("📂 Open", self.open_file)
        toolbar.addAction("💾 Save", self.save_file)

        toolbar.addSeparator()

        toolbar.addAction("✂️ Cut", self.text_edit.cut)
        toolbar.addAction("📋 Copy", self.text_edit.copy)
        toolbar.addAction("📌 Paste", self.text_edit.paste)

        toolbar.addSeparator()

        toolbar.addAction("🔍 Find", self.open_find_dialog)

    # ================= STATUS =================
    def create_statusbar(self):
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.update_status()

    def update_status(self):
        cursor = self.text_edit.textCursor()
        line = cursor.blockNumber() + 1
        col = cursor.columnNumber() + 1
        self.status.showMessage(f"Baris: {line} | Kolom: {col}")

    # ================= FILE =================
    def new_file(self):
        if self.confirm_exit():
            self.text_edit.clear()
            self.file_path = None
            self.setWindowTitle("Untitled - Notepad")

    def open_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open File")
        if path:
            with open(path, "r", encoding="utf-8") as f:
                self.text_edit.setText(f.read())
            self.file_path = path
            self.setWindowTitle(path)

    def save_file(self):
        if self.file_path:
            with open(self.file_path, "w", encoding="utf-8") as f:
                f.write(self.text_edit.toPlainText())
            self.is_modified = False
            self.update_title()
        else:
            self.save_as()

    def save_as(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save File")
        if path:
            self.file_path = path
            self.save_file()

    # ================= EDIT =================
    def on_text_changed(self):
        self.is_modified = True
        self.update_title()

    def update_title(self):
        title = self.file_path if self.file_path else "Untitled"
        if self.is_modified:
            title += " *"
        self.setWindowTitle(title)

    # ================= FIND =================
    def open_find_dialog(self):
        self.dialog = FindReplaceDialog(self)

        self.dialog.btn_find.clicked.connect(self.find_text)
        self.dialog.btn_replace.clicked.connect(self.replace_text)
        self.dialog.btn_replace_all.clicked.connect(self.replace_all)

        self.dialog.show()

    def find_text(self):
        text = self.dialog.find_input.text()
        self.text_edit.find(text)

    def replace_text(self):
        cursor = self.text_edit.textCursor()
        if cursor.hasSelection():
            cursor.insertText(self.dialog.replace_input.text())

    def replace_all(self):
        text = self.text_edit.toPlainText()
        text = text.replace(
            self.dialog.find_input.text(),
            self.dialog.replace_input.text()
        )
        self.text_edit.setText(text)

    # ================= FORMAT =================
    def select_font(self):
        font, ok = QFontDialog.getFont()
        if ok:
            self.text_edit.setFont(font)

    def toggle_wrap(self):
        if self.wrap_action.isChecked():
            self.text_edit.setLineWrapMode(QTextEdit.WidgetWidth)
        else:
            self.text_edit.setLineWrapMode(QTextEdit.NoWrap)

    # ================= EXIT =================
    def confirm_exit(self):
        if self.is_modified:
            reply = QMessageBox.question(
                self,
                "Warning",
                "File belum disimpan. Keluar?",
                QMessageBox.Yes | QMessageBox.No
            )
            return reply == QMessageBox.Yes
        return True

    def closeEvent(self, event):
        if self.confirm_exit():
            event.accept()
        else:
            event.ignore()

    # ================= ABOUT =================
    def show_about(self):
        QMessageBox.information(self, "About", "Notepad Clone PySide6")

    # ================= STYLE =================
    def apply_style(self):
        self.setStyleSheet("""
        QMainWindow { background-color: #dfe6e9; }
        QTextEdit {
            background: white;
            font-size: 14px;
            padding: 10px;
            border: none;
        }
        QMenuBar { background: #2f3e4e; color: white; }
        QMenuBar::item:selected { background: #3f566b; }
        QToolBar { background: #ecf0f1; }
        QStatusBar { background: #ecf0f1; }
        """)


# ================= RUN APP =================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Notepad()
    window.show()
    sys.exit(app.exec())