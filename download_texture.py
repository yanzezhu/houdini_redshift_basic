import os
import requests

# 配置目录
BASE_DIR = "./texture_lib"
TEXTURE_DIR = os.path.join(BASE_DIR, "textures")
THUMB_DIR = os.path.join(BASE_DIR, "thumb")
DOWNLOAD_NUM = 100000

# 纹理格式优先级
TEXTURE_FORMATS = ["png", "jpg","exr"]

# 分辨率优先级
# 支持的分辨率：8k, 4k, 2k, 1k
# 如果想优先下载4k分辨率，可以改为: ["4k", "8k", "2k", "1k"]
RESOLUTIONS = ["4k", "2k", "1k"]

# Redshift
# - Diffuse: 基础颜色/漫反射贴图
# - nor_gl: OpenGL法线贴图（Houdini使用OpenGL，优先于nor_dx）
# - arm: 组合贴图（R=AO环境光遮蔽, G=Roughness粗糙度, B=Metalness金属度）
# - Rough: 单独的粗糙度贴图（如果arm不可用，作为备选）
# - AO: 单独的环境光遮蔽贴图（如果arm不可用，作为备选）
# - Displacement: 位移贴图
TEXTURE_TYPES = ["Diffuse", "nor_gl", "arm", "Rough", "AO", "Displacement"]

os.makedirs(TEXTURE_DIR, exist_ok=True)
os.makedirs(THUMB_DIR, exist_ok=True)

# 获取材质列表
api_url = "https://api.polyhaven.com/assets?type=textures"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}
response = requests.get(api_url, headers=headers)

# 检查响应状态码
if response.status_code != 200:
    print(f"error: API return status code {response.status_code}")
    print(f"error: API response content {response.text[:500]}")
    raise Exception(f"error: API request failed, status code: {response.status_code}")

resp = response.json()
print(f"success: get {len(resp)} texture assets list")
total = len(resp)
current = 0

total = min(total, DOWNLOAD_NUM)

def download_texture(url, save_path, texture_name):
    """下载单个纹理文件"""
    try:
        f = requests.get(url, headers=headers)
        f.raise_for_status()
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        with open(save_path, "wb") as file:
            file.write(f.content)
        return True
    except requests.exceptions.RequestException as e:
        print(f"      error: download failed {texture_name}: {e}")
        return False

def check_texture_exists(material_dir, filename):
    """检查纹理文件是否已经存在"""
    file_path = os.path.join(material_dir, filename)
    return os.path.exists(file_path)

for name, data in resp.items():
    current += 1
    if current > total:
        break
    print(f"[{current}/{total}] processing: {name}")
    
    # 下载缩略图
    thumb_url = data.get("thumbnail_url", "")
    
    if thumb_url:
        thumb_path = None
        for ext in ['.png', '.jpg', '.jpeg']:
            test_path = os.path.join(THUMB_DIR, f"{name}{ext}")
            if os.path.exists(test_path):
                thumb_path = test_path
                break
        
        if not thumb_path:
            try:
                t = requests.get(thumb_url, headers=headers)
                t.raise_for_status()
                
                content_type = t.headers.get('Content-Type', '').lower()
                if 'png' in content_type:
                    ext = '.png'
                elif 'jpeg' in content_type or 'jpg' in content_type:
                    ext = '.jpg'
                else:
                    content_start = t.content[:4]
                    if content_start.startswith(b'\x89PNG'):
                        ext = '.png'
                    elif content_start.startswith(b'\xff\xd8\xff'):
                        ext = '.jpg'
                    else:
                        if thumb_url.lower().endswith('.jpg') or thumb_url.lower().endswith('.jpeg'):
                            ext = '.jpg'
                        else:
                            ext = '.png'
                
                thumb_path = os.path.join(THUMB_DIR, f"{name}{ext}")
                open(thumb_path, "wb").write(t.content)
                print(f"  downloaded thumbnail: {name}{ext}")
            except requests.exceptions.RequestException as e:
                print(f"  warning: failed to download thumbnail for {name}: {e}")
        
        print(f"  texture name: {data.get('name', name)}")
        if data.get('description'):
            print(f"  description: {data.get('description', '')[:100]}...")
    
    # 获取材质文件信息
    try:
        files_api_url = f"https://api.polyhaven.com/files/{name}"
        files_response = requests.get(files_api_url, headers=headers)
        files_response.raise_for_status()
        files_data = files_response.json()
        
        downloaded_count = 0
        skipped_count = 0
        
        # 创建材质目录
        material_dir = os.path.join(TEXTURE_DIR, name)
        
        # 遍历每种贴图类型
        for texture_type in TEXTURE_TYPES:
            if texture_type not in files_data:
                continue
            
            # 尝试下载，按照优先级顺序
            file_url = None
            format_used = None
            resolution_used = None
            
            for texture_format in TEXTURE_FORMATS:
                if texture_format not in ["exr", "png", "jpg"]:
                    continue
                
                for resolution in RESOLUTIONS:
                    if resolution not in files_data[texture_type]:
                        continue
                    
                    resolution_data = files_data[texture_type][resolution]
                    if texture_format not in resolution_data:
                        continue
                    
                    texture_info = resolution_data[texture_format]
                    if "url" in texture_info:
                        file_url = texture_info["url"]
                        format_used = texture_format
                        resolution_used = resolution
                        break
                
                if file_url:
                    break
            
            if file_url:
                # 从URL中提取文件名
                filename = os.path.basename(file_url.split('?')[0])
                if not filename:
                    filename = f"{name}_{texture_type}_{resolution_used}.{format_used}"
                
                save_path = os.path.join(material_dir, filename)
                
                # 检查文件是否已存在
                if check_texture_exists(material_dir, filename):
                    skipped_count += 1
                    continue
                
                if download_texture(file_url, save_path, filename):
                    downloaded_count += 1
                    print(f"    downloaded: {texture_type} ({resolution_used}, {format_used.upper()})")
            else:
                print(f"    warning: {texture_type} not available for {name}")
        
        if downloaded_count > 0:
            print(f"  summary: downloaded {downloaded_count} textures")
        if skipped_count > 0:
            print(f"  summary: skipped {skipped_count} textures (already exist)")
            
    except requests.exceptions.RequestException as e:
        print(f"  error: failed to get file info for {name}: {e}")
    except KeyError as e:
        print(f"  error: parse file info failed {name}: {e}")
    except Exception as e:
        print(f"  error: unexpected error for {name}: {e}")

print(f"\nsuccess: completed processing {current} textures")

