from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QFormLayout,
    QPushButton,
    QGroupBox,
    QSpinBox,
    QSlider,
    QCheckBox,
    QHBoxLayout
)

import json
from shiboken6 import wrapInstance #used to wrap tool in maya
import maya.OpenMayaUI as omui
import maya.cmds as cmds


import animator
import importlib
importlib.reload(animator)

PRESETS = {
    "Bowling": [7, 8],
    "Basketball": [1, 5],
    "Soccer": [3, 1],
    "Ping Pong": [1, 6]
}

NODE = "presets_node"
ATTR = "presets"

# Get Maya main window
def maya_main_window():
    main_window = omui.MQtUtil.mainWindow()
    return wrapInstance(int(main_window), QWidget)


class BounceBallAnimation(QWidget):

    def __init__(self):
        super().__init__(maya_main_window())
        self.setWindowFlags(Qt.Window)
        self.setWindowTitle("Bouncy Ball Generator")
        self.setMinimumWidth(300)
        self.presets = self.read_presets()
        self.create_ui()
        self.apply_stylesheet()

    def read_presets(self): #read presets before build ui
        if cmds.objExists(NODE):
            presets_string = cmds.getAttr(f"{NODE}.{ATTR}")
            presets_array = json.loads(presets_string)
            return presets_array
        return PRESETS
    
    def create_ui(self):

        # -- Create Widgets --
        self.initial_height_spinbox, self.initial_height_slider = self.create_param(1, 10, 10)
        self.ball_weight_spinbox, self.ball_weight_slider = self.create_param(1, 10, 1)
        self.initial_speed_spinbox, self.initial_speed_slider = self.create_param(1, 10, 5)

        self.horizontal_movement_checkbox = QCheckBox("Add horizontal movement")
        self.horizontal_movement_checkbox.setChecked(False)
        self.horizontal_movement_checkbox.clicked.connect(lambda: self.do_animation())

        self.squash_stretch_checkbox = QCheckBox("Enable Squash and Stretch")
        self.squash_stretch_checkbox.setChecked(False)
        self.squash_stretch_checkbox.clicked.connect(lambda: self.do_animation())

        # -- Create Layout --
        # Settings group
        main_layout = QVBoxLayout(self)

        settings_group = QGroupBox("Ball Properties")
        settings_layout = QFormLayout(settings_group)

        settings_layout.addRow("Initial Height", self.initial_height_spinbox)
        settings_layout.addRow("", self.initial_height_slider)

        settings_layout.addRow("Ball Weight", self.ball_weight_spinbox)
        settings_layout.addRow("", self.ball_weight_slider)

        settings_layout.addRow("Initial Speed", self.initial_speed_spinbox)
        settings_layout.addRow("", self.initial_speed_slider)
        
        # Animation group
        animation_group = QGroupBox("Animation Settings")
        animation_layout = QFormLayout(animation_group)

        animation_layout.addRow(self.horizontal_movement_checkbox)
        animation_layout.addRow(self.squash_stretch_checkbox)

        #Presets group
        presets_group = QGroupBox("Presets")
        presets_layout = QHBoxLayout(presets_group)
        self.refresh_presets(presets_layout)

        # Add everything to main layout
        main_layout.addWidget(settings_group)
        main_layout.addWidget(animation_group)
        main_layout.addWidget(presets_group)


    def create_param(self, rangemin, rangemax, default):

        self.spinbox = QSpinBox()
        self.spinbox.setRange(rangemin, rangemax)
        self.spinbox.setValue(default)

        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(rangemin, rangemax)
        self.slider.setValue(default)

        # Synchronize slider and spinbox
        self.spinbox.valueChanged.connect(self.slider.setValue)
        self.spinbox.valueChanged.connect(lambda: self.do_animation())
        self.slider.valueChanged.connect(self.spinbox.setValue)
        self.slider.valueChanged.connect(lambda: self.do_animation())

        return self.spinbox, self.slider

    def refresh_presets(self, presets_layout): #build based on presets read from node
        for name, values in PRESETS.items():
            button = QPushButton(name)
            button.clicked.connect(lambda checked=False, v=values: self.on_preset_clicked(v))
            presets_layout.addWidget(button)

    def on_preset_clicked(self, values):
        self.ball_weight_spinbox.setValue(values[0])
        self.initial_speed_spinbox.setValue(values[1])
        self.do_animation()
    
    def do_animation(self):
        animator.ball_animation(self)

    def on_value_typed(self, value):
        if value > self.scale_max:
            self.scale_max = value
        if value < self.scale_min:
            self.scale_min = value

    def apply_stylesheet(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #292929;
                color: #eeeeee;
                font-size: 12px;
            }

            QGroupBox {
                border: 1px solid #505050;
                border-radius: 6px;
                margin-top: 12px;
                padding: 12px;
                font-weight: bold;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }

            QPushButton {
                background-color: #454545;
                border: 1px solid #606060;
                border-radius: 4px;
                padding: 7px;
            }

            QPushButton:hover {
                background-color: #606060;
            }

            QPushButton:pressed {
                background-color: #777777;
            }

            QSpinBox {
                background-color: #383838;
                border: 1px solid #555555;
                border-radius: 3px;
                padding: 4px;
            }

            QSlider::groove:horizontal {
                background-color: #505050;
                height: 5px;
                border-radius: 2px;
            }

            QSlider::handle:horizontal {
                background-color: #65a9e8;
                width: 13px;
                margin: -5px 0;
                border-radius: 6px;
            }

            QCheckBox {
                spacing: 8px;
            }
        """)

    def showEvent(self, event): # open chunk for ctrl+z when window opens
        super().showEvent(event)
        cmds.undoInfo(openChunk=True, chunkName="UndoWholeSession")

    def closeEvent(self, event): # close chunk for ctrl+z when window closes
        cmds.undoInfo(closeChunk=True, chunkName="UndoWholeSession")
        super().closeEvent(event)