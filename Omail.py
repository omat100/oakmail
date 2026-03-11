import sys
import email
import imaplib
import threading

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QTabWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout,
    QLineEdit, QPlainTextEdit, QPushButton,
    QLabel, QScrollArea, QMessageBox, QFrame, QSizePolicy
)
from PyQt5.QtCore import Qt, pyqtSignal, QObject
from PyQt5.QtGui import QFont, QColor

import newmail


STYLE = """
    QMainWindow, QWidget {
        background-color: #f5f6f8;
        font-family: Segoe UI, Arial, sans-serif;
        font-size: 13px;
        color: #222;
    }
    QTabWidget::pane {
        border: none;
        background: #f5f6f8;
    }
    QTabBar::tab {
        background: #e8eaed;
        color: #555;
        padding: 8px 22px;
        border-top-left-radius: 6px;
        border-top-right-radius: 6px;
        margin-right: 3px;
        font-weight: bold;
    }
    QTabBar::tab:selected {
        background: #fff;
        color: #4a90d9;
        border-bottom: 2px solid #4a90d9;
    }
    QLineEdit {
        background: #fff;
        border: 1px solid #ddd;
        border-radius: 5px;
        padding: 5px 8px;
    }
    QLineEdit:focus {
        border: 1.5px solid #4a90d9;
    }
    QPushButton {
        background-color: #4a90d9;
        color: white;
        border: none;
        border-radius: 5px;
        padding: 7px 18px;
        font-weight: bold;
    }
    QPushButton:hover { background-color: #357abd; }
    QPushButton:pressed { background-color: #2a6099; }
    QPushButton#dangerBtn {
        background-color: #fff;
        color: #e53935;
        border: 1px solid #e53935;
        font-size: 11px;
        padding: 3px 10px;
    }
    QPushButton#dangerBtn:hover { background-color: #ffebee; }
    QPlainTextEdit {
        background: #fff;
        border: 1px solid #ddd;
        border-radius: 5px;
        padding: 6px;
    }
    QScrollArea { border: none; }
    QLabel#sectionTitle {
        font-size: 16px;
        font-weight: bold;
        color: #4a90d9;
        padding: 6px 0;
    }
"""

class InboxSignals(QObject):
    email_ready = pyqtSignal(str, str, str)   # from, subject, body
    loading_done = pyqtSignal()
    error = pyqtSignal(str)


