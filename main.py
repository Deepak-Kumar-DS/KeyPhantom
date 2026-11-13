"""
=========================================================
                    KEYPHANTOM
              Forgotten Doesn't Mean Lost.
=========================================================

Developer: Deepak Kumar Sharma

Features:
    1. Overview Dashboard
    2. ZIP File Recovery
    3. Hash Analysis
    4. Password Analyzer
    5. Wordlist Manager
    6. Task Manager
    7. Hardware Information
    8. Plugin Center
    9. Settings

Security:
    - Local/offline password analysis
    - Authorized ZIP file recovery only
    - Background recovery processing
    - Cooperative cancellation
=========================================================
"""

import sys
import os
import threading
import platform
import traceback

from datetime import datetime

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QFrame,
    QStackedWidget,
    QLineEdit,
    QTextEdit,
    QFileDialog,
    QMessageBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QProgressBar,
    QScrollArea,
    QComboBox,
    QCheckBox,
    QSplitter,
    QSizePolicy,
    QGroupBox,
    QSpinBox,
)

from PySide6.QtCore import (
    Qt,
    QTimer,
    QThread,
    Signal,
)

from PySide6.QtGui import (
    QFont,
    QColor,
)

from config import (
    APP_NAME,
    APP_VERSION,
    APP_AUTHOR,
    APP_TAGLINE,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    THEME,
)

from security.password_analyzer import PasswordAnalyzer
from engines.wordlist_manager import WordlistManager
from engines.hash_analyzer import HashAnalyzer
from hardware.system_monitor import SystemMonitor
from hardware.hardware_info import HardwareInfo
from recovery.zip_recovery import ZIPRecovery


# =========================================================
#                    HELPER FUNCTIONS
# =========================================================

def safe_text(value, default="Unavailable"):
    """Convert a value into safe display text."""

    if value is None:
        return default

    return str(value)


def make_card(title, value, description=""):
    """Create a reusable dashboard card."""

    card = QFrame()
    card.setObjectName("stat_card")

    layout = QVBoxLayout(card)

    title_label = QLabel(title)
    title_label.setObjectName("stat_label")

    value_label = QLabel(str(value))
    value_label.setObjectName("stat_value")

    description_label = QLabel(description)
    description_label.setObjectName("description")
    description_label.setWordWrap(True)

    layout.addWidget(title_label)
    layout.addWidget(value_label)
    layout.addWidget(description_label)

    return card


# =========================================================
#              ZIP RECOVERY BACKGROUND WORKER
# =========================================================

class ZIPRecoveryWorker(QThread):

    recovery_finished = Signal(object)
    recovery_error = Signal(str)

    progress_updated = Signal(int, int, str)

    def __init__(self, zip_path, wordlist_path):

        super().__init__()

        self.zip_path = zip_path
        self.wordlist_path = wordlist_path

        self.cancel_event = threading.Event()

    def cancel(self):

        self.cancel_event.set()

    def is_cancelled(self):

        return self.cancel_event.is_set()

    def report_progress(
        self,
        attempts,
        total_candidates,
        current_candidate
    ):

        self.progress_updated.emit(
            attempts,
            total_candidates,
            current_candidate
        )

    def run(self):

        try:

            recovery = ZIPRecovery()

            result = recovery.recover_password(
                self.zip_path,
                self.wordlist_path,
                progress_callback=self.report_progress,
                cancel_check=self.is_cancelled
            )

            self.recovery_finished.emit(result)

        except Exception as error:

            self.recovery_error.emit(str(error))


# =========================================================
#                   MAIN APPLICATION
# =========================================================

class KeyPhantomWindow(QMainWindow):

    def __init__(self):

        super().__init__()

        self.setWindowTitle(
            f"{APP_NAME} | {APP_VERSION}"
        )

        self.resize(
            WINDOW_WIDTH,
            WINDOW_HEIGHT
        )

        self.setMinimumSize(1050, 700)

        # -----------------------------
        # Engine Initialization
        # -----------------------------

        self.analyzer = PasswordAnalyzer()

        self.wordlist_manager = WordlistManager()

        self.hash_analyzer = HashAnalyzer()

        self.system_monitor = SystemMonitor()

        self.hardware_info = HardwareInfo()

        # -----------------------------
        # Application State
        # -----------------------------

        self.navigation_buttons = []

        self.recovery_thread = None

        self.recovered_password = None

        self.hardware_scanned = False

        self._close_after_recovery = False

        self._allow_close = False

        # -----------------------------
        # Timers
        # -----------------------------

        self.task_monitor_timer = QTimer(self)

        self.task_monitor_timer.timeout.connect(
            self.refresh_task_manager
        )

        # -----------------------------
        # Initialize UI
        # -----------------------------

        self.init_ui()

        self.apply_styles()

    # =====================================================
    #                       MAIN UI
    # =====================================================

    def init_ui(self):

        central = QWidget()

        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)

        main_layout.setContentsMargins(0, 0, 0, 0)

        main_layout.setSpacing(0)

        # Sidebar

        self.sidebar = self.create_sidebar()

        main_layout.addWidget(self.sidebar)

        # Main Content

        content = QWidget()

        content_layout = QVBoxLayout(content)

        content_layout.setContentsMargins(
            28, 24, 28, 18
        )

        content_layout.setSpacing(18)

        self.header = self.create_header()

        content_layout.addWidget(self.header)

        self.pages = QStackedWidget()

        content_layout.addWidget(self.pages)

        # Footer

        footer = QLabel(
            f"Developed by {APP_AUTHOR}  |  "
            f"{APP_NAME} {APP_VERSION}"
        )

        footer.setObjectName("footer")

        footer.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        content_layout.addWidget(footer)

        main_layout.addWidget(content)

        self.create_pages()

        self.change_page(0)

    # =====================================================
    #                       SIDEBAR
    # =====================================================

    def create_sidebar(self):

        sidebar = QFrame()

        sidebar.setObjectName("sidebar")

        sidebar.setFixedWidth(225)

        layout = QVBoxLayout(sidebar)

        layout.setContentsMargins(
            15, 25, 15, 20
        )

        layout.setSpacing(10)

        logo = QLabel("👻 KeyPhantom")

        logo.setObjectName("logo")

        layout.addWidget(logo)

        tagline = QLabel(APP_TAGLINE)

        tagline.setObjectName("tagline")

        tagline.setWordWrap(True)

        layout.addWidget(tagline)

        layout.addSpacing(25)

        menu_label = QLabel("MAIN MENU")

        menu_label.setObjectName("menu_label")

        layout.addWidget(menu_label)

        navigation = [
            "Overview",
            "File Recovery",
            "Hash Analysis",
            "Password Analyzer",
            "Wordlist Manager",
            "Task Manager",
            "Hardware Info",
            "Plugins",
            "Settings",
        ]

        for index, name in enumerate(navigation):

            button = QPushButton(name)

            button.setObjectName("nav_button")

            button.setCheckable(True)

            button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )

            button.clicked.connect(
                lambda checked=False, i=index:
                self.change_page(i)
            )

            self.navigation_buttons.append(button)

            layout.addWidget(button)

        layout.addStretch()

        version = QLabel(
            f"VERSION {APP_VERSION}"
        )

        version.setObjectName("sidebar_version")

        layout.addWidget(version)

        return sidebar

    # =====================================================
    #                       HEADER
    # =====================================================

    def create_header(self):

        header = QFrame()

        layout = QHBoxLayout(header)

        layout.setContentsMargins(0, 0, 0, 0)

        title = QLabel("Security Command Center")

        title.setObjectName("header_title")

        layout.addWidget(title)

        layout.addStretch()

        self.header_status = QLabel(
            "● SYSTEM READY"
        )

        self.header_status.setObjectName(
            "system_status"
        )

        layout.addWidget(self.header_status)

        return header

    # =====================================================
    #                    PAGE CREATION
    # =====================================================

    def create_pages(self):

        page_methods = [
            self.create_overview_page,
            self.create_file_recovery_page,
            self.create_hash_analysis_page,
            self.create_password_analyzer_page,
            self.create_wordlist_manager_page,
            self.create_task_manager_page,
            self.create_hardware_info_page,
            self.create_plugin_page,
            self.create_settings_page,
        ]

        for method in page_methods:

            self.pages.addWidget(method())

    # =====================================================
    #                     PAGE HELPERS
    # =====================================================

    def create_page_title(self, title, description=""):

        container = QWidget()

        layout = QVBoxLayout(container)

        layout.setContentsMargins(0, 0, 0, 10)

        title_label = QLabel(title)

        title_label.setObjectName("page_title")

        layout.addWidget(title_label)

        if description:

            desc = QLabel(description)

            desc.setObjectName("description")

            desc.setWordWrap(True)

            layout.addWidget(desc)

        return container

    def create_section(self, title):

        frame = QFrame()

        frame.setObjectName("info_card")

        layout = QVBoxLayout(frame)

        heading = QLabel(title)

        heading.setObjectName("card_title")

        layout.addWidget(heading)

        return frame, layout

    def create_scroll_page(self):

        scroll = QScrollArea()

        scroll.setWidgetResizable(True)

        scroll.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()

        layout = QVBoxLayout(content)

        layout.setSpacing(18)

        scroll.setWidget(content)

        return scroll, layout

    # =====================================================
    #                    OVERVIEW PAGE
    # =====================================================

    def create_overview_page(self):

        scroll, layout = self.create_scroll_page()

        layout.addWidget(
            self.create_page_title(
                "Welcome to KeyPhantom",
                "Your offline password analysis and "
                "authorized file recovery workspace."
            )
        )

        stats = QHBoxLayout()

        stats.addWidget(
            make_card(
                "APPLICATION MODULES",
                "09",
                "Available application sections"
            )
        )

        stats.addWidget(
            make_card(
                "RECOVERY ENGINE",
                "READY",
                "Local ZIP recovery engine"
            )
        )

        stats.addWidget(
            make_card(
                "PRIVACY MODE",
                "LOCAL",
                "Processing stays on your machine"
            )
        )

        layout.addLayout(stats)

        frame, frame_layout = self.create_section(
            "KEYPHANTOM INTELLIGENCE"
        )

        info = QLabel(
            "KeyPhantom is a local-first security workspace "
            "for password strength analysis, hash format "
            "inspection, wordlist management, system "
            "monitoring and authorized ZIP file recovery."
        )

        info.setObjectName("description")

        info.setWordWrap(True)

        frame_layout.addWidget(info)

        layout.addWidget(frame)

        frame, frame_layout = self.create_section(
            "AVAILABLE MODULES"
        )

        features = [
            "ZIP File Recovery",
            "Hash Format Analysis",
            "Password Strength Analysis",
            "Wordlist Management",
            "System Task Monitor",
            "Hardware Information",
            "Plugin Center",
            "Application Settings",
        ]

        for feature in features:

            label = QLabel("●  " + feature)

            label.setObjectName("feature_text")

            frame_layout.addWidget(label)

        layout.addWidget(frame)

        layout.addStretch()

        return scroll

    # =====================================================
    #                    FILE RECOVERY PAGE
    # =====================================================

    def create_file_recovery_page(self):

        page = QWidget()

        layout = QVBoxLayout(page)

        layout.setSpacing(15)

        layout.addWidget(
            self.create_page_title(
                "ZIP File Recovery",
                "Recover passwords from ZIP archives you own "
                "or are explicitly authorized to access."
            )
        )

        # ZIP File Selection

        zip_frame, zip_layout = self.create_section(
            "SELECT ENCRYPTED ZIP FILE"
        )

        zip_row = QHBoxLayout()

        self.zip_path_input = QLineEdit()

        self.zip_path_input.setPlaceholderText(
            "Select ZIP archive..."
        )

        zip_row.addWidget(self.zip_path_input)

        zip_browse = QPushButton("Browse ZIP")

        zip_browse.clicked.connect(
            self.browse_zip_file
        )

        zip_row.addWidget(zip_browse)

        zip_layout.addLayout(zip_row)

        layout.addWidget(zip_frame)

        # Wordlist Selection

        word_frame, word_layout = self.create_section(
            "SELECT LOCAL WORDLIST"
        )

        word_row = QHBoxLayout()

        self.wordlist_path_input = QLineEdit()

        self.wordlist_path_input.setPlaceholderText(
            "Select password wordlist..."
        )

        word_row.addWidget(
            self.wordlist_path_input
        )

        word_browse = QPushButton(
            "Browse Wordlist"
        )

        word_browse.clicked.connect(
            self.browse_wordlist_file
        )

        word_row.addWidget(word_browse)

        word_layout.addLayout(word_row)

        layout.addWidget(word_frame)

        # Recovery Controls

        controls = QHBoxLayout()

        self.start_recovery_button = QPushButton(
            "Start Recovery"
        )

        self.start_recovery_button.clicked.connect(
            self.start_zip_recovery
        )

        controls.addWidget(
            self.start_recovery_button
        )

        self.cancel_recovery_button = QPushButton(
            "Cancel Recovery"
        )

        self.cancel_recovery_button.clicked.connect(
            self.cancel_zip_recovery
        )

        self.cancel_recovery_button.setEnabled(False)

        controls.addWidget(
            self.cancel_recovery_button
        )

        layout.addLayout(controls)

        # Status

        self.recovery_status = QLabel(
            "● READY"
        )

        self.recovery_status.setObjectName(
            "system_status"
        )

        layout.addWidget(
            self.recovery_status
        )

        # Attempts Counter

        self.recovery_attempts_label = QLabel(
            "Attempts: 0 / 0"
        )

        self.recovery_attempts_label.setObjectName(
            "description"
        )

        layout.addWidget(
            self.recovery_attempts_label
        )

        # Current Candidate

        self.recovery_current_label = QLabel(
            "Current Candidate: Waiting..."
        )

        self.recovery_current_label.setObjectName(
            "description"
        )

        layout.addWidget(
            self.recovery_current_label
        )

        # Progress Bar

        self.recovery_progress = QProgressBar()

        self.recovery_progress.setRange(0, 100)

        self.recovery_progress.setValue(0)

        self.recovery_progress.setFormat(
            "%p% Complete"
        )

        layout.addWidget(
            self.recovery_progress
        )

        # Result

        result_frame, result_layout = self.create_section(
            "RECOVERY RESULT"
        )

        self.recovery_result = QTextEdit()

        self.recovery_result.setReadOnly(True)

        self.recovery_result.setPlaceholderText(
            "Recovery result will appear here..."
        )

        self.recovery_result.setMinimumHeight(150)

        result_layout.addWidget(
            self.recovery_result
        )

        result_buttons = QHBoxLayout()

        self.copy_recovery_button = QPushButton(
            "Copy Password"
        )

        self.copy_recovery_button.clicked.connect(
            self.copy_recovered_password
        )

        self.copy_recovery_button.setEnabled(False)

        result_buttons.addWidget(
            self.copy_recovery_button
        )

        self.clear_recovery_button = QPushButton(
            "Clear Results"
        )

        self.clear_recovery_button.clicked.connect(
            self.clear_recovery_results
        )

        result_buttons.addWidget(
            self.clear_recovery_button
        )

        result_layout.addLayout(
            result_buttons
        )

        layout.addWidget(result_frame)

        layout.addStretch()

        return page

    # =====================================================
    #                  FILE SELECTION
    # =====================================================

    def browse_zip_file(self):

        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select ZIP File",
            "",
            "ZIP Archives (*.zip)"
        )

        if path:

            self.zip_path_input.setText(path)

    def browse_wordlist_file(self):

        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Wordlist",
            "",
            "Text Files (*.txt);;All Files (*)"
        )

        if path:

            self.wordlist_path_input.setText(path)

    # =====================================================
    #                  START ZIP RECOVERY
    # =====================================================

    def start_zip_recovery(self):

        if (
            self.recovery_thread is not None
            and self.recovery_thread.isRunning()
        ):

            QMessageBox.warning(
                self,
                "Recovery Running",
                "A recovery operation is already running."
            )

            return

        zip_path = self.zip_path_input.text().strip()

        wordlist_path = (
            self.wordlist_path_input.text().strip()
        )

        if not zip_path:

            QMessageBox.warning(
                self,
                "Missing ZIP File",
                "Please select a ZIP file."
            )

            return

        if not wordlist_path:

            QMessageBox.warning(
                self,
                "Missing Wordlist",
                "Please select a wordlist."
            )

            return

        if not os.path.isfile(zip_path):

            QMessageBox.warning(
                self,
                "Invalid ZIP File",
                "Selected ZIP file does not exist."
            )

            return

        if not os.path.isfile(wordlist_path):

            QMessageBox.warning(
                self,
                "Invalid Wordlist",
                "Selected wordlist does not exist."
            )

            return

        self.recovered_password = None

        self.recovery_result.clear()

        self.recovery_progress.setValue(0)

        self.recovery_attempts_label.setText(
            "Attempts: 0 / 0"
        )

        self.recovery_current_label.setText(
            "Current Candidate: Starting..."
        )

        self.recovery_status.setText(
            "● RECOVERY RUNNING"
        )

        self.start_recovery_button.setEnabled(False)

        self.cancel_recovery_button.setEnabled(True)

        self.copy_recovery_button.setEnabled(False)

        self.header_status.setText(
            "● RECOVERY ACTIVE"
        )

        self.recovery_thread = ZIPRecoveryWorker(
            zip_path,
            wordlist_path
        )

        self.recovery_thread.progress_updated.connect(
            self.update_recovery_progress
        )

        self.recovery_thread.recovery_finished.connect(
            self.zip_recovery_completed
        )

        self.recovery_thread.recovery_error.connect(
            self.zip_recovery_failed
        )

        self.recovery_thread.finished.connect(
            self.zip_recovery_thread_stopped
        )

        self.recovery_thread.start()

    # =====================================================
    #                 LIVE RECOVERY PROGRESS
    # =====================================================

    def update_recovery_progress(
        self,
        attempts,
        total_candidates,
        current_candidate
    ):

        if total_candidates > 0:

            percentage = int(
                attempts * 100 / total_candidates
            )

            self.recovery_progress.setValue(
                min(percentage, 100)
            )

        self.recovery_attempts_label.setText(
            f"Attempts: {attempts:,} / "
            f"{total_candidates:,}"
        )

        self.recovery_current_label.setText(
            f"Current Candidate: {current_candidate}"
        )

    # =====================================================
    #                  CANCEL RECOVERY
    # =====================================================

    def cancel_zip_recovery(self):

        worker = self.recovery_thread

        if worker is None:

            return

        if worker.isRunning():

            worker.cancel()

            self.cancel_recovery_button.setEnabled(
                False
            )

            self.recovery_status.setText(
                "● CANCELLATION REQUESTED"
            )

            self.recovery_current_label.setText(
                "Waiting for current verification to finish..."
            )

    # =====================================================
    #                 RECOVERY COMPLETED
    # =====================================================

    def zip_recovery_completed(self, result):

        status = result.get("status", "unknown")

        attempts = result.get("attempts", 0)

        total = result.get("total_candidates", 0)

        lines = [
            "KEYPHANTOM RECOVERY REPORT",
            "=" * 40,
            "",
            f"Status: {status}",
            f"Attempts: {attempts}",
            f"Total Candidates: {total}",
            f"Completed At: {datetime.now()}",
            "",
        ]

        if status == "password_found":

            password = result.get("password")

            self.recovered_password = password

            self.recovery_status.setText(
                "● PASSWORD RECOVERED"
            )

            self.recovery_progress.setValue(100)

            lines.extend([
                "PASSWORD FOUND",
                "-" * 30,
                f"Password: {password}",
                f"Attempts: {attempts}",
                "",
                "Recovery completed successfully."
            ])

            self.copy_recovery_button.setEnabled(
                True
            )

        elif status == "cancelled":

            self.recovered_password = None

            self.recovery_status.setText(
                "● RECOVERY CANCELLED"
            )

            lines.extend([
                "RECOVERY CANCELLED",
                "-" * 30,
                "The operation was cancelled by the user.",
                f"Attempts completed: {attempts}",
            ])

            self.copy_recovery_button.setEnabled(
                False
            )

        elif status == "not_found":

            self.recovery_status.setText(
                "● PASSWORD NOT FOUND"
            )

            self.recovery_progress.setValue(100)

            lines.extend([
                "PASSWORD NOT FOUND",
                "-" * 30,
                "No matching candidate was found.",
            ])

        else:

            self.recovery_status.setText(
                "● RECOVERY INCOMPLETE"
            )

            lines.extend([
                "RECOVERY INFORMATION",
                "-" * 30,
                result.get("message", "Unknown result"),
            ])

        self.recovery_result.setPlainText(
            "\n".join(lines)
        )

        self.header_status.setText(
            "● SYSTEM READY"
        )

    # =====================================================
    #                 RECOVERY ERROR
    # =====================================================

    def zip_recovery_failed(self, error):

        self.recovery_status.setText(
            "● RECOVERY ERROR"
        )

        self.recovery_result.setPlainText(
            "RECOVERY ERROR\n"
            "==============================\n\n"
            + str(error)
        )

        self.copy_recovery_button.setEnabled(
            False
        )

        self.header_status.setText(
            "● SYSTEM READY"
        )

    # =====================================================
    #                 WORKER STOPPED
    # =====================================================

    def zip_recovery_thread_stopped(self):

        self.start_recovery_button.setEnabled(
            True
        )

        self.cancel_recovery_button.setEnabled(
            False
        )

        self.header_status.setText(
            "● SYSTEM READY"
        )

        if self._close_after_recovery:

            self._allow_close = True

            QTimer.singleShot(
                0,
                self.close
            )

    # =====================================================
    #                 COPY RECOVERED PASSWORD
    # =====================================================

    def copy_recovered_password(self):

        if not self.recovered_password:

            return

        QApplication.clipboard().setText(
            self.recovered_password
        )

        QMessageBox.information(
            self,
            "Copied",
            "Recovered password copied to clipboard."
        )

    # =====================================================
    #                 CLEAR RECOVERY RESULTS
    # =====================================================

    def clear_recovery_results(self):

        if (
            self.recovery_thread is not None
            and self.recovery_thread.isRunning()
        ):

            QMessageBox.warning(
                self,
                "Recovery Running",
                "Stop recovery before clearing results."
            )

            return

        self.recovery_result.clear()

        self.recovery_progress.setValue(0)

        self.recovery_attempts_label.setText(
            "Attempts: 0 / 0"
        )

        self.recovery_current_label.setText(
            "Current Candidate: Waiting..."
        )

        self.recovery_status.setText(
            "● READY"
        )

        self.recovered_password = None

        self.copy_recovery_button.setEnabled(
            False
        )

    # =====================================================
    #                     HASH ANALYSIS
    # =====================================================

    def create_hash_analysis_page(self):

        page = QWidget()

        layout = QVBoxLayout(page)

        layout.addWidget(
            self.create_page_title(
                "Hash Analysis",
                "Inspect hash formats and identify likely algorithms."
            )
        )

        frame, frame_layout = self.create_section(
            "HASH INPUT"
        )

        self.hash_input = QTextEdit()

        self.hash_input.setPlaceholderText(
            "Enter hash value..."
        )

        self.hash_input.setMaximumHeight(120)

        frame_layout.addWidget(
            self.hash_input
        )

        analyze_button = QPushButton(
            "Analyze Hash"
        )

        analyze_button.clicked.connect(
            self.analyze_hash
        )

        frame_layout.addWidget(
            analyze_button
        )

        layout.addWidget(frame)

        result_frame, result_layout = self.create_section(
            "ANALYSIS RESULT"
        )

        self.hash_result = QTextEdit()

        self.hash_result.setReadOnly(True)

        result_layout.addWidget(
            self.hash_result
        )

        layout.addWidget(result_frame)

        layout.addStretch()

        return page

    def analyze_hash(self):

        value = self.hash_input.toPlainText().strip()

        if not value:

            QMessageBox.warning(
                self,
                "Missing Input",
                "Please enter a hash."
            )

            return

        try:

            result = self.hash_analyzer.analyze(
                value
            )

            self.hash_result.setPlainText(
                self.format_result(result)
            )

        except Exception as error:

            self.hash_result.setPlainText(
                f"Analysis Error:\n{error}"
            )

    # =====================================================
    #                 PASSWORD ANALYZER
    # =====================================================

    def create_password_analyzer_page(self):

        page = QWidget()

        layout = QVBoxLayout(page)

        layout.addWidget(
            self.create_page_title(
                "Password Analyzer",
                "Evaluate password strength locally."
            )
        )

        frame, frame_layout = self.create_section(
            "PASSWORD INPUT"
        )

        self.password_input = QLineEdit()

        self.password_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        self.password_input.setPlaceholderText(
            "Enter password to analyze..."
        )

        frame_layout.addWidget(
            self.password_input
        )

        show_password = QCheckBox(
            "Show Password"
        )

        show_password.stateChanged.connect(
            self.toggle_password_visibility
        )

        frame_layout.addWidget(
            show_password
        )

        analyze_button = QPushButton(
            "Analyze Password"
        )

        analyze_button.clicked.connect(
            self.analyze_password
        )

        frame_layout.addWidget(
            analyze_button
        )

        layout.addWidget(frame)

        result_frame, result_layout = self.create_section(
            "PASSWORD ANALYSIS"
        )

        self.password_result = QTextEdit()

        self.password_result.setReadOnly(True)

        result_layout.addWidget(
            self.password_result
        )

        layout.addWidget(result_frame)

        layout.addStretch()

        return page

    def toggle_password_visibility(self, state):

        if state:

            self.password_input.setEchoMode(
                QLineEdit.EchoMode.Normal
            )

        else:

            self.password_input.setEchoMode(
                QLineEdit.EchoMode.Password
            )

    def analyze_password(self):

        password = self.password_input.text()

        if not password:

            QMessageBox.warning(
                self,
                "Missing Password",
                "Please enter a password."
            )

            return

        try:

            result = self.analyzer.analyze(
                password
            )

            self.password_result.setPlainText(
                self.format_result(result)
            )

        except Exception as error:

            self.password_result.setPlainText(
                f"Analysis Error:\n{error}"
            )

    # =====================================================
    #                  WORDLIST MANAGER
    # =====================================================

    def create_wordlist_manager_page(self):

        page = QWidget()

        layout = QVBoxLayout(page)

        layout.addWidget(
            self.create_page_title(
                "Wordlist Manager",
                "Manage local password candidate files."
            )
        )

        frame, frame_layout = self.create_section(
            "WORDLIST OPERATIONS"
        )

        controls = QHBoxLayout()

        load_button = QPushButton(
            "Load Wordlist"
        )

        load_button.clicked.connect(
            self.load_wordlist
        )

        controls.addWidget(load_button)

        remove_button = QPushButton(
            "Remove Duplicates"
        )

        remove_button.clicked.connect(
            self.remove_wordlist_duplicates
        )

        controls.addWidget(remove_button)

        export_button = QPushButton(
            "Export Wordlist"
        )

        export_button.clicked.connect(
            self.export_wordlist
        )

        controls.addWidget(export_button)

        clear_button = QPushButton(
            "Clear"
        )

        clear_button.clicked.connect(
            self.clear_wordlist
        )

        controls.addWidget(clear_button)

        frame_layout.addLayout(controls)

        self.wordlist_stats = QLabel(
            "No wordlist loaded."
        )

        self.wordlist_stats.setObjectName(
            "description"
        )

        frame_layout.addWidget(
            self.wordlist_stats
        )

        self.wordlist_table = QTableWidget()

        self.wordlist_table.setColumnCount(1)

        self.wordlist_table.setHorizontalHeaderLabels(
            ["Password Candidate"]
        )

        self.wordlist_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        frame_layout.addWidget(
            self.wordlist_table
        )

        layout.addWidget(frame)

        return page

    def load_wordlist(self):

        path, _ = QFileDialog.getOpenFileName(
            self,
            "Load Wordlist",
            "",
            "Text Files (*.txt);;All Files (*)"
        )

        if not path:

            return

        try:

            candidates = self.wordlist_manager.load_wordlist(
                path
            )

            self.wordlist_table.setRowCount(0)

            for candidate in candidates:

                row = self.wordlist_table.rowCount()

                self.wordlist_table.insertRow(row)

                self.wordlist_table.setItem(
                    row,
                    0,
                    QTableWidgetItem(candidate)
                )

            self.wordlist_stats.setText(
                f"Loaded: {len(candidates):,} candidates"
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Wordlist Error",
                str(error)
            )

    def remove_wordlist_duplicates(self):

        try:

            removed = self.wordlist_manager.remove_duplicates()

            candidates = self.wordlist_manager.get_statistics()

            self.wordlist_stats.setText(
                f"Wordlist statistics: {candidates}"
            )

            QMessageBox.information(
                self,
                "Duplicates Removed",
                f"Duplicate entries removed: {removed}"
            )

        except Exception as error:

            QMessageBox.warning(
                self,
                "Operation Error",
                str(error)
            )

    def export_wordlist(self):

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Wordlist",
            "wordlist_export.txt",
            "Text Files (*.txt)"
        )

        if not path:

            return

        try:

            self.wordlist_manager.export_wordlist(
                path
            )

            QMessageBox.information(
                self,
                "Export Successful",
                "Wordlist exported successfully."
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Export Error",
                str(error)
            )

    def clear_wordlist(self):

        self.wordlist_manager.clear()

        self.wordlist_table.setRowCount(0)

        self.wordlist_stats.setText(
            "Wordlist cleared."
        )

    # =====================================================
    #                     TASK MANAGER
    # =====================================================

    def create_task_manager_page(self):

        page = QWidget()

        layout = QVBoxLayout(page)

        layout.addWidget(
            self.create_page_title(
                "Task Manager",
                "Monitor local system processes and resource usage."
            )
        )

        frame, frame_layout = self.create_section(
            "SYSTEM PERFORMANCE"
        )

        self.cpu_label = QLabel(
            "CPU Usage: Loading..."
        )

        self.memory_label = QLabel(
            "Memory Usage: Loading..."
        )

        self.disk_label = QLabel(
            "Disk Usage: Loading..."
        )

        for label in [
            self.cpu_label,
            self.memory_label,
            self.disk_label,
        ]:

            label.setObjectName("feature_text")

            frame_layout.addWidget(label)

        refresh_button = QPushButton(
            "Refresh System Information"
        )

        refresh_button.clicked.connect(
            self.refresh_task_manager
        )

        frame_layout.addWidget(refresh_button)

        layout.addWidget(frame)

        process_frame, process_layout = self.create_section(
            "RUNNING PROCESSES"
        )

        self.process_table = QTableWidget()

        self.process_table.setColumnCount(4)

        self.process_table.setHorizontalHeaderLabels([
            "PID",
            "Process",
            "CPU %",
            "Memory %",
        ])

        self.process_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        process_layout.addWidget(
            self.process_table
        )

        layout.addWidget(process_frame)

        layout.addStretch()

        return page

    def refresh_task_manager(self):

        try:

            cpu = self.system_monitor.get_cpu_usage()

            memory = self.system_monitor.get_memory_usage()

            disk = self.system_monitor.get_disk_usage()

            self.cpu_label.setText(
                f"CPU Usage: {safe_text(cpu)}"
            )

            self.memory_label.setText(
                f"Memory Usage: {safe_text(memory)}"
            )

            self.disk_label.setText(
                f"Disk Usage: {safe_text(disk)}"
            )

            processes = self.system_monitor.get_processes()

            if isinstance(processes, dict):

                processes = processes.get(
                    "processes",
                    []
                )

            if not isinstance(processes, list):

                processes = []

            self.process_table.setRowCount(0)

            for process in processes[:100]:

                if not isinstance(process, dict):

                    continue

                row = self.process_table.rowCount()

                self.process_table.insertRow(row)

                values = [
                    process.get("pid", ""),
                    process.get("name", ""),
                    process.get("cpu_percent", ""),
                    process.get("memory_percent", ""),
                ]

                for column, value in enumerate(values):

                    self.process_table.setItem(
                        row,
                        column,
                        QTableWidgetItem(str(value))
                    )

        except Exception as error:

            self.cpu_label.setText(
                f"Monitor Error: {error}"
            )

    # =====================================================
    #                   HARDWARE INFORMATION
    # =====================================================

    def create_hardware_info_page(self):

        page = QWidget()

        layout = QVBoxLayout(page)

        layout.addWidget(
            self.create_page_title(
                "Hardware Information",
                "Inspect local system hardware information."
            )
        )

        frame, frame_layout = self.create_section(
            "HARDWARE DETAILS"
        )

        self.hardware_result = QTextEdit()

        self.hardware_result.setReadOnly(True)

        frame_layout.addWidget(
            self.hardware_result
        )

        refresh_button = QPushButton(
            "Scan Hardware"
        )

        refresh_button.clicked.connect(
            self.refresh_hardware_info
        )

        frame_layout.addWidget(
            refresh_button
        )

        layout.addWidget(frame)

        layout.addStretch()

        return page

    def refresh_hardware_info(self):

        self.hardware_result.setPlainText(
            "Scanning hardware information..."
        )

        try:

            scan_method = getattr(
                self.hardware_info,
                "get_all_info",
                None
            )

            if not callable(scan_method):

                scan_method = getattr(
                    self.hardware_info,
                    "get_hardware_info",
                    None
                )

            if not callable(scan_method):

                scan_method = getattr(
                    self.hardware_info,
                    "collect",
                    None
                )

            if callable(scan_method):

                result = scan_method()

            else:

                result = {
                    "Operating System": platform.platform(),
                    "Processor": platform.processor(),
                    "Machine": platform.machine(),
                    "Python": platform.python_version(),
                }

            self.hardware_result.setPlainText(
                self.format_result(result)
            )

            self.hardware_scanned = True

        except Exception as error:

            self.hardware_result.setPlainText(
                f"Hardware Scan Error:\n{error}"
            )

    # =====================================================
    #                       PLUGINS
    # =====================================================

    def create_plugin_page(self):

        page = QWidget()

        layout = QVBoxLayout(page)

        layout.addWidget(
            self.create_page_title(
                "Plugin Center",
                "Manage application extensions."
            )
        )

        frame, frame_layout = self.create_section(
            "PLUGIN MANAGEMENT"
        )

        plugin_items = [
            "Plugin Architecture",
            "Plugin Manager",
            "Extension Support",
            "Installed Plugins",
        ]

        for item in plugin_items:

            label = QLabel("●  " + item)

            label.setObjectName("feature_text")

            frame_layout.addWidget(label)

        info = QLabel(
            "Plugin execution is not enabled in this build. "
            "Only trusted, reviewed local plugins should be used."
        )

        info.setObjectName("description")

        info.setWordWrap(True)

        frame_layout.addWidget(info)

        layout.addWidget(frame)

        layout.addStretch()

        return page

    # =====================================================
    #                       SETTINGS
    # =====================================================

    def create_settings_page(self):

        page = QWidget()

        layout = QVBoxLayout(page)

        layout.addWidget(
            self.create_page_title(
                "Settings",
                "Application preferences and information."
            )
        )

        frame, frame_layout = self.create_section(
            "APPLICATION INFORMATION"
        )

        information = [
            ("Application", APP_NAME),
            ("Version", APP_VERSION),
            ("Developer", APP_AUTHOR),
            ("Tagline", APP_TAGLINE),
            ("Python", platform.python_version()),
            ("Operating System", platform.platform()),
        ]

        for title, value in information:

            label = QLabel(
                f"{title}: {value}"
            )

            label.setObjectName("feature_text")

            frame_layout.addWidget(label)

        layout.addWidget(frame)

        security_frame, security_layout = self.create_section(
            "SECURITY INFORMATION"
        )

        security_text = QLabel(
            "KeyPhantom is designed for local analysis "
            "and authorized file recovery. It does not "
            "perform online login attacks or bypass "
            "authentication systems."
        )

        security_text.setObjectName("description")

        security_text.setWordWrap(True)

        security_layout.addWidget(security_text)

        layout.addWidget(security_frame)

        layout.addStretch()

        return page

    # =====================================================
    #                     PAGE NAVIGATION
    # =====================================================

    def change_page(self, index):

        if index < 0 or index >= self.pages.count():

            return

        self.pages.setCurrentIndex(index)

        for button_index, button in enumerate(
            self.navigation_buttons
        ):

            button.setChecked(
                button_index == index
            )

        if index == 5:

            self.refresh_task_manager()

            self.task_monitor_timer.start(2000)

        else:

            self.task_monitor_timer.stop()

        if index == 6 and not self.hardware_scanned:

            self.refresh_hardware_info()

    # =====================================================
    #                    RESULT FORMATTER
    # =====================================================

    def format_result(self, result, indent=0):

        prefix = " " * indent

        if isinstance(result, dict):

            lines = []

            for key, value in result.items():

                if isinstance(value, (dict, list, tuple)):

                    lines.append(
                        f"{prefix}{key}:"
                    )

                    lines.append(
                        self.format_result(
                            value,
                            indent + 4
                        )
                    )

                else:

                    lines.append(
                        f"{prefix}{key}: {value}"
                    )

            return "\n".join(lines)

        if isinstance(result, (list, tuple)):

            return "\n".join(
                f"{prefix}- {item}"
                for item in result
            )

        return prefix + str(result)

    # =====================================================
    #                        STYLES
    # =====================================================

    def apply_styles(self):

        self.setStyleSheet("""
        QMainWindow {
            background-color: #080b0a;
        }

        QWidget {
            color: #e8fff0;
            font-family: Segoe UI;
            font-size: 10pt;
        }

        QFrame#sidebar {
            background-color: #0d1210;
            border-right: 1px solid #203a2b;
        }

        QLabel#logo {
            color: #39ff88;
            font-size: 23px;
            font-weight: bold;
        }

        QLabel#tagline {
            color: #8ca696;
            font-size: 10px;
        }

        QLabel#menu_label {
            color: #39ff88;
            font-size: 10px;
            font-weight: bold;
        }

        QPushButton#nav_button {
            background-color: transparent;
            color: #a9c0b2;
            text-align: left;
            padding: 12px;
            border: none;
            border-radius: 7px;
        }

        QPushButton#nav_button:hover {
            background-color: #18231c;
            color: #39ff88;
        }

        QPushButton#nav_button:checked {
            background-color: #163323;
            color: #39ff88;
            border-left: 3px solid #39ff88;
        }

        QLabel#sidebar_version {
            color: #718579;
            font-size: 10px;
        }

        QLabel#header_title {
            color: #e8fff0;
            font-size: 21px;
            font-weight: bold;
        }

        QLabel#system_status {
            color: #39ff88;
            font-weight: bold;
        }

        QLabel#page_title {
            color: #39ff88;
            font-size: 25px;
            font-weight: bold;
        }

        QLabel#description {
            color: #8ca696;
            font-size: 11px;
        }

        QLabel#footer {
            color: #718579;
            font-size: 10px;
        }

        QLabel#stat_value {
            color: #39ff88;
            font-size: 25px;
            font-weight: bold;
        }

        QLabel#stat_label {
            color: #8ca696;
            font-size: 10px;
            font-weight: bold;
        }

        QLabel#card_title {
            color: #39ff88;
            font-size: 14px;
            font-weight: bold;
        }

        QLabel#feature_text {
            color: #d5eadc;
            padding: 5px;
        }

        QFrame#stat_card,
        QFrame#info_card {
            background-color: #111a15;
            border: 1px solid #203a2b;
            border-radius: 10px;
            padding: 10px;
        }

        QPushButton {
            background-color: #163323;
            color: #39ff88;
            border: 1px solid #286b45;
            border-radius: 6px;
            padding: 10px 16px;
            font-weight: bold;
        }

        QPushButton:hover {
            background-color: #204b31;
            border-color: #39ff88;
        }

        QPushButton:disabled {
            background-color: #172019;
            color: #64766a;
            border-color: #26372c;
        }

        QLineEdit,
        QTextEdit,
        QComboBox,
        QSpinBox {
            background-color: #0d1410;
            color: #e8fff0;
            border: 1px solid #203a2b;
            border-radius: 6px;
            padding: 9px;
            selection-background-color: #286b45;
        }

        QLineEdit:focus,
        QTextEdit:focus {
            border: 1px solid #39ff88;
        }

        QTableWidget {
            background-color: #0d1410;
            alternate-background-color: #111a15;
            color: #e8fff0;
            border: 1px solid #203a2b;
            gridline-color: #203a2b;
        }

        QHeaderView::section {
            background-color: #163323;
            color: #39ff88;
            padding: 8px;
            border: none;
            font-weight: bold;
        }

        QProgressBar {
            background-color: #111a15;
            color: #e8fff0;
            border: 1px solid #203a2b;
            border-radius: 6px;
            text-align: center;
            min-height: 20px;
        }

        QProgressBar::chunk {
            background-color: #39ff88;
            border-radius: 5px;
        }

        QCheckBox {
            color: #b8d4c2;
            spacing: 8px;
        }

        QScrollArea {
            border: none;
            background-color: transparent;
        }

        QScrollBar:vertical {
            background-color: #0d1210;
            width: 9px;
        }

        QScrollBar::handle:vertical {
            background-color: #286b45;
            border-radius: 4px;
            min-height: 25px;
        }

        QMessageBox {
            background-color: #111a15;
        }
        """)

    # =====================================================
    #                   SAFE APPLICATION CLOSE
    # =====================================================

    def closeEvent(self, event):

        worker = self.recovery_thread

        if (
            worker is not None
            and worker.isRunning()
            and not self._allow_close
        ):

            answer = QMessageBox.question(
                self,
                "Recovery In Progress",
                "ZIP recovery is still running.\n\n"
                "Do you want to cancel recovery and close "
                "KeyPhantom after it stops?",
                QMessageBox.StandardButton.Yes
                | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )

            if answer == QMessageBox.StandardButton.Yes:

                self._close_after_recovery = True

                worker.cancel()

                self.cancel_recovery_button.setEnabled(
                    False
                )

                self.recovery_status.setText(
                    "● STOPPING BEFORE EXIT"
                )

                event.ignore()

                return

            event.ignore()

            return

        self.task_monitor_timer.stop()

        event.accept()


# =========================================================
#                    APPLICATION ENTRY
# =========================================================

def main():

    app = QApplication(sys.argv)

    app.setApplicationName(APP_NAME)

    app.setApplicationVersion(APP_VERSION)

    window = KeyPhantomWindow()

    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":

    main()