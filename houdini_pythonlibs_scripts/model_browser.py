import os
import hou
from PySide2 import QtWidgets, QtGui, QtCore
from functools import partial

MODEL_DIR = "/home/zhuy0f/Documents/assets/model_lib/models"
THUMB_DIR = "/home/zhuy0f/Documents/assets/model_lib/thumb"

class ModelBrowser(QtWidgets.QDialog):
    def __init__(self):
        super(ModelBrowser, self).__init__()

        self.setWindowTitle("Model Browser")
        self.resize(1000, 800)

        scroll = QtWidgets.QScrollArea()
        scroll.setWidgetResizable(True)

        container = QtWidgets.QWidget()
        grid = QtWidgets.QGridLayout(container)

        print("THUMB_DIR:", THUMB_DIR)
        print("Exists:", os.path.exists(THUMB_DIR))
        print("Files:", os.listdir(THUMB_DIR) if os.path.exists(THUMB_DIR) else "DIR MISSING")

        files = sorted(os.listdir(THUMB_DIR)) if os.path.exists(THUMB_DIR) else []
        row = 0
        col = 0

        for thumb in files:
            if not thumb.lower().endswith((".png", ".jpg", ".jpeg")):
                continue

            name = os.path.splitext(thumb)[0]

            model_file = self.find_model_file(name)
            if not model_file:
                continue

            pix = QtGui.QPixmap(os.path.join(THUMB_DIR, thumb))
            pix = pix.scaled(180, 180, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)

            img_label = QtWidgets.QLabel()
            img_label.setPixmap(pix)

            btn = QtWidgets.QPushButton(name)
            btn.clicked.connect(partial(self.load_model, model_file))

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

    def find_model_file(self, name):
        files = os.listdir(MODEL_DIR)
        for f in files:
            low = f.lower()
            if name.lower() in low and low.endswith(("usd", "usdc", "fbx", "obj", "glb")):
                return os.path.join(MODEL_DIR, f)

        return None


    def load_model(self, model_path):
        obj = hou.node("/obj")
        geo = obj.createNode("geo", node_name=os.path.basename(model_path).split(".")[0])
        file_node = geo.createNode("file")
        file_node.parm("file").set(model_path)

        del_node = geo.createNode("attribdelete")
        del_node.setInput(0, file_node)

        file_node.moveToGoodPosition()
        del_node.moveToGoodPosition()

        hou.ui.displayMessage("loaded:\n" + model_path)

def show_browser():
    win = ModelBrowser()
    win.show()
    return win
