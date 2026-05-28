import json
import os
import re
import secrets
from datetime import datetime

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QDialog, QFormLayout, QLineEdit, QDateEdit,
    QDialogButtonBox, QMessageBox, QStatusBar, QComboBox, QFrame,
    QScrollArea, QFileDialog, QInputDialog, QGraphicsDropShadowEffect,
    QSizePolicy,
)
from PySide6.QtCore import Qt, QDate, QTimer
from PySide6.QtGui import QFont, QColor
from fpdf import FPDF

from tools.generar_licencia import generar, SECRETS, save_secrets

DATA_FILE = "licencias.json"

STYLESHEET = """
QMainWindow {
    background-color: #f5f6fa;
}
QWidget#headerBanner {
    background-color: #1a252f;
    border-radius: 10px;
    padding: 20px;
}
QLabel#welcomeTitle {
    color: #ffffff;
    font-size: 22px;
    font-weight: bold;
}
QLabel#welcomeSub {
    color: #bdc3c7;
    font-size: 13px;
}
QWidget#splashBanner {
    background-color: #1a252f;
}
QLabel#splashIcon {
    color: #ffffff;
    font-size: 42px;
}
QLabel#splashTitle {
    color: #ffffff;
    font-size: 26px;
    font-weight: bold;
}
QLabel#splashVersion {
    color: #95a5a6;
    font-size: 12px;
}
QLabel#splashFooter {
    color: #95a5a6;
    font-size: 11px;
    background-color: #ecf0f1;
}
QPushButton {
    background-color: #3498db;
    color: #ffffff;
    font-size: 14px;
    font-weight: bold;
    padding: 10px 28px;
    border: none;
    border-radius: 8px;
    min-height: 20px;
}
QPushButton:hover {
    background-color: #2980b9;
}
QPushButton:pressed {
    background-color: #2471a3;
}
QStatusBar {
    background-color: #ecf0f1;
    color: #7f8c8d;
    font-size: 12px;
    border-top: 1px solid #dcdde1;
}
QLineEdit, QDateEdit {
    padding: 6px 10px;
    border: 1px solid #dcdde1;
    border-radius: 4px;
    font-size: 13px;
    background-color: #ffffff;
}
QLineEdit:focus, QDateEdit:focus {
    border-color: #3498db;
}
QDialog {
    background-color: #f5f6fa;
}
QDialog QLabel {
    font-size: 13px;
    color: #2c3e50;
}
QWidget#dialogHeader {
    background-color: #1a252f;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
}
"""


def _dialog_header(text):
    header = QWidget()
    header.setObjectName("dialogHeader")
    header.setFixedHeight(50)
    layout = QHBoxLayout(header)
    layout.setContentsMargins(20, 0, 20, 0)
    title = QLabel(text)
    title.setStyleSheet("color: #ffffff; font-size: 15px; font-weight: bold; border: none;")
    layout.addWidget(title)
    return header


class WelcomeDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Control de App")
        self.setModal(True)
        self.setFixedSize(480, 420)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # --- Splash banner ---
        banner = QWidget()
        banner.setObjectName("splashBanner")
        banner.setFixedHeight(180)
        banner_layout = QVBoxLayout(banner)
        banner_layout.setAlignment(Qt.AlignCenter)
        banner_layout.setSpacing(8)

        icon = QLabel("🔐")
        icon.setObjectName("splashIcon")
        icon.setAlignment(Qt.AlignCenter)
        banner_layout.addWidget(icon)

        app_name = QLabel("Control de App")
        app_name.setObjectName("splashTitle")
        app_name.setAlignment(Qt.AlignCenter)
        banner_layout.addWidget(app_name)

        version = QLabel("Versión 1.0.0")
        version.setObjectName("splashVersion")
        version.setAlignment(Qt.AlignCenter)
        banner_layout.addWidget(version)

        layout.addWidget(banner)

        # --- Body ---
        body = QWidget()
        body_layout = QVBoxLayout(body)
        body_layout.setAlignment(Qt.AlignCenter)
        body_layout.setSpacing(15)
        body_layout.setContentsMargins(50, 30, 50, 25)

        welcome = QLabel("Bienvenido al Sistema de\nGestión de Licencias")
        welcome.setAlignment(Qt.AlignCenter)
        font = welcome.font()
        font.setPointSize(18)
        font.setBold(True)
        welcome.setFont(font)
        welcome.setStyleSheet("color: #2c3e50;")
        body_layout.addWidget(welcome)

        desc = QLabel("Gestión y generación de licencias de software")
        desc.setAlignment(Qt.AlignCenter)
        desc.setStyleSheet("color: #7f8c8d; font-size: 13px;")
        body_layout.addWidget(desc)

        body_layout.addSpacing(15)

        btn = QPushButton("Iniciar Sesión")
        btn.setFixedWidth(220)
        btn.setFixedHeight(42)
        btn.clicked.connect(self.accept)
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(btn)
        btn_layout.addStretch()
        body_layout.addLayout(btn_layout)

        layout.addWidget(body)

        # --- Footer ---
        footer = QLabel("© 2026 Control de App — Todos los derechos reservados")
        footer.setObjectName("splashFooter")
        footer.setAlignment(Qt.AlignCenter)
        footer.setFixedHeight(35)
        layout.addWidget(footer)


class NewLicenseDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Generar Nueva Licencia")
        self.setModal(True)
        self.resize(450, 280)

        layout = QVBoxLayout(self)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)

        layout.addWidget(_dialog_header("Generar Nueva Licencia"))

        form = QWidget()
        form_layout = QFormLayout(form)
        form_layout.setSpacing(12)
        form_layout.setContentsMargins(24, 20, 24, 20)

        self.proyecto_combo = QComboBox()
        self.proyecto_combo.addItems(list(SECRETS.keys()))
        self.cliente_edit = QLineEdit()
        self.cliente_edit.setPlaceholderText("Ej: Luis")
        self.expire_edit = QDateEdit()
        self.expire_edit.setCalendarPopup(True)
        self.expire_edit.setDate(QDate.currentDate().addYears(1))
        self.expire_edit.setDisplayFormat("yyyy-MM-dd")

        self.machine_id = secrets.token_hex(8)

        form_layout.addRow("Proyecto:", self.proyecto_combo)
        form_layout.addRow("Cliente:", self.cliente_edit)
        form_layout.addRow("Expiración:", self.expire_edit)

        layout.addWidget(form)

        # --- Rename link + buttons row ---
        bottom = QHBoxLayout()
        bottom.setContentsMargins(24, 0, 24, 16)
        bottom.setSpacing(12)

        rename_lbl = QLabel('<a href="#" style="color: #3498db; text-decoration: none;">✏️ Renombrar proyecto</a>')
        rename_lbl.setTextFormat(Qt.RichText)
        rename_lbl.setTextInteractionFlags(Qt.LinksAccessibleByMouse)
        rename_lbl.setCursor(Qt.PointingHandCursor)
        rename_lbl.linkActivated.connect(self._renombrar_proyecto)
        bottom.addWidget(rename_lbl)

        bottom.addStretch()

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.validate_and_accept)
        buttons.rejected.connect(self.reject)
        bottom.addWidget(buttons)

        layout.addLayout(bottom)

    def _renombrar_proyecto(self):
        old = self.proyecto_combo.currentText()
        new, ok = QInputDialog.getText(self, "Renombrar Proyecto",
                                       "Nuevo nombre:", text=old)
        if not ok or not new.strip():
            return
        new = new.strip()
        if new == old:
            return
        if new in SECRETS:
            QMessageBox.warning(self, "Error", "Ya existe un proyecto con ese nombre.")
            return
        SECRETS[new] = SECRETS.pop(old)
        save_secrets(SECRETS)
        self.proyecto_combo.setItemText(self.proyecto_combo.currentIndex(), new)
        mw = self.parent()
        for lic in mw.licencias:
            if lic["proyecto"] == old:
                lic["proyecto"] = new
        mw.save_data()
        mw.refresh_cards()
        QMessageBox.information(self, "Renombrado",
                                f"Proyecto renombrado a «{new}».")

    def validate_and_accept(self):
        if not self.cliente_edit.text().strip():
            QMessageBox.warning(self, "Error", "El campo Cliente es obligatorio.")
            return
        self.accept()

    def get_data(self):
        return {
            "proyecto": self.proyecto_combo.currentText(),
            "cliente": self.cliente_edit.text().strip(),
            "machine_id": self.machine_id,
            "expire": self.expire_edit.date().toString("yyyy-MM-dd"),
        }


class EditClientDialog(QDialog):
    def __init__(self, current_name, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Editar Cliente")
        self.setModal(True)
        self.resize(380, 160)

        layout = QVBoxLayout(self)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)

        layout.addWidget(_dialog_header("Editar Cliente"))

        form = QWidget()
        form_layout = QFormLayout(form)
        form_layout.setSpacing(12)
        form_layout.setContentsMargins(24, 20, 24, 20)

        self.name_edit = QLineEdit()
        self.name_edit.setText(current_name)
        form_layout.addRow("Cliente:", self.name_edit)

        layout.addWidget(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self._accept)
        buttons.rejected.connect(self.reject)
        btn_wrap = QHBoxLayout()
        btn_wrap.setContentsMargins(24, 0, 24, 16)
        btn_wrap.addStretch()
        btn_wrap.addWidget(buttons)
        layout.addLayout(btn_wrap)

    def _accept(self):
        if not self.name_edit.text().strip():
            QMessageBox.warning(self, "Error", "El nombre del cliente es obligatorio.")
            return
        self.accept()

    def get_name(self):
        return self.name_edit.text().strip()


class RenewDialog(QDialog):
    def __init__(self, entry, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Renovar Licencia")
        self.setModal(True)
        self.resize(420, 220)

        layout = QVBoxLayout(self)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)

        layout.addWidget(_dialog_header("Renovar Licencia"))

        form = QWidget()
        form_layout = QFormLayout(form)
        form_layout.setSpacing(12)
        form_layout.setContentsMargins(24, 20, 24, 20)

        proyecto_lbl = QLabel(entry.get("proyecto", ""))
        proyecto_lbl.setStyleSheet("font-weight: bold; font-size: 13px;")
        cliente_lbl = QLabel(entry.get("cliente", ""))
        cliente_lbl.setStyleSheet("font-weight: bold; font-size: 13px;")

        self.expire_edit = QDateEdit()
        self.expire_edit.setCalendarPopup(True)
        self.expire_edit.setDate(QDate.currentDate().addYears(1))
        self.expire_edit.setDisplayFormat("yyyy-MM-dd")

        form_layout.addRow("Proyecto:", proyecto_lbl)
        form_layout.addRow("Cliente:", cliente_lbl)
        form_layout.addRow("Nueva expiración:", self.expire_edit)

        layout.addWidget(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        btn_wrap = QHBoxLayout()
        btn_wrap.setContentsMargins(24, 0, 24, 16)
        btn_wrap.addStretch()
        btn_wrap.addWidget(buttons)
        layout.addLayout(btn_wrap)

    def get_expire(self):
        return self.expire_edit.date().toString("yyyy-MM-dd")


PROJECT_COLORS = ["#3498db", "#e74c3c", "#2ecc71", "#f39c12", "#9b59b6",
                   "#1abc9c", "#e67e22", "#34495e", "#e84393", "#00b894"]


def _project_color(proyecto):
    return PROJECT_COLORS[abs(hash(proyecto)) % len(PROJECT_COLORS)]


class LicenseCard(QFrame):
    CARD_STYLE = """
        QFrame#cardValid {
            background-color: #ffffff;
            border: 1px solid #dcdde1;
            border-radius: 8px;
        }
        QFrame#cardExpired {
            background-color: #fdf0ef;
            border: 1px solid #e74c3c;
            border-radius: 8px;
        }
    """

    def __init__(self, entry, main_window, parent=None):
        super().__init__(parent)
        self.entry = entry
        self.main_window = main_window

        expire = entry.get("expire", "")
        today = datetime.now().strftime("%Y-%m-%d")
        self.is_expired = expire < today

        self.setObjectName("cardExpired" if self.is_expired else "cardValid")
        self.setStyleSheet(self.CARD_STYLE + self.styleSheet())
        self.setFixedSize(340, 230)

        self.shadow = QGraphicsDropShadowEffect()
        self.shadow.setBlurRadius(12)
        self.shadow.setOffset(0, 2)
        self.shadow.setColor(QColor(0, 0, 0, 30))
        self.setGraphicsEffect(self.shadow)

        proj_color = _project_color(entry.get("proyecto", ""))

        outer = QHBoxLayout(self)
        outer.setSpacing(0)
        outer.setContentsMargins(0, 0, 0, 0)

        color_bar = QFrame()
        color_bar.setFixedWidth(4)
        color_bar.setStyleSheet(
            f"background-color: {proj_color}; border-radius: 2px; "
            f"margin: 6px 0;"
        )
        outer.addWidget(color_bar)

        content = QWidget()
        content.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(content)
        layout.setSpacing(5)
        layout.setContentsMargins(10, 10, 10, 10)

        # --- Header: icon + name + proyect ---
        header = QHBoxLayout()
        header.setSpacing(8)

        icon = QLabel("🔐")
        icon.setStyleSheet("font-size: 18px;")
        header.addWidget(icon)

        name = QLabel(entry.get("cliente", ""))
        name.setStyleSheet("font-size: 15px; font-weight: bold; color: #2c3e50;")
        header.addWidget(name)
        header.addStretch()

        proj = QLabel(entry.get("proyecto", ""))
        proj.setStyleSheet(f"font-size: 11px; color: {proj_color}; padding-top: 2px; font-weight: bold;")
        header.addWidget(proj)

        layout.addLayout(header)

        # --- Separator ---
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet("color: #ecf0f1;")
        layout.addWidget(sep)

        # --- Dates + status ---
        creado_raw = entry.get("creado", "")
        creado = creado_raw.split(" ")[0] if creado_raw else "—"

        dates_widget = QWidget()
        dates_widget.setStyleSheet("background: transparent;")
        dates_inner = QVBoxLayout(dates_widget)
        dates_inner.setSpacing(1)
        dates_inner.setContentsMargins(0, 0, 0, 0)

        creado_lbl = QLabel(f"📅 Creado: {creado}")
        creado_lbl.setStyleSheet("font-size: 12px; color: #7f8c8d;")
        dates_inner.addWidget(creado_lbl)

        vence_row = QHBoxLayout()
        vence_row.setSpacing(0)
        vence_lbl = QLabel(f"⏳ Vence: {expire}")
        vence_lbl.setStyleSheet("font-size: 12px; color: #7f8c8d;")
        vence_row.addWidget(vence_lbl)
        vence_row.addStretch()

        if self.is_expired:
            badge = QLabel("  ⚠ Vencida  ")
            badge.setStyleSheet(
                "background-color: #fdf0ef; color: #e74c3c; font-size: 11px; "
                "font-weight: bold; padding: 2px 10px; border-radius: 10px;"
            )
        else:
            badge = QLabel("  ✅ Vigente  ")
            badge.setStyleSheet(
                "background-color: #eafaf1; color: #27ae60; font-size: 11px; "
                "font-weight: bold; padding: 2px 10px; border-radius: 10px;"
            )
        vence_row.addWidget(badge)
        dates_inner.addLayout(vence_row)

        layout.addWidget(dates_widget)

        # --- License key + copy ---
        lic_row = QHBoxLayout()
        lic_key = entry.get("licencia", "")
        lic_trunc = lic_key[:22] + "…" if len(lic_key) > 22 else lic_key

        self.lic_btn = QPushButton(f"🔑 {lic_trunc}")
        self.lic_btn.setFont(QFont("Courier New", 11))
        self.lic_btn.setCursor(Qt.PointingHandCursor)
        self.lic_btn.setToolTip(lic_key)
        self.lic_btn.setStyleSheet(
            "QPushButton { background: transparent; border: none; "
            "color: #7f8c8d; text-align: left; padding: 0; } "
            "QPushButton:hover { color: #2c3e50; }"
        )
        self.lic_btn.clicked.connect(self._show_lic_popup)
        lic_row.addWidget(self.lic_btn)

        lic_row.addStretch()

        layout.addLayout(lic_row)

        # --- Separator ---
        sep2 = QFrame()
        sep2.setFrameShape(QFrame.HLine)
        sep2.setStyleSheet("color: #ecf0f1;")
        layout.addWidget(sep2)

        # --- Action buttons ---
        actions = QHBoxLayout()
        actions.setSpacing(6)

        edit_btn = QPushButton("✏ Editar")
        edit_btn.setStyleSheet(self._btn_style("#3498db"))
        edit_btn.clicked.connect(lambda: main_window.on_edit_card(entry))
        actions.addWidget(edit_btn)

        renew_btn = QPushButton("🔄")
        renew_btn.setToolTip("Renovar")
        renew_btn.setFixedWidth(38)
        renew_btn.setStyleSheet(self._btn_style("#f39c12"))
        renew_btn.clicked.connect(lambda: main_window.on_renew_card(entry))
        actions.addWidget(renew_btn)

        delete_btn = QPushButton("🗑")
        delete_btn.setFixedWidth(38)
        delete_btn.setStyleSheet(self._btn_style("#e74c3c"))
        delete_btn.clicked.connect(lambda: main_window.on_delete_card(entry))
        actions.addWidget(delete_btn)

        layout.addLayout(actions)

        outer.addWidget(content)

    def _btn_style(self, color):
        return (
            f"QPushButton {{ background-color: {color}; color: #ffffff; "
            f"font-size: 12px; font-weight: bold; padding: 6px 10px; "
            f"border: none; border-radius: 5px; }} "
            f"QPushButton:hover {{ background-color: {self._darken(color)}; }}"
        )

    @staticmethod
    def _darken(hex_color):
        c = QColor(hex_color)
        c = c.darker(115)
        return c.name()

    def enterEvent(self, event):
        self.shadow.setBlurRadius(18)
        self.shadow.setOffset(0, 4)
        self.shadow.setColor(QColor(0, 0, 0, 45))
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.shadow.setBlurRadius(12)
        self.shadow.setOffset(0, 2)
        self.shadow.setColor(QColor(0, 0, 0, 30))
        super().leaveEvent(event)

    def _copy_license(self):
        key = self.entry.get("licencia", "")
        if key:
            QApplication.clipboard().setText(key)
            if self.main_window:
                self.main_window.status_label.setText("Licencia copiada al portapapeles")
                QTimer.singleShot(3000, self.main_window._update_status)

    def _show_lic_popup(self):
        dialog = QDialog(self.main_window)
        dialog.setWindowTitle("Acciones")
        dialog.setModal(True)
        dialog.setFixedSize(280, 200)

        layout = QVBoxLayout(dialog)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)

        layout.addWidget(_dialog_header("Acciones"))

        body = QWidget()
        body_layout = QVBoxLayout(body)
        body_layout.setSpacing(10)
        body_layout.setContentsMargins(20, 16, 20, 16)

        copy_btn = QPushButton("📋 Copiar licencia")
        copy_btn.setStyleSheet(
            "QPushButton { background-color: #3498db; color: #fff; "
            "font-size: 13px; font-weight: bold; padding: 10px; "
            "border: none; border-radius: 6px; } "
            "QPushButton:hover { background-color: #2980b9; }"
        )
        copy_btn.setCursor(Qt.PointingHandCursor)
        copy_btn.clicked.connect(lambda: (dialog.accept(), self._copy_license()))
        body_layout.addWidget(copy_btn)

        pdf_btn = QPushButton("📄 Exportar PDF")
        pdf_btn.setStyleSheet(
            "QPushButton { background-color: #27ae60; color: #fff; "
            "font-size: 13px; font-weight: bold; padding: 10px; "
            "border: none; border-radius: 6px; } "
            "QPushButton:hover { background-color: #219a52; }"
        )
        pdf_btn.setCursor(Qt.PointingHandCursor)
        pdf_btn.clicked.connect(lambda: (dialog.accept(), self._export_pdf()))
        body_layout.addWidget(pdf_btn)

        cancel_btn = QPushButton("Cancelar")
        cancel_btn.setStyleSheet(
            "QPushButton { background-color: #ecf0f1; color: #2c3e50; "
            "font-size: 12px; padding: 8px; "
            "border: none; border-radius: 6px; } "
            "QPushButton:hover { background-color: #d5dbdb; }"
        )
        cancel_btn.setCursor(Qt.PointingHandCursor)
        cancel_btn.clicked.connect(dialog.reject)
        body_layout.addWidget(cancel_btn)

        layout.addWidget(body)
        dialog.exec()

    def _export_pdf(self):
        entry = self.entry
        cliente = entry.get("cliente", "—")
        proyecto = entry.get("proyecto", "—")
        creado = entry.get("creado", "—").split(" ")[0]
        expire = entry.get("expire", "—")
        licencia = entry.get("licencia", "—")

        key_groups = re.findall(r".{4}", licencia)
        licencia_formatted = "  ".join(key_groups) if key_groups else licencia

        file_path, _ = QFileDialog.getSaveFileName(
            self, "Guardar PDF", f"licencia_{cliente}.pdf",
            "PDF (*.pdf)"
        )
        if not file_path:
            return

        pdf = FPDF(orientation="P", unit="mm", format="A4")
        pdf.add_page()

        page_w = pdf.w - 20  # 190mm
        m = 10
        y = m

        # --- Page border ---
        pdf.set_draw_color(200, 200, 200)
        pdf.rect(m, m, page_w, pdf.h - m * 2, style="D")

        # --- Header bar ---
        pdf.set_fill_color(44, 62, 80)
        pdf.rect(m, m, page_w, 18, style="F")
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 15)
        pdf.set_xy(m, m + 3)
        pdf.cell(page_w, 12, "LICENCIA DE SOFTWARE", align="C")

        y = m + 28

        # --- Data section ---
        pdf.set_text_color(44, 62, 80)
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_xy(m + 3, y)
        pdf.cell(page_w - 6, 8, "DATOS DE LA LICENCIA")
        y += 12

        fields = [
            ("Cliente", cliente, False),
            ("Proyecto", proyecto, False),
            ("Fecha de creación", creado, False),
            ("Fecha de vencimiento", expire, True),
        ]
        for i, (label, value, expired) in enumerate(fields):
            if i % 2 == 0:
                pdf.set_fill_color(245, 246, 250)
                pdf.rect(m + 3, y, page_w - 6, 8, style="F")
            pdf.set_text_color(127, 140, 141)
            pdf.set_font("Helvetica", "", 9)
            pdf.set_xy(m + 5, y + 0.5)
            pdf.cell(50, 7, label.upper())
            if expired:
                pdf.set_text_color(231, 76, 60)
            else:
                pdf.set_text_color(44, 62, 80)
            pdf.set_font("Helvetica", "B", 10)
            pdf.set_xy(m + 58, y + 0.5)
            pdf.cell(page_w - 66, 7, value)
            y += 8

        y += 5

        # --- Separator ---
        pdf.set_draw_color(189, 195, 199)
        pdf.line(m + 3, y, m + page_w - 3, y)
        y += 8

        # --- License key box ---
        pdf.set_fill_color(252, 252, 252)
        pdf.set_draw_color(200, 200, 200)
        pdf.rect(m + 3, y, page_w - 6, 20, style="DF")

        pdf.set_text_color(44, 62, 80)
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_xy(m + 6, y + 1)
        pdf.cell(page_w - 12, 7, "CLAVE DE LICENCIA")

        pdf.set_font("Courier", "", 12)
        pdf.set_text_color(231, 76, 60)
        pdf.set_xy(m + 6, y + 9)
        pdf.cell(page_w - 12, 8, licencia_formatted)

        y += 28

        # --- Separator ---
        pdf.set_draw_color(189, 195, 199)
        pdf.line(m + 3, y, m + page_w - 3, y)
        y += 8

        # --- Terms section ---
        pdf.set_text_color(44, 62, 80)
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_xy(m + 3, y)
        pdf.cell(page_w - 6, 8, "TÉRMINOS Y CONDICIONES")
        y += 11

        pdf.set_text_color(127, 140, 141)
        pdf.set_font("Helvetica", "", 9)
        terms = [
            "Esta licencia es de uso personal e intransferible.",
            "No debe compartir esta clave con terceros.",
            "El uso está sujeto a los términos y condiciones del software.",
            "Cualquier uso no autorizado será motivo de revocación.",
            "Esta licencia tiene una fecha de vencimiento definida.",
        ]
        for t in terms:
            pdf.set_xy(m + 6, y)
            pdf.cell(page_w - 9, 6, f"—  {t}")
            y += 7

        y += 6

        # --- Footer ---
        if pdf.h - y > 15:
            pdf.set_draw_color(200, 200, 200)
            pdf.line(m + 3, y, m + page_w - 3, y)
            y += 4
            pdf.set_text_color(189, 195, 199)
            pdf.set_font("Helvetica", "", 7)
            pdf.set_xy(m + 3, y)
            pdf.cell(page_w - 6, 8,
                     f"Documento generado el {datetime.now().strftime('%Y-%m-%d')} "
                     "— Control de App",
                     align="C")

        pdf.output(file_path)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Control de App")
        self.resize(950, 600)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # --- Header banner ---
        header = QWidget()
        header.setObjectName("headerBanner")
        header.setFixedHeight(130)
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(20, 10, 20, 8)
        header_layout.setSpacing(2)

        icon_title = QHBoxLayout()
        icon_title.setAlignment(Qt.AlignCenter)
        icon_title.setSpacing(10)

        icon_lbl = QLabel("🔐")
        icon_lbl.setStyleSheet("font-size: 24px;")
        icon_title.addWidget(icon_lbl)

        title = QLabel("Control de App")
        title.setObjectName("welcomeTitle")
        icon_title.addWidget(title)

        header_layout.addLayout(icon_title)

        subtitle = QLabel("Sistema de gestión de licencias")
        subtitle.setObjectName("welcomeSub")
        subtitle.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(subtitle)

        accent = QFrame()
        accent.setFixedHeight(3)
        accent.setFixedWidth(60)
        accent.setStyleSheet("background-color: #3498db; border-radius: 2px;")
        accent_layout = QHBoxLayout()
        accent_layout.addStretch()
        accent_layout.addWidget(accent)
        accent_layout.addStretch()
        header_layout.addLayout(accent_layout)

        self.stats_lbl = QLabel()
        self.stats_lbl.setAlignment(Qt.AlignCenter)
        self.stats_lbl.setStyleSheet("font-size: 14px; color: #ecf0f1; padding-top: 2px; font-weight: bold;")
        header_layout.addWidget(self.stats_lbl)

        layout.addWidget(header)

        # --- Search bar ---
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍  Buscar por cliente…")
        self.search_input.setStyleSheet(
            "QLineEdit { padding: 8px 14px; border: 1px solid #dcdde1; "
            "border-radius: 8px; font-size: 13px; background-color: #ffffff; } "
            "QLineEdit:focus { border-color: #3498db; }"
        )
        self.search_input.textChanged.connect(self._filter_cards)
        self.search_input.setClearButtonEnabled(True)
        layout.addWidget(self.search_input)

        # --- Scroll area with cards ---
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        self.scroll.setStyleSheet("QScrollArea { background-color: transparent; }")

        self.card_container = QWidget()
        self.card_container.setStyleSheet("background-color: transparent;")
        self.card_rows = QVBoxLayout(self.card_container)
        self.card_rows.setSpacing(12)
        self.card_rows.setContentsMargins(0, 0, 0, 0)
        self.card_rows.addStretch()

        self.scroll.setWidget(self.card_container)
        layout.addWidget(self.scroll)

        # --- Action buttons row ---
        action_row = QHBoxLayout()
        action_row.addStretch()
        gen_btn = QPushButton("+  Generar Nueva Licencia")
        gen_btn.setStyleSheet(
            "QPushButton { background-color: #2ecc71; color: #ffffff; "
            "font-size: 15px; font-weight: bold; padding: 12px 32px; "
            "border: none; border-radius: 8px; } "
            "QPushButton:hover { background-color: #27ae60; } "
            "QPushButton:pressed { background-color: #219a52; }"
        )
        gen_btn.setCursor(Qt.PointingHandCursor)
        gen_btn.clicked.connect(self.on_generate)
        action_row.addWidget(gen_btn)
        layout.addLayout(action_row)

        # --- Status bar ---
        self.status_bar = QStatusBar()
        self.status_label = QLabel()
        self.status_bar.addPermanentWidget(self.status_label)
        self.setStatusBar(self.status_bar)

        self.licencias = []
        self.load_data()

    # ----- Data -----
    def load_data(self):
        if not os.path.exists(DATA_FILE):
            return
        try:
            with open(DATA_FILE, "r") as f:
                self.licencias = json.load(f)
        except (json.JSONDecodeError, IOError):
            self.licencias = []
        self.refresh_cards()

        expired = [
            lic for lic in self.licencias
            if lic.get("expire", "") < datetime.now().strftime("%Y-%m-%d")
        ]
        if expired:
            names = ", ".join(lic["cliente"] for lic in expired)
            QMessageBox.warning(
                self, "Licencias vencidas",
                f"Hay {len(expired)} licencia(s) vencida(s):\n{names}",
            )

    def refresh_cards(self):
        while self.card_rows.count():
            item = self.card_rows.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()
            elif item.layout():
                while item.layout().count():
                    child = item.layout().takeAt(0)
                    w2 = child.widget()
                    if w2:
                        w2.deleteLater()

        if not self.licencias:
            placeholder = QWidget()
            pl = QVBoxLayout(placeholder)
            pl.setAlignment(Qt.AlignCenter)
            pl.setSpacing(12)

            icon = QLabel("🔐")
            icon.setStyleSheet("font-size: 56px;")
            icon.setAlignment(Qt.AlignCenter)
            pl.addWidget(icon)

            text = QLabel("No hay licencias aún")
            text.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")
            text.setAlignment(Qt.AlignCenter)
            pl.addWidget(text)

            sub = QLabel("Generá tu primera licencia para comenzar")
            sub.setStyleSheet("font-size: 13px; color: #95a5a6;")
            sub.setAlignment(Qt.AlignCenter)
            pl.addWidget(sub)

            pl.addSpacing(8)

            btn = QPushButton("+  Generar Nueva Licencia")
            btn.setStyleSheet(
                "QPushButton { background-color: #3498db; color: #fff; "
                "font-size: 14px; font-weight: bold; padding: 12px 32px; "
                "border: none; border-radius: 8px; } "
                "QPushButton:hover { background-color: #2980b9; }"
            )
            btn.setFixedWidth(280)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(self.on_generate)
            btn_layout = QHBoxLayout()
            btn_layout.addStretch()
            btn_layout.addWidget(btn)
            btn_layout.addStretch()
            pl.addLayout(btn_layout)

            self.card_rows.addWidget(placeholder, alignment=Qt.AlignCenter)
            self._update_status()
            return

        for idx, lic in enumerate(self.licencias):
            self._add_card(lic, idx)
        self.card_rows.addStretch()
        self._update_status()

    def _filter_cards(self, text):
        for card in self.card_container.findChildren(LicenseCard):
            client = card.entry.get("cliente", "").lower()
            proyecto = card.entry.get("proyecto", "").lower()
            card.setVisible(text.lower() in client or text.lower() in proyecto)

    def save_data(self):
        with open(DATA_FILE, "w") as f:
            json.dump(self.licencias, f, indent=2, ensure_ascii=False)

    def _update_status(self):
        count = len(self.licencias)
        expired = sum(1 for lic in self.licencias
                      if lic.get("expire", "") < datetime.now().strftime("%Y-%m-%d"))
        active = count - expired

        self.stats_lbl.setText(
            f"📊 {count} total  ·  ✅ {active} vigente(s)  ·  ⚠ {expired} vencida(s)"
            if count else "📊 Sin licencias"
        )

        if expired:
            self.status_label.setText(f"Total: {count}  |  ⚠ {expired} vencida(s)")
            self.status_bar.setStyleSheet(
                "QStatusBar { background-color: #fdf0ef; color: #e74c3c; "
                "font-size: 12px; border-top: 1px solid #e74c3c; }"
            )
        else:
            self.status_label.setText(f"Total de licencias: {count}")
            self.status_bar.setStyleSheet(
                "QStatusBar { background-color: #ecf0f1; color: #7f8c8d; "
                "font-size: 12px; border-top: 1px solid #dcdde1; }"
            )

    def _add_card(self, entry, idx):
        card = LicenseCard(entry, self)
        row_idx = idx // 3
        col_idx = idx % 3

        while self.card_rows.count() - 1 <= row_idx:
            row_layout = QHBoxLayout()
            row_layout.setSpacing(12)
            self.card_rows.insertLayout(self.card_rows.count() - 1, row_layout)

        row_item = self.card_rows.itemAt(row_idx)
        if row_item and row_item.layout():
            row_layout = row_item.layout()
            if col_idx == 0 and row_layout.count() == 0:
                row_layout.addStretch()
                row_layout.insertWidget(0, card)
            else:
                row_layout.insertWidget(row_layout.count() - 1, card)

    # ----- Card actions -----
    def on_edit_card(self, entry):
        idx = self.licencias.index(entry)
        dialog = EditClientDialog(entry["cliente"], self)
        if dialog.exec() != QDialog.Accepted:
            return
        new_name = dialog.get_name()
        self.licencias[idx]["cliente"] = new_name
        self.save_data()
        self.refresh_cards()

    def on_renew_card(self, entry):
        idx = self.licencias.index(entry)
        dialog = RenewDialog(entry, self)
        if dialog.exec() != QDialog.Accepted:
            return
        new_expire = dialog.get_expire()
        secret = SECRETS[entry["proyecto"]]
        licencia_key = generar(new_expire, entry["machine_id"], secret)
        self.licencias[idx]["expire"] = new_expire
        self.licencias[idx]["licencia"] = licencia_key
        self.licencias[idx]["creado"] = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.save_data()
        self.refresh_cards()
        QMessageBox.information(
            self, "Renovada",
            f"Licencia renovada para {entry['cliente']}",
        )

    def on_delete_card(self, entry):
        reply = QMessageBox.question(
            self, "Confirmar",
            f"¿Eliminar licencia de {entry['cliente']}?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return
        idx = self.licencias.index(entry)
        self.licencias.pop(idx)
        self.save_data()
        self.refresh_cards()

    def on_generate(self):
        dialog = NewLicenseDialog(self)
        if dialog.exec() != QDialog.Accepted:
            return

        data = dialog.get_data()
        secret = SECRETS[data["proyecto"]]
        licencia_key = generar(data["expire"], data["machine_id"], secret)

        entry = {
            "proyecto": data["proyecto"],
            "cliente": data["cliente"],
            "machine_id": data["machine_id"],
            "expire": data["expire"],
            "licencia": licencia_key,
            "creado": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        self.licencias.append(entry)
        self.save_data()
        self.refresh_cards()

        QMessageBox.information(
            self,
            "Éxito",
            f"Licencia generada correctamente para {entry['cliente']}",
        )


def main():
    import sys

    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLESHEET)

    welcome = WelcomeDialog()
    if welcome.exec() != QDialog.Accepted:
        return

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
