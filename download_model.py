import os
import requests

# 配置目录
BASE_DIR = "./model_lib"
MODEL_DIR = os.path.join(BASE_DIR, "models")
THUMB_DIR = os.path.join(BASE_DIR, "thumb")
DOWNLOAD_NUM = 100000

# 模型格式优先级
# 支持的格式：usd, fbx, blend, gltf
# 例如，如果想优先下载fbx格式，可以改为: ["fbx", "usd", "blend", "gltf"]
MODEL_FORMATS = ["fbx", "gltf"]
# 分辨率优先级
# 支持的分辨率：4k, 2k, 1k
# 例如，如果想优先下载2k分辨率，可以改为: ["2k", "4k", "1k"]
RESOLUTIONS = ["4k", "2k", "1k"]

os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(THUMB_DIR, exist_ok=True)

# 获取模型列表
api_url = "https://api.polyhaven.com/assets?type=models"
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
print(f"success: get {len(resp)} model assets list")
total = len(resp)
current = 0

total = min(total, DOWNLOAD_NUM)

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
        
        print(f"  scene name: {data.get('name', name)}")
        if data.get('description'):
            print(f"  description: {data.get('description', '')[:100]}...")
    
    # 下载模型文件
    model_downloaded = False
    model_path = None
    format_used = None
    resolution_used = None
    
    # 检查是否已经下载了模型文件
    for model_format in MODEL_FORMATS:
        for resolution in RESOLUTIONS:
            # 尝试多种可能的文件名格式
            possible_names = []
            if model_format == "usd":
                possible_names = [
                    f"{name}_{resolution}.usdc",
                    f"{name}_{resolution}.usd",
                    f"{name}.usdc",
                    f"{name}.usd"
                ]
            elif model_format == "fbx":
                possible_names = [
                    f"{name}_{resolution}.fbx",
                    f"{name}.fbx"
                ]
            elif model_format == "blend":
                possible_names = [
                    f"{name}_{resolution}.blend",
                    f"{name}.blend"
                ]
            elif model_format == "gltf":
                possible_names = [
                    f"{name}_{resolution}.gltf",
                    f"{name}_{resolution}.glb",
                    f"{name}.gltf",
                    f"{name}.glb"
                ]
            else:
                continue
            
            for possible_name in possible_names:
                test_path = os.path.join(MODEL_DIR, possible_name)
                if os.path.exists(test_path):
                    model_path = test_path
                    format_used = model_format
                    resolution_used = resolution
                    model_downloaded = True
                    break
            
            if model_downloaded:
                break
        
        if model_downloaded:
            break
    
    if not model_downloaded:
        try:
            files_api_url = f"https://api.polyhaven.com/files/{name}"
            files_response = requests.get(files_api_url, headers=headers)
            files_response.raise_for_status()
            files_data = files_response.json()
            
            # 尝试下载模型文件，按照优先级顺序
            file_url = None
            for model_format in MODEL_FORMATS:
                if model_format not in files_data:
                    continue
                
                for resolution in RESOLUTIONS:
                    if resolution not in files_data[model_format]:
                        continue
                    
                    format_data = files_data[model_format][resolution]
                    if model_format not in format_data:
                        continue
                    
                    model_file_info = format_data[model_format]
                    if "url" in model_file_info:
                        file_url = model_file_info["url"]
                        format_used = model_format
                        resolution_used = resolution
                        break
                
                if file_url:
                    break
            
            if file_url:
                # 从URL中提取文件名
                filename = os.path.basename(file_url.split('?')[0])  # 移除URL参数
                if not filename:
                    # 如果无法从URL提取，则手动构造
                    if format_used == "usd":
                        file_ext = ".usdc"
                    elif format_used == "fbx":
                        file_ext = ".fbx"
                    elif format_used == "blend":
                        file_ext = ".blend"
                    elif format_used == "gltf":
                        file_ext = ".gltf"
                    else:
                        file_ext = ""
                    filename = f"{name}_{resolution_used}{file_ext}"
                
                model_path = os.path.join(MODEL_DIR, filename)
                
                f = requests.get(file_url, headers=headers)
                f.raise_for_status()
                open(model_path, "wb").write(f.content)
                print(f"  downloaded model: {filename} ({format_used} format, {resolution_used})")
            else:
                print(f"  warning: {name} not found available model file")
        except requests.exceptions.RequestException as e:
            print(f"  error: download failed {name}: {e}")
        except KeyError as e:
            print(f"  error: parse file info failed {name}: {e}")
    else:
        print(f"  model already exists: {os.path.basename(model_path)} ({format_used}, {resolution_used})")

print(f"\nsuccess: completed processing {current} models")

