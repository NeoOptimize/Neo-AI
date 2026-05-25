import os
import sys

def replace_case_preserving(text):
    # Replaces neo with neo preserving case
    text = text.replace("NEO", "NEO")
    text = text.replace("Neo", "Neo")
    text = text.replace("neo", "neo")
    text = text.replace("OpenNeo", "OpenNeo")
    text = text.replace("openneo", "openneo")
    text = text.replace("open-neo", "open-neo")
    return text

def is_binary(file_path):
    try:
        with open(file_path, 'tr') as check_file:
            check_file.read(1024)
            return False
    except UnicodeDecodeError:
        return True

def rebrand_directory(root_dir):
    print(f"Starting rebranding in: {root_dir}")
    
    # Process files
    for dirpath, dirnames, filenames in os.walk(root_dir, topdown=False):
        # Skip .git
        if '.git' in dirpath:
            continue
            
        for filename in filenames:
            file_path = os.path.join(dirpath, filename)
            
            # Skip if binary
            if not is_binary(file_path):
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    new_content = replace_case_preserving(content)
                    
                    if new_content != content:
                        with open(file_path, 'w', encoding='utf-8') as f:
                            f.write(new_content)
                except Exception as e:
                    print(f"Failed to process content of {file_path}: {e}")

            # Rename file if needed
            new_filename = replace_case_preserving(filename)
            if new_filename != filename:
                new_file_path = os.path.join(dirpath, new_filename)
                os.rename(file_path, new_file_path)

        # Rename directory if needed
        for dirname in dirnames:
            if '.git' in dirname:
                continue
            new_dirname = replace_case_preserving(dirname)
            if new_dirname != dirname:
                old_dir_path = os.path.join(dirpath, dirname)
                new_dir_path = os.path.join(dirpath, new_dirname)
                os.rename(old_dir_path, new_dir_path)

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "."
    rebrand_directory(target)
    print("Rebranding complete.")
