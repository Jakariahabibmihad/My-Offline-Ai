import os
import json
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, 
    QLineEdit, QPushButton, QLabel, QComboBox, QFileDialog, QMessageBox, QSlider, QCheckBox, QFrame
)
from PyQt6.QtCore import Qt
from core.ai_backend import AIBackend
from core.storage import StorageManager

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.attached_file_content = ""
        self.attached_image_path = None
        self.selected_model_path = ""
        self.history_file = os.path.expanduser("~/my_ai_desktop_app/chat_history.json")
        self.plugin_dir = os.path.expanduser("~/my_ai_desktop_app/plugins")
        
        self.initUI()
        self.load_history()
        self.ensure_dirs()

    def initUI(self):
        self.setWindowTitle('Omni AI Assistant - Minimal Monochrome')
        self.setGeometry(100, 100, 1250, 800)

        # Minimalist Monochrome UI (Clean Black, White, & Shades of Gray)
        self.setStyleSheet("""
            QWidget {
                background-color: #ffffff;
                color: #111111;
                font-family: 'Inter', 'Segoe UI', sans-serif;
                font-size: 14px;
            }
            QTextEdit {
                background-color: #f9f9f9;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                padding: 12px;
                color: #111111;
            }
            QLineEdit, QComboBox {
                background-color: #ffffff;
                border: 1px solid #cccccc;
                border-radius: 6px;
                padding: 8px 12px;
                color: #111111;
            }
            QLineEdit:focus, QComboBox:focus {
                border: 1px solid #111111;
            }
            QPushButton {
                background-color: #f1f1f1;
                border: 1px solid #dcdcdc;
                border-radius: 6px;
                padding: 8px 14px;
                color: #222222;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #e5e5e5;
                color: #000000;
            }
            QPushButton:pressed {
                background-color: #d4d4d4;
            }
            QCheckBox { 
                color: #333333; 
                spacing: 8px; 
                font-weight: 500; 
            }
            QLabel { 
                color: #555555; 
                font-weight: 600; 
                font-size: 12px;
            }
        """)

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(16)

        # ==================== বাম পাশ: সাইডবার ====================
        sidebar_layout = QVBoxLayout()
        sidebar_layout.setSpacing(14)

        title_label = QLabel("OMNI AI")
        title_label.setStyleSheet("color: #000000; font-size: 18px; font-weight: 800; letter-spacing: 1px; margin-bottom: 5px;")
        sidebar_layout.addWidget(title_label)

        sidebar_layout.addWidget(QLabel("MODE"))
        self.mode_selector = QComboBox()
        self.mode_selector.addItems(["Offline (Local Vulkan)", "Online (API Key)"])
        self.mode_selector.currentIndexChanged.connect(self.toggle_mode)
        sidebar_layout.addWidget(self.mode_selector)

        # লোকাল মডেল লোড করার বাটন ও লেবেল
        self.model_label = QLabel("LOCAL GGUF MODEL")
        sidebar_layout.addWidget(self.model_label)
        
        self.load_model_btn = QPushButton("📂 Load Local Model (.gguf)")
        self.load_model_btn.clicked.connect(self.load_local_model_file)
        sidebar_layout.addWidget(self.load_model_btn)

        self.model_path_display = QLabel("No model loaded")
        self.model_path_display.setStyleSheet("color: #777777; font-size: 11px; font-style: italic;")
        sidebar_layout.addWidget(self.model_path_display)

        self.api_key_input = QLineEdit()
        self.api_key_input.setPlaceholderText("Enter Online API Key...")
        self.api_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.api_key_input.hide()
        sidebar_layout.addWidget(self.api_key_input)

        self.cloud_storage_btn = QPushButton("🌐 Fedora Network / Cloud")
        self.cloud_storage_btn.clicked.connect(self.connect_fedora_network_storage)
        sidebar_layout.addWidget(self.cloud_storage_btn)

        self.web_search_chk = QCheckBox("Enable Live Web Search (RAG)")
        sidebar_layout.addWidget(self.web_search_chk)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("background-color: #e0e0e0;")
        sidebar_layout.addWidget(sep)

        sidebar_layout.addWidget(QLabel("HISTORY"))
        self.history_list = QTextEdit()
        self.history_list.setReadOnly(True)
        self.history_list.setMaximumWidth(250)
        sidebar_layout.addWidget(self.history_list)

        self.new_chat_btn = QPushButton("New Chat")
        self.new_chat_btn.clicked.connect(self.clear_chat)
        sidebar_layout.addWidget(self.new_chat_btn)

        self.plugin_btn = QPushButton("Plugin Manager")
        self.plugin_btn.clicked.connect(self.manage_plugins)
        sidebar_layout.addWidget(self.plugin_btn)

        main_layout.addLayout(sidebar_layout, 1)

        # ==================== ডান পাশ: মেইন উইন্ডো ====================
        right_layout = QVBoxLayout()
        right_layout.setSpacing(14)

        top_toolbar = QHBoxLayout()
        top_toolbar.addWidget(QLabel("Persona:"))
        self.persona_combo = QComboBox()
        self.persona_combo.addItems([
            "Default Assistant", 
            "Expert Linux & Fedora Developer", 
            "Strict Code Reviewer", 
            "Creative Writer"
        ])
        top_toolbar.addWidget(self.persona_combo)

        top_toolbar.addWidget(QLabel("Temp:"))
        self.temp_slider = QSlider(Qt.Orientation.Horizontal)
        self.temp_slider.setRange(1, 10)
        self.temp_slider.setValue(7)
        top_toolbar.addWidget(self.temp_slider)

        self.file_btn = QPushButton("📁 Local File")
        self.file_btn.clicked.connect(self.connect_storage_file)
        top_toolbar.addWidget(self.file_btn)

        self.image_btn = QPushButton("🖼️ Read Photo")
        self.image_btn.clicked.connect(self.load_image_file)
        top_toolbar.addWidget(self.image_btn)

        self.voice_btn = QPushButton("🎤 Voice Input")
        self.voice_btn.clicked.connect(self.simulate_voice_input)
        top_toolbar.addWidget(self.voice_btn)

        right_layout.addLayout(top_toolbar)

        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        right_layout.addWidget(self.chat_display)

        bottom_layout = QHBoxLayout()
        self.input_box = QLineEdit()
        self.input_box.setPlaceholderText("Type your prompt here...")
        self.input_box.returnPressed.connect(self.send_message)
        bottom_layout.addWidget(self.input_box)

        self.send_btn = QPushButton("Send")
        self.send_btn.clicked.connect(self.send_message)
        bottom_layout.addWidget(self.send_btn)

        right_layout.addLayout(bottom_layout)
        main_layout.addLayout(right_layout, 4)

        self.current_session = []

    def load_local_model_file(self):
        # সরাসরি পিসি থেকে কাস্টম GGUF ফাইল সিলেক্ট করার অপশন
        file_path, _ = QFileDialog.getOpenFileName(
            self, 
            "Select Local GGUF Model File", 
            os.path.expanduser("~/local_ai_agent"), 
            "GGUF Models (*.gguf)"
        )
        if file_path:
            self.selected_model_path = file_path
            model_name = os.path.basename(file_path)
            self.model_path_display.setText(f"Loaded: {model_name}")
            self.chat_display.append(f"<b>[System]:</b> Successfully loaded local model: <code>{file_path}</code><br><br>")

    def toggle_mode(self, index):
        if index == 1:
            self.api_key_input.show()
            self.load_model_btn.hide()
            self.model_label.hide()
            self.model_path_display.hide()
            self.chat_display.append("<b>[System]:</b> Switched to Online Mode.<br><br>")
        else:
            self.api_key_input.hide()
            self.load_model_btn.show()
            self.model_label.show()
            self.model_path_display.show()
            self.chat_display.append("<b>[System]:</b> Switched to Offline Mode (Local Vulkan GPU).<br><br>")

    def ensure_dirs(self):
        os.makedirs(self.plugin_dir, exist_ok=True)

    def connect_storage_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Open Local Storage File", os.path.expanduser("~"))
        if file_path:
            content = StorageManager.read_file(file_path)
            if content is not None:
                self.attached_file_content = f"\n\n[Context from Local Storage ({file_path})]:\n{content}"
                self.chat_display.append(f"<b>[System]:</b> Connected local file: <code>{file_path}</code><br><br>")

    def connect_fedora_network_storage(self):
        default_path = f"/run/user/{os.getuid()}/gvfs/"
        if not os.path.exists(default_path):
            default_path = os.path.expanduser("~")
        
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Fedora Network / Cloud Storage File", default_path)
        if file_path:
            content = StorageManager.read_file(file_path)
            if content is not None:
                self.attached_file_content = f"\n\n[Context from Fedora Network/Cloud Share ({file_path})]:\n{content}"
                self.chat_display.append(f"<b>[System]:</b> Connected network cloud file: <code>{file_path}</code><br><br>")

    def load_image_file(self):
        img_path, _ = QFileDialog.getOpenFileName(self, "Select Image for Vision", os.path.expanduser("~"), "Images (*.png *.jpg *.jpeg)")
        if img_path:
            self.attached_image_path = img_path
            self.chat_display.append(f"<b>[System]:</b> Photo attached: <code>{img_path}</code><br><br>")

    def simulate_voice_input(self):
        self.input_box.setText("Analyze my attached files and summarize them.")
        self.chat_display.append("<b>[System]:</b> Voice captured & transcribed.<br><br>")

    def manage_plugins(self):
        plugins = [f for f in os.listdir(self.plugin_dir) if f.endswith(".py")]
        msg = f"Active Plugins in `plugins/`: {', '.join(plugins) if plugins else 'No plugins installed.'}"
        QMessageBox.information(self, "Plugin Manager", msg)

    def get_system_prompt(self):
        persona = self.persona_combo.currentText()
        if persona == "Expert Linux & Fedora Developer":
            return "You are an elite Linux kernel, Fedora system, and Python engineer."
        elif persona == "Strict Code Reviewer":
            return "You are a strict code reviewer. Focus on security and bugs."
        elif persona == "Creative Writer":
            return "You are a creative writer."
        return "You are a helpful offline AI assistant."

    def send_message(self):
        prompt = self.input_box.text().strip()
        file_content = getattr(self, 'attached_file_content', "")
        if not prompt and not file_content:
            return

        web_context = ""
        if self.web_search_chk.isChecked():
            self.chat_display.append(f"<b>[System]:</b> Searching the web for: <i>{prompt}</i>...<br>")
            web_context = StorageManager.fetch_web_search(prompt)

        full_prompt = prompt + file_content + web_context
        self.chat_display.append(f"<b>You:</b> {prompt}<br>")
        self.input_box.clear()
        self.attached_file_content = ""

        system_prompt = self.get_system_prompt()
        temperature = self.temp_slider.value() / 10.0
        mode = self.mode_selector.currentIndex()

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": full_prompt}
        ]

        if mode == 0:
            if not self.selected_model_path:
                self.chat_display.append("<b>[Warning]:</b> Please load a local GGUF model first using the 'Load Local Model' button.<br><br>")
                return
            reply = AIBackend.call_offline_ai(self.selected_model_path, messages, temperature)
            self.chat_display.append(f"<b>AI (Offline):</b> {reply}<br><br>")
        else:
            api_key = self.api_key_input.text().strip()
            if not api_key:
                QMessageBox.warning(self, "API Key Missing", "Please enter your API Key for Online mode.")
                return
            reply = AIBackend.call_online_ai(api_key, messages, temperature)
            self.chat_display.append(f"<b>AI (Online):</b> {reply}<br><br>")

        self.current_session.append({"user": prompt, "ai": reply})
        self.save_history()

    def clear_chat(self):
        self.chat_display.clear()
        self.current_session = []

    def save_history(self):
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.current_session, f, ensure_ascii=False, indent=4)
            self.history_list.setText(f"Session saved ({len(self.current_session)} exchanges)")
        except Exception:
            pass

    def load_history(self):
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    self.current_session = json.load(f)
                    for chat in self.current_session:
                        self.chat_display.append(f"<b>You:</b> {chat['user']}<br>")
                        self.chat_display.append(f"<b>AI:</b> {chat['ai']}<br><br>")
                self.history_list.setText("Loaded past session.")
            except Exception:
                pass