class InboxTab(QWidget):
    MAX_EMAILS = 20

    def __init__(self):
        super().__init__()
        self.signals = InboxSignals()
        self.signals.email_ready.connect(self._add_email_card)
        self.signals.loading_done.connect(self._on_load_done)
        self.signals.error.connect(self._on_error)
        self._build_ui()
        self._load_inbox()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 8)
        layout.setSpacing(8)

        header = QHBoxLayout()
        title = QLabel("Inbox")
        title.setObjectName("sectionTitle")
        header.addWidget(title)
        header.addStretch()
        self.refresh_btn = QPushButton("⟳ Refresh")
        self.refresh_btn.setFixedWidth(100)
        self.refresh_btn.clicked.connect(self._load_inbox)
        header.addWidget(self.refresh_btn)
        layout.addLayout(header)

        self.status_label = QLabel("Loading emails…")
        self.status_label.setStyleSheet("color: #888; font-size: 12px;")
        layout.addWidget(self.status_label)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        self.card_container = QWidget()
        self.card_layout = QVBoxLayout(self.card_container)
        self.card_layout.setSpacing(8)
        self.card_layout.setContentsMargins(0, 0, 8, 0)
        self.card_layout.addStretch()

        self.scroll.setWidget(self.card_container)
        layout.addWidget(self.scroll)

    def _load_inbox(self):
        while self.card_layout.count() > 1:
            item = self.card_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        self.status_label.setText("Loading emails…")
        self.refresh_btn.setEnabled(False)
        threading.Thread(target=self._fetch_emails, daemon=True).start()

    def _fetch_emails(self):
        try:
            creds = newmail.read_credentials()
            imap_server = creds["imap"]

            mail = imaplib.IMAP4_SSL(imap_server)
            mail.login(creds["email"], creds["password"])
            mail.select("inbox")

            status, data = mail.search(None, "ALL")
            mail_ids = data[0].split()
            mail_ids = mail_ids[-self.MAX_EMAILS:][::-1]

            for i in mail_ids:
                status, data = mail.fetch(i, "(RFC822)")
                for part in data:
                    if isinstance(part, tuple):
                        msg = email.message_from_bytes(part[1])
                        mail_from = msg.get("from", "Unknown")
                        mail_subject = msg.get("subject", "(No subject)")
                        body = self._extract_body(msg)
                        self.signals.email_ready.emit(mail_from, mail_subject, body)

            mail.logout()
            self.signals.loading_done.emit()

        except FileNotFoundError:
            self.signals.error.emit("Not logged in. Please run login.py first.")
        except Exception as ex:
            self.signals.error.emit(str(ex))

    def _extract_body(self, msg):
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    try:
                        return part.get_payload(decode=True).decode("utf-8", errors="replace")
                    except Exception:
                        return part.get_payload()
        else:
            try:
                return msg.get_payload(decode=True).decode("utf-8", errors="replace")
            except Exception:
                return msg.get_payload()
        return ""

    def _add_email_card(self, mail_from, subject, body):
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background: #fff;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                padding: 4px;
            }
            QFrame:hover { border: 1px solid #4a90d9; }
        """)
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(4)
        card_layout.setContentsMargins(12, 10, 12, 10)

        top_row = QHBoxLayout()
        from_label = QLabel(mail_from)
        from_label.setFont(QFont("Segoe UI", 11, QFont.Bold))
        from_label.setStyleSheet("color: #333;")
        from_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        top_row.addWidget(from_label)

        danger_btn = QPushButton("⚑ Mark Dangerous")
        danger_btn.setObjectName("dangerBtn")
        danger_btn.setFixedWidth(130)
        danger_btn.setCursor(Qt.PointingHandCursor)
        captured_from = mail_from
        danger_btn.clicked.connect(lambda: self._mark_dangerous(captured_from))
        top_row.addWidget(danger_btn)
        card_layout.addLayout(top_row)

        subject_label = QLabel(subject)
        subject_label.setStyleSheet("color: #555; font-size: 12px;")
        card_layout.addWidget(subject_label)

        preview = body.strip().replace("\n", " ")[:120]
        if len(body.strip()) > 120:
            preview += "…"
        preview_label = QLabel(preview)
        preview_label.setStyleSheet("color: #999; font-size: 11px;")
        preview_label.setWordWrap(True)
        card_layout.addWidget(preview_label)

        self.card_layout.insertWidget(self.card_layout.count() - 1, card)

    def _on_load_done(self):
        count = self.card_layout.count() - 1  
        self.status_label.setText(f"Showing {count} most recent email{'s' if count != 1 else ''}.")
        self.refresh_btn.setEnabled(True)

    def _on_error(self, msg):
        self.status_label.setText(f"Error: {msg}")
        self.status_label.setStyleSheet("color: #e53935; font-size: 12px;")
        self.refresh_btn.setEnabled(True)

    def _mark_dangerous(self, mail_from):
        with open("dangermails.txt", "a") as f:
            f.write(mail_from + "\n")
        QMessageBox.information(self, "Marked", f"Marked as dangerous:\n{mail_from}")



class ComposeTab(QWidget):
    def __init__(self):
        super().__init__()
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        title = QLabel("Compose")
        title.setObjectName("sectionTitle")
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(8)
        self.to_input = QLineEdit()
        self.to_input.setPlaceholderText("recipient@example.com")
        self.cc_input = QLineEdit()
        self.cc_input.setPlaceholderText("optional")
        self.bcc_input = QLineEdit()
        self.bcc_input.setPlaceholderText("optional")
        self.subject_input = QLineEdit()
        self.subject_input.setPlaceholderText("Subject")
        form.addRow("To:", self.to_input)
        form.addRow("Cc:", self.cc_input)
        form.addRow("Bcc:", self.bcc_input)
        form.addRow("Subject:", self.subject_input)
        layout.addLayout(form)

        body_label = QLabel("Message:")
        body_label.setStyleSheet("color: #555;")
        layout.addWidget(body_label)

        self.body_input = QPlainTextEdit()
        self.body_input.setPlaceholderText("Write your message here…")
        self.body_input.setMinimumHeight(200)
        layout.addWidget(self.body_input)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self.send_btn = QPushButton("✉ Send")
        self.send_btn.setFixedWidth(120)
        self.send_btn.setCursor(Qt.PointingHandCursor)
        self.send_btn.clicked.connect(self._send)
        btn_row.addWidget(self.send_btn)
        layout.addLayout(btn_row)

        self.status = QLabel("")
        self.status.setAlignment(Qt.AlignRight)
        self.status.setStyleSheet("font-size: 12px;")
        layout.addWidget(self.status)

    def _send(self):
        to = self.to_input.text().strip()
        cc = self.cc_input.text().strip()
        bcc = self.bcc_input.text().strip()
        subject = self.subject_input.text().strip()
        body = self.body_input.toPlainText().strip()

        if not to:
            QMessageBox.warning(self, "Missing Recipient", "Please enter a recipient in the To field.")
            return
        if not body:
            QMessageBox.warning(self, "Empty Message", "Please write a message before sending.")
            return

        self.send_btn.setText("Sending…")
        self.send_btn.setEnabled(False)
        QApplication.processEvents()

        try:
            newmail.send_email(to, cc, bcc, subject, body)
            self.status.setText("✓ Email sent successfully!")
            self.status.setStyleSheet("color: #43a047; font-size: 12px;")
            self._clear_form()
        except Exception as ex:
            self.status.setText(f"✗ Failed: {ex}")
            self.status.setStyleSheet("color: #e53935; font-size: 12px;")
        finally:
            self.send_btn.setText("✉ Send")
            self.send_btn.setEnabled(True)

    def _clear_form(self):
        self.to_input.clear()
        self.cc_input.clear()
        self.bcc_input.clear()
        self.subject_input.clear()
        self.body_input.clear()


class NotesTab(QWidget):
    NOTES_FILE = "notes.txt"

    def __init__(self):
        super().__init__()
        self._build_ui()
        self._load_notes()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        title = QLabel("Personal Notes")
        title.setObjectName("sectionTitle")
        layout.addWidget(title)

        hint = QLabel("Jot down anything — notes are saved automatically.")
        hint.setStyleSheet("color: #888; font-size: 11px;")
        layout.addWidget(hint)

        self.notes_area = QPlainTextEdit()
        self.notes_area.setPlaceholderText("Start typing your notes here…")
        layout.addWidget(self.notes_area)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        save_btn = QPushButton("💾 Save Notes")
        save_btn.setFixedWidth(130)
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.clicked.connect(self._save_notes)
        btn_row.addWidget(save_btn)
        layout.addLayout(btn_row)

        self.save_status = QLabel("")
        self.save_status.setAlignment(Qt.AlignRight)
        self.save_status.setStyleSheet("font-size: 12px; color: #43a047;")
        layout.addWidget(self.save_status)

    def _load_notes(self):
        try:
            with open(self.NOTES_FILE, "r") as f:
                self.notes_area.setPlainText(f.read())
        except FileNotFoundError:
            pass

    def _save_notes(self):
        with open(self.NOTES_FILE, "w") as f:
            f.write(self.notes_area.toPlainText())
        self.save_status.setText("✓ Saved!")



class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Oakmail")
        self.setMinimumSize(960, 700)
        self.setStyleSheet(STYLE)

        tabs = QTabWidget()
        tabs.addTab(InboxTab(), "📥  Inbox")
        tabs.addTab(ComposeTab(), "✉  Compose")
        tabs.addTab(NotesTab(), "📝  Notes")

        self.setCentralWidget(tabs)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
