# houdini 材质模型hdri插件

包括：
1. 从 Poly Haven API 自动下载 3D 模型、HDRI 和纹理资源到本地
2. houdini插件（模型浏览器，HDRI 浏览器，Redshift 材质浏览器）浏览所有已下载的 3D 模型/材质/hdri，并一键导入到场景中。

### 模型浏览器

**功能：**
- 网格视图显示所有模型的缩略图
- 点击模型名称按钮即可自动在/obj/下创建 File 节点并加载模型
- 支持 FBX、GLTF、USD 等格式
![模型浏览器](houdini_pythonlibs_scripts/fig/model.png)

### HDRI 浏览器

HDRI 浏览器用于浏览和导入环境贴图，自动创建 Redshift Dome Light。


**功能：**
- 可视化浏览所有 HDRI 资源
- 点击即可创建 Redshift Dome Light 并加载 HDRI
![HDRI 浏览器](houdini_pythonlibs_scripts/fig/hdri.png)

### Redshift 材质浏览器

材质浏览器用于浏览纹理资源并自动创建完整的 Redshift 材质网络。


**功能：**
- 浏览所有纹理材质
- 自动识别并连接贴图类型：
  - **Diffuse**：基础颜色贴图
  - **Normal**：法线贴图（通过 Bump Map 节点）
  - **Roughness**：粗糙度贴图
  - **AO**：环境光遮蔽贴图
  - **ARM**：组合贴图（AO + Roughness + Metalness）
  - **Displacement**：位移贴图
- 在/shop/下自动创建完整的 Redshift VOP材质网络
![材质浏览器](houdini_pythonlibs_scripts/fig/material.png)



## 📁 项目结构

```
assets/
├── download_model.py          # 模型下载脚本
├── download_hdri.py           # HDRI 下载脚本
├── download_texture.py        # 纹理下载脚本
├── model_lib/                 # 模型资源库
│   ├── models/               # 模型文件
│   └── thumb/                # 模型缩略图
├── hdri_lib/                  # HDRI 资源库
│   ├── hdri/                 # HDRI 文件
│   └── thumb/                # HDRI 缩略图
├── texture_lib/               # 纹理资源库
│   ├── textures/             # 纹理文件
│   └── thumb/                # 纹理缩略图
└── houdini_pythonlibs_scripts/ # Houdini 集成脚本
    ├── model_browser.py      # 模型浏览器
    ├── hdri_browser.py        # HDRI 浏览器
    ├── rs_material_browser.py # Redshift 材质浏览器
    └── fig/                   # 示例图片
        ├── toolshelf.png
        ├── model.png
        ├── hdri.png
        └── material.png
```

## 🚀 快速开始

### 1. 下载资源

#### 下载模型
```bash
python download_model.py
```

脚本会自动：
- 从 Poly Haven API 获取模型列表
- 下载模型文件（优先 FBX、GLTF 格式）
- 下载对应的缩略图
- 支持多种分辨率（4K、2K、1K）

#### 下载 HDRI
```bash
python download_hdri.py
```

脚本会自动：
- 下载工作室类型的 HDRI（可修改脚本下载所有类型）
- 下载 4K 分辨率的 HDR 文件
- 下载对应的缩略图

#### 下载纹理
```bash
python download_texture.py
```

脚本会自动：
- 下载多种贴图类型（Diffuse、Normal、Roughness、AO、ARM、Displacement）
- 支持多种格式（PNG、EXR、JPG）
- 支持多种分辨率（4K、2K、1K）
- 自动组织纹理文件到对应目录

### 2. 配置 Houdini 集成

#### 安装脚本

1. 将 `houdini_pythonlibs_scripts` 目录下的脚本复制到 Houdini 的 Python 库目录：
   ```bash
   cp -r houdini_pythonlibs_scripts/* ~/houdini20.5/python3.11libs/
   ```

   **注意**：`python3.11libs` 中的 `3.11` 应该与您的 Houdini Python 版本一致；`houdini20.5`中的20.5应该与你的houdini版本一致。可以在 Houdini 的 Python Shell 中运行：
   ```python
   import sys
   print(sys.version)
   ```
    查看 Houdini Python 版本。

#### 修改路径配置

在浏览器脚本中修改资源路径（根据您的实际路径调整）：

- `hdri_browser.py`：修改 `HDRI_DIR` 和 `THUMB_DIR`
- `model_browser.py`：修改 `MODEL_DIR` 和 `THUMB_DIR`
- `rs_material_browser.py`：修改 `BASE_DIR` 和 `THUMB_DIR`

#### 创建工具架工具

在 Houdini 中创建新的工具架工具（Shelf Tool），分别添加以下脚本：

**HDRI 浏览器：**
```python
import hdri_browser
hdri_browser.show_browser()
```

**模型浏览器：**
```python
import model_browser
model_browser.show_browser()
```

**Redshift 材质浏览器：**
```python
import rs_material_browser
rs_material_browser.show_browser()
```

工具架配置示例：

![工具架配置](houdini_pythonlibs_scripts/fig/toolshelf.png)


## ⚙️ 配置选项

### 模型下载配置

在 `download_model.py` 中可以调整：

- `MODEL_FORMATS`：模型格式优先级（如 `["fbx", "gltf", "usd"]`）
- `RESOLUTIONS`：分辨率优先级（如 `["4k", "2k", "1k"]`）
- `DOWNLOAD_NUM`：下载数量限制

### HDRI 下载配置

在 `download_hdri.py` 中可以调整：

- 修改第 42 行的过滤条件来下载所有 HDRI 或特定类型
- `DOWNLOAD_NUM`：下载数量限制

### 纹理下载配置

在 `download_texture.py` 中可以调整：

- `TEXTURE_FORMATS`：纹理格式优先级（如 `["png", "exr", "jpg"]`）
- `RESOLUTIONS`：分辨率优先级（如 `["4k", "2k", "1k"]`）
- `TEXTURE_TYPES`：需要下载的贴图类型列表
- `DOWNLOAD_NUM`：下载数量限制


## 📄 许可证

本项目使用的资源来自 [Poly Haven](https://polyhaven.com/)，请遵循 Poly Haven 的许可证要求。

需要安装sidefx labs，因为导入模型时我们需要设置一个labs auto uv节点。

Tested on Ubuntu22.04, Houdini 20.5.684, redshift houdini 20.5.684, sidefx labs 20.5.684
