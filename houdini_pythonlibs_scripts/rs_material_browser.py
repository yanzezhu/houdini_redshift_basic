import os
import hou
from PySide2 import QtWidgets, QtGui, QtCore
from functools import partial

BASE_DIR = "/home/zhuy0f/Documents/assets/texture_lib"
TEX_ROOT  = os.path.join(BASE_DIR, "textures")
THUMB_DIR = os.path.join(BASE_DIR, "thumb")

class MaterialBrowser(QtWidgets.QDialog):
    def __init__(self):
        super(MaterialBrowser, self).__init__()

        self.setWindowTitle("Redshift Material Browser")
        self.resize(1100, 900)

        scroll = QtWidgets.QScrollArea()
        scroll.setWidgetResizable(True)
        container = QtWidgets.QWidget()
        grid = QtWidgets.QGridLayout(container)

        thumbs = sorted(os.listdir(THUMB_DIR))
        row = 0
        col = 0

        for thumb in thumbs:
            if not thumb.lower().endswith((".png", ".jpg")):
                continue
            
            mat_name = os.path.splitext(thumb)[0]
            folder   = os.path.join(TEX_ROOT, mat_name)

            if not os.path.isdir(folder):
                continue

            pix = QtGui.QPixmap(os.path.join(THUMB_DIR, thumb))
            pix = pix.scaled(200, 200, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)

            img = QtWidgets.QLabel()
            img.setPixmap(pix)

            btn = QtWidgets.QPushButton(mat_name)
            btn.clicked.connect(partial(self.build_material, folder, mat_name))

            box = QtWidgets.QVBoxLayout()
            box.addWidget(img)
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

    def find_map(self, folder, keyword):
        for f in os.listdir(folder):
            if keyword in f.lower() and f.lower().endswith(".png"):
                return os.path.join(folder, f)
        return None

    def build_material(self, folder, name):

        shop = hou.node("/shop")
        if shop is None:
            shop = hou.node("/").createNode("shop")

        # -----------------------------
        # 创建材质网络：/shop/<name>
        # -----------------------------
        rsnet = shop.node(name)
        if rsnet is None:
            rsnet = shop.createNode("redshift_vopnet", name)

        # -----------------------------
        # 创建 rsMaterial
        # -----------------------------
        mat = rsnet.createNode("redshift::Material", f"{name}_mat")

        # -----------------------------
        # 查找贴图
        # -----------------------------
        diff  = self.find_map(folder, "diff")
        rough = self.find_map(folder, "rough")
        normal = self.find_map(folder, "nor")
        disp  = self.find_map(folder, "disp")
        ao    = self.find_map(folder, "ao")
        arm   = self.find_map(folder, "arm")

        # -----------------------------
        # Diffuse
        # -----------------------------
        if diff:
            tex = rsnet.createNode("redshift::TextureSampler", f"{name}_diff_tex")
            tex.parm("tex0").set(diff)
            mat.setInput(0, tex)

        # -----------------------------
        # Roughness
        # -----------------------------
        if rough:
            tex = rsnet.createNode("redshift::TextureSampler", f"{name}_rough_tex")
            tex.parm("tex0").set(rough)
            mat.setInput(7, tex)

        # -----------------------------
        # Normal → Bump Map node
        # -----------------------------
        if normal:
            tex = rsnet.createNode("redshift::TextureSampler", f"{name}_normal_tex")
            tex.parm("tex0").set(normal)

            bump = rsnet.createNode("redshift::BumpMap", f"{name}_bump")
            bump.setInput(0, tex)

            # Overall → Bump Input = index 52
            mat.setInput(52, bump)

        # -----------------------------
        # Displacement
        # -----------------------------
        if disp:
            tex = rsnet.createNode("redshift::TextureSampler", f"{name}_disp_tex")
            tex.parm("tex0").set(disp)
            mat.setInput(36, tex) 

        # -----------------------------
        # AO / ARM remain unconnected
        # -----------------------------
        if ao:
            tex = rsnet.createNode("redshift::TextureSampler", f"{name}_ao_tex")
            tex.parm("tex0").set(ao)

        if arm:
            tex = rsnet.createNode("redshift::TextureSampler", f"{name}_arm_tex")
            tex.parm("tex0").set(arm)

        # -----------------------------
        # 输出到 Surface 端口
        # -----------------------------
        out = rsnet.node("redshift_material1")
        if out:
            out.setInput(0, mat)

        rsnet.layoutChildren()
        hou.ui.displayMessage(f"已导入材质：{name}")

def show_browser():
    win = MaterialBrowser()
    win.show()
    return win
