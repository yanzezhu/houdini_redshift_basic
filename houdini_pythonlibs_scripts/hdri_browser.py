
import os
import hou
from PySide2 import QtWidgets, QtGui, QtCore
from functools import partial

HDRI_DIR = "/home/zhuy0f/Documents/assets/hdri_lib/hdri"
THUMB_DIR = "/home/zhuy0f/Documents/assets/hdri_lib/thumb"

class HDRIBrowser(QtWidgets.QDialog):
    def __init__(self):
        super(HDRIBrowser, self).__init__()

        self.setWindowTitle("HDRI Browser")
        self.resize(1000, 800)

        scroll = QtWidgets.QScrollArea()
        scroll.setWidgetResizable(True)

        container = QtWidgets.QWidget()
        grid = QtWidgets.QGridLayout(container)

        files = sorted(os.listdir(THUMB_DIR))
        row = 0
        col = 0

        for thumb in files:
            if not thumb.endswith(".png"):
                continue

            name = thumb.replace(".png", "")
            hdri_file = os.path.join(HDRI_DIR, name + ".hdr")

            if not os.path.exists(hdri_file):
                continue

            pix = QtGui.QPixmap(os.path.join(THUMB_DIR, thumb))
            pix = pix.scaled(180, 180, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)

            img_label = QtWidgets.QLabel()
            img_label.setPixmap(pix)

            btn = QtWidgets.QPushButton(name)
            # btn.clicked.connect(lambda _, f=hdri_file: self.load_hdri(f))
            btn.clicked.connect(partial(self.load_hdri, hdri_file))

            box = QtWidgets.QVBoxLayout()
            box.addWidget(img_label)
            box.addWidget(btn)

            w = QtWidgets.QWidget()
            w.setLayout(box)

            grid.addWidget(w, row, col)

            col += 1
            if col >= 4:
                col = 0
                row += 1

        scroll.setWidget(container)

        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(scroll)

    def load_hdri(self, hdri_path):
        print(f"loading HDRI: {hdri_path}")
        obj = hou.node("/obj")
        dome = obj.createNode("rslightdome::2.0")
        dome.parm("env_map").set(hdri_path)
        dome.moveToGoodPosition()
        hou.ui.displayMessage("已导入 HDRI:\n" + hdri_path)

def show_browser():
    win = HDRIBrowser()
    win.show()
    return win
