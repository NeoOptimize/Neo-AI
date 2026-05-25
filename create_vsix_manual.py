#!/usr/bin/env python3
"""
Manual VSIX Packager for Neo AI Extension
Workaround for vsce/undici Node.js 18 compatibility issues
"""

import json
import os
import shutil
import zipfile
from pathlib import Path
import hashlib

def create_vsix_package(extension_dir, output_file):
    """Create a VSIX package from extension files"""
    
    extension_dir = Path(extension_dir)
    
    # Read package.json to get metadata
    package_json_path = extension_dir / "package.json"
    with open(package_json_path, 'r') as f:
        package = json.load(f)
    
    publisher = package.get('publisher', 'neo')
    name = package.get('name', 'neo-ai-assistant')
    version = package.get('version', '2.0.0')
    
    # Create VSIX filename
    vsix_filename = f"{publisher}.{name}-{version}.vsix"
    output_path = Path(output_file) if output_file else extension_dir / vsix_filename
    
    print(f"Creating VSIX package: {output_path}")
    print(f"Publisher: {publisher}, Name: {name}, Version: {version}")
    
    # Create temporary directory for VSIX contents
    vsix_temp = extension_dir / ".vsix_temp"
    if vsix_temp.exists():
        shutil.rmtree(vsix_temp)
    vsix_temp.mkdir()
    
    try:
        # Create extension directory in VSIX
        ext_dir = vsix_temp / "extension"
        ext_dir.mkdir()
        
        # Copy files - directly include everything except node_modules
        file_count = 0
        excluded_dirs = {'node_modules', '.git', '__pycache__', '.vsix_temp'}
        excluded_files = {'.vscodeignore'}
        
        for file_path in extension_dir.rglob('*'):
            if file_path.is_file():
                # Skip excluded directories and files
                if any(part in file_path.parts for part in excluded_dirs):
                    continue
                if file_path.name.startswith('.') and file_path.name not in excluded_files:
                    continue
                
                rel_path = file_path.relative_to(extension_dir)
                dest_path = ext_dir / rel_path
                dest_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(file_path, dest_path)
                file_count += 1
                if file_count <= 50:  # Print first 50 files
                    print(f"  ✓ Included: {rel_path}")
                elif file_count == 51:
                    print(f"  ... and {file_count - 50} more files")
        
        # Create [Content_Types].xml
        content_types_xml = """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="js" ContentType="application/octet-stream"/>
  <Default Extension="json" ContentType="application/json"/>
  <Default Extension="md" ContentType="text/markdown"/>
  <Default Extension="ts" ContentType="text/plain"/>
  <Default Extension="d.ts" ContentType="text/plain"/>
  <Override PartName="/extension/package.json" ContentType="application/json"/>
</Types>
"""
        (vsix_temp / "[Content_Types].xml").write_text(content_types_xml)
        
        # Create .vsix file (which is a ZIP)
        print(f"\nZipping {file_count} files into VSIX package...")
        with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as vsix:
            for file_path in vsix_temp.rglob('*'):
                if file_path.is_file():
                    arcname = str(file_path.relative_to(vsix_temp))
                    vsix.write(file_path, arcname)
        
        print(f"\n✅ VSIX package created successfully!")
        print(f"📦 Output: {output_path}")
        print(f"📊 Size: {output_path.stat().st_size / 1024:.1f} KB")
        
        # Generate SHA1 hash for verification
        sha1_hash = hashlib.sha1()
        with open(output_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                sha1_hash.update(chunk)
        print(f"🔐 SHA1: {sha1_hash.hexdigest()}")
        
        return str(output_path)
        
    finally:
        # Cleanup temporary directory
        if vsix_temp.exists():
            shutil.rmtree(vsix_temp)

if __name__ == "__main__":
    import sys
    
    extension_path = "/home/zenthralix/neo-ai/vscode-extension"
    output_file = None
    
    if len(sys.argv) > 1:
        extension_path = sys.argv[1]
    if len(sys.argv) > 2:
        output_file = sys.argv[2]
    
    vsix_path = create_vsix_package(extension_path, output_file)
    print(f"\n✅ Ready to install: {vsix_path}")
