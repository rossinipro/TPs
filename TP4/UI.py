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

DEFAULT_PRESETS = [1, 5]
BOWLING = [7, 8]
BASKETBALL = [1, 5]
SOCCER = [3, 1]
PINGPONG = [1, 6]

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

    def read_presets(self): #read presets before build ui
        if cmds.objExists(NODE):
            presets_string = cmds.getAttr(f"{NODE}.{ATTR}")
            presets_array = json.loads(presets_string)
            return presets_array
        return DEFAULT_PRESETS
    
    def create_ui(self):

        # -- Create Widgets --
        self.initial_height_spinbox, self.initial_height_slider = self.create_param(1, 10, 10)
        self.ball_weight_spinbox, self.ball_weight_slider = self.create_param(1, 10, 1)
        self.initial_speed_spinbox, self.initial_speed_slider = self.create_param(1, 10, 1)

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
        for value in self.presets:
            button = QPushButton(f"{value:g}")
            button.clicked.connect(lambda checked=False, v=value: self.on_preset_clicked(v))
            presets_layout.addWidget(button)

    def on_preset_clicked(self, value):
        self.initial_height_spinbox.setValue(value)
        self.ball_weight_spinbox.setValue(value)
        self.initial_speed_spinbox.setValue(value)
        self.do_animation()

    
    def do_animation(self):
        animator.ball_animation(self)