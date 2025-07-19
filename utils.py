import os
import base64

def scan_python_files(folder_path):
    py_files = []
    for root, _, files in os.walk(folder_path):
        for f in files:
            if f.endswith(".py"):
                py_files.append(os.path.join(root, f))
    return py_files

def image_to_base64(img_buffer):
    return base64.b64encode(img_buffer.read()).decode()
