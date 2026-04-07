import sys
import os
import keyboard
from PySide6.QtWidgets import (QApplication, QTextEdit, QWidget, QVBoxLayout, 
                               QMenu, QSizeGrip, QHBoxLayout, QMessageBox, 
                               QDialog, QSlider, QPushButton, QColorDialog, 
                               QLabel)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QAction

class ProStickyNote(QWidget):
    toggle_signal = Signal()

    def __init__(self):
        super().__init__()
        
        # --- 核心修改：固定安全存储路径到 C盘的“我的文档” ---
        # 自动获取当前电脑的“我的文档”路径
        docs_dir = os.path.join(os.path.expanduser("~"), "Documents", "GeekNote")
        # 如果文件夹不存在，就自动创建一个
        if not os.path.exists(docs_dir):
            os.makedirs(docs_dir)
            
        self.save_file = os.path.join(docs_dir, "research_notes.txt")
        
        # --- 外观设置 ---
        self.opacity = 0.9
        self.bg_color = "rgba(0, 0, 0, 200)"
        self.text_color = "#DCDCDC"
        
        # 绑定信号与全局快捷键
        self.toggle_signal.connect(self.toggle_visibility)
        keyboard.add_hotkey('ctrl+alt+n', self.toggle_signal.emit)
        
        self.init_ui()
        self.load_note()

    def init_ui(self):
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowOpacity(self.opacity)
        self.resize(350, 400)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(5, 5, 5, 5)

        self.text_area = QTextEdit()
        self.update_style()
        self.text_area.setPlaceholderText("...\n按 Ctrl+Alt+N 全局隐藏/唤起")

        self.save_timer = QTimer()
        self.save_timer.setSingleShot(True)
        self.save_timer.timeout.connect(self.save_note)
        
        self.text_area.textChanged.connect(lambda: self.save_timer.start(2000))

        main_layout.addWidget(self.text_area)

        bottom_layout = QHBoxLayout()
        bottom_layout.setContentsMargins(0, 0, 0, 0)
        bottom_layout.addStretch(1)
        self.size_grip = QSizeGrip(self)
        bottom_layout.addWidget(self.size_grip, 0, Qt.AlignBottom | Qt.AlignRight)
        
        main_layout.addLayout(bottom_layout)
        self.setLayout(main_layout)

    def update_style(self):
        self.text_area.setStyleSheet(f"""
            QTextEdit {{
                background-color: {self.bg_color};
                color: {self.text_color};
                font-family: 'Consolas', 'Microsoft YaHei';
                font-size: 12pt;
                border: 1px solid #444444;
                border-radius: 10px;
                padding: 15px;
            }}
        """)

    def toggle_visibility(self):
        if self.isVisible():
            self.hide()
        else:
            self.showNormal()
            self.activateWindow()

    def wheelEvent(self, event):
        if QApplication.keyboardModifiers() == Qt.ControlModifier:
            delta = event.angleDelta().y() / 1200
            self.opacity = max(0.2, min(1.0, self.opacity + delta))
            self.setWindowOpacity(self.opacity)
            event.accept()

    def open_settings(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("便签设置")
        dialog.setFixedSize(250, 180)
        layout = QVBoxLayout(dialog)

        layout.addWidget(QLabel("窗口透明度:"))
        slider = QSlider(Qt.Horizontal)
        slider.setRange(20, 100)
        slider.setValue(int(self.windowOpacity() * 100))
        layout.addWidget(slider)

        bg_color_btn = QPushButton("更改背景颜色")
        layout.addWidget(bg_color_btn)

        text_color_btn = QPushButton("更改文字颜色")
        layout.addWidget(text_color_btn)

        slider.valueChanged.connect(lambda v: self.setWindowOpacity(v / 100.0))
        
        def change_bg_color():
            color = QColorDialog.getColor()
            if color.isValid():
                self.bg_color = f"rgba({color.red()}, {color.green()}, {color.blue()}, 200)"
                self.update_style()
                
        def change_text_color():
            color = QColorDialog.getColor()
            if color.isValid():
                self.text_color = color.name()
                self.update_style()
                
                self.text_area.selectAll()
                self.text_area.setTextColor(color)
                cursor = self.text_area.textCursor()
                cursor.clearSelection()
                self.text_area.setTextCursor(cursor)
                self.save_note()

        bg_color_btn.clicked.connect(change_bg_color)
        text_color_btn.clicked.connect(change_text_color)
        
        dialog.exec()

    def show_help(self):
        help_text = (
            "【极客便签使用手册】\n\n"
            "1. 全局唤醒：按 Ctrl + Alt + N 隐藏/显示\n"
            "2. 移动：按住空白处拖动\n"
            "3. 缩放：拖动右下角的隐形三角区\n"
            "4. 调透明度：按住 Ctrl + 滚轮\n"
            "5. 手动保存：Ctrl+S 或停笔 2 秒保存\n"
            f"6. 存档路径: 您的 '我的文档/GeekNote' 文件夹中"
        )
        QMessageBox.information(self, "使用帮助", help_text)

    def save_note(self):
        try:
            with open(self.save_file, "w", encoding="utf-8") as f:
                f.write(self.text_area.toHtml())
        except Exception as e:
            print(f"保存失败: {e}")

    def load_note(self):
        if os.path.exists(self.save_file):
            with open(self.save_file, "r", encoding="utf-8") as f:
                self.text_area.setHtml(f.read())

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        menu.setStyleSheet("QMenu { background-color: #333; color: white; border: 1px solid #555; }")
        
        tip_action = QAction("💡 全局唤醒: Ctrl + Alt + N", self)
        tip_action.setEnabled(False)
        menu.addAction(tip_action)
        
        menu.addSeparator()
        settings_action = menu.addAction("⚙ 设置 (颜色/透明度)")
        help_action = menu.addAction("❓ 帮助手册")
        menu.addSeparator()
        clear_action = menu.addAction("清空内容")
        save_action = menu.addAction("立即保存 (Ctrl+S)")
        menu.addSeparator()
        quit_action = menu.addAction("退出程序")
        
        action = menu.exec(event.globalPos())
        if action == quit_action:
            self.save_note()
            QApplication.quit()
        elif action == clear_action:
            self.text_area.clear()
        elif action == save_action:
            self.save_note()
        elif action == settings_action:
            self.open_settings()
        elif action == help_action:
            self.show_help()

    def keyPressEvent(self, event):
        if event.modifiers() == Qt.ControlModifier and event.key() == Qt.Key_S:
            self.save_note()
            event.accept()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.m_DragPosition = event.globalPosition().toPoint() - self.pos()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton:
            self.move(event.globalPosition().toPoint() - self.m_DragPosition)
            event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    note = ProStickyNote()
    note.show()
    sys.exit(app.exec())