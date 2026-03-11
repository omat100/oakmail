import sys
import smtplib
import PyQt5.QtWidgets as qtw
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QFormLayout,
    QLineEdit, QPushButton, QLabel, QRadioButton,
    QMessageBox, QGroupBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont


PROVIDER_SERVERS = {
    "Gmail": {
        "smtp": "smtp.gmail.com",
        "smtp_port": 587,
        "imap": "imap.gmail.com",
    },
    "Yahoo": {
        "smtp": "smtp.mail.yahoo.com",
        "smtp_port": 587,
        "imap": "imap.mail.yahoo.com",
    },
    "Outlook": {
        "smtp": "smtp.office365.com",
        "smtp_port": 587,
        "imap": "imap.outlook.com",
    },
}

STYLE = """
    QWidget {
        background-color: #f9f9f9;
        font-family: Segoe UI, Arial, sans-serif;
        font-size: 13px;
        color: #222;
    }
    QLineEdit {
        background: #fff;
        border: 1px solid #ccc;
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
        padding: 7px 16px;
        font-weight: bold;
    }
    QPushButton:hover {
        background-color: #357abd;
    }
    QPushButton:pressed {
        background-color: #2a6099;
    }
    QRadioButton {
        spacing: 6px;
    }
    QGroupBox {
        border: 1px solid #ddd;
        border-radius: 6px;
        margin-top: 10px;
        padding: 8px;
        font-weight: bold;
    }
    QGroupBox::title {
        subcontrol-origin: margin;
        left: 10px;
        color: #555;
    }
"""


class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Oakmail — Login")
        self.setFixedSize(320, 340)
        self.setStyleSheet(STYLE)
        self._build_ui()

    def _build_ui(self):
        outer = QVBoxLayout(self)
        outer.setSpacing(12)
        outer.setContentsMargins(20, 20, 20, 20)

        title = QLabel("Oakmail")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #4a90d9; margin-bottom: 4px;")
        outer.addWidget(title)

        subtitle = QLabel("Sign in to your email")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #888; font-size: 12px;")
        outer.addWidget(subtitle)

        form = QFormLayout()
        form.setSpacing(8)
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("you@example.com")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.Password)
        form.addRow("Email:", self.email_input)
        form.addRow("Password:", self.password_input)
        outer.addLayout(form)

        group = QGroupBox("Provider")
        group_layout = QVBoxLayout(group)
        group_layout.setSpacing(4)
        self.radio_gmail = QRadioButton("Gmail")
        self.radio_yahoo = QRadioButton("Yahoo")
        self.radio_outlook = QRadioButton("Outlook")
        self.radio_gmail.setChecked(True)  # default
        group_layout.addWidget(self.radio_gmail)
        group_layout.addWidget(self.radio_yahoo)
        group_layout.addWidget(self.radio_outlook)
        outer.addWidget(group)

        # Gmail note
        self.gmail_note = QLabel("💡 Gmail users: use an App Password\n(myaccount.google.com → Security → App Passwords)")
        self.gmail_note.setStyleSheet("color: #e67e00; font-size: 11px; background: #fff8e1; "
                                      "border: 1px solid #ffe082; border-radius: 4px; padding: 5px;")
        self.gmail_note.setWordWrap(True)
        outer.addWidget(self.gmail_note)

        # Toggle note visibility based on selection
        self.radio_gmail.toggled.connect(lambda checked: self.gmail_note.setVisible(checked))
        self.radio_yahoo.toggled.connect(lambda checked: self.gmail_note.setVisible(not checked and self.radio_gmail.isChecked()))
        self.radio_outlook.toggled.connect(lambda checked: self.gmail_note.setVisible(not checked and self.radio_gmail.isChecked()))

        # Submit
        self.submit_btn = QPushButton("Sign In")
        self.submit_btn.setCursor(Qt.PointingHandCursor)
        self.submit_btn.clicked.connect(self._on_submit)
        outer.addWidget(self.submit_btn)

    def _get_provider(self):
        if self.radio_yahoo.isChecked():
            return "Yahoo"
        elif self.radio_outlook.isChecked():
            return "Outlook"
        else:
            return "Gmail"

    def _on_submit(self):
        email = self.email_input.text().strip()
        password = self.password_input.text()
        provider = self._get_provider()

        if not email or not password:
            QMessageBox.warning(self, "Missing Info", "Please enter both email and password.")
            return

        servers = PROVIDER_SERVERS[provider]
        self.submit_btn.setText("Signing in…")
        self.submit_btn.setEnabled(False)
        QApplication.processEvents()

        try:
            server = smtplib.SMTP(servers["smtp"], servers["smtp_port"])
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(email, password)
            server.quit()

            # Save credentials + server info
            with open("info.txt", "w") as f:
                f.write(f"{email}\n{password}\n{servers['smtp']}\n{servers['smtp_port']}\n"
                        f"{servers['imap']}\n{provider}\n")

            self.close()

        except smtplib.SMTPAuthenticationError:
            self._reset_button()
            QMessageBox.critical(self, "Login Failed",
                                 "Authentication failed.\n\nGmail users: make sure you're using an App Password.")
        except Exception as ex:
            self._reset_button()
            QMessageBox.critical(self, "Connection Error", f"Could not connect:\n{ex}")

    def _reset_button(self):
        self.submit_btn.setText("Sign In")
        self.submit_btn.setEnabled(True)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = LoginWindow()
    win.show()
    sys.exit(app.exec_())
