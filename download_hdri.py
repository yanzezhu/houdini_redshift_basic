import os
import requests
import subprocess
import sys

BASE_DIR = "./hdri_lib"
HDRI_DIR = os.path.join(BASE_DIR, "hdri")
THUMB_DIR = os.path.join(BASE_DIR, "thumb")
DOWNLOAD_NUM = 100000

os.makedirs(HDRI_DIR, exist_ok=True)
os.makedirs(THUMB_DIR, exist_ok=True)

api_url = "https://api.polyhaven.com/assets?type=hdris"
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
print(f"success: get {len(resp)} HDRI assets list")
total = len(resp)
current = 0

total = min(total, DOWNLOAD_NUM)

for name, data in resp.items():
    current += 1
    if current > total:
        break
    print(f"[{current}/{total}] processing: {name}")
    
    #* I only want to download studio hdris, 
    #* you might want to comment this line, if you want to download all hdris
    if 'studio' not in name.lower():
        print(f"skip: {name}")
        continue
    

    # 下载缩略图
    thumb_url = data.get("thumbnail_url", "")
    should_download = True
    
    if thumb_url:
        thumb_path = None
        for ext in ['.png', '.jpg', '.jpeg']:
            test_path = os.path.join(THUMB_DIR, f"{name}{ext}")
            if os.path.exists(test_path):
                thumb_path = test_path
                break
        
        if not thumb_path:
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
        
        print(f"scene name: {data.get('name', name)}")
        if data.get('description'):
            print(f"description: {data.get('description', '')}")
        # print(f"缩略图路径: {os.path.abspath(thumb_path)}")
        
    hdri_path = os.path.join(HDRI_DIR, f"{name}.hdr")
    if not os.path.exists(hdri_path):
        try:
            files_api_url = f"https://api.polyhaven.com/files/{name}"
            files_response = requests.get(files_api_url, headers=headers)
            files_response.raise_for_status()
            files_data = files_response.json()
            
            # 尝试获取 4k hdr
            file_url = None
            resolution_used = None
            if "hdri" in files_data:
                if "4k" in files_data["hdri"] and "hdr" in files_data["hdri"]["4k"]:
                    file_url = files_data["hdri"]["4k"]["hdr"]["url"]
                    resolution_used = "4k"
            
            if file_url:
                f = requests.get(file_url, headers=headers)
                f.raise_for_status()
                open(hdri_path, "wb").write(f.content)
                # print(f"  已下载: {name}.hdr ({resolution_used})")
            else:
                print(f"   warning: {name} not found available HDR file")
        except requests.exceptions.RequestException as e:
            print(f"   error: download failed {name}: {e}")
        except KeyError as e:
            print(f"   error: parse file info failed {name}: {e}")
