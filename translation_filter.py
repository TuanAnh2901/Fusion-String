import json
import re
import argparse

# Parse arguments
parser = argparse.ArgumentParser(description="Filter tool_output.json for untranslated strings.")
parser.add_argument('--keep-chinese-only', action='store_true', help="Only keep strings containing Chinese characters (remove English/rubbish).")
parser.add_argument('--old-output', type=str, help="Path to old tool_output.json to compare and remove duplicate strings.")
parser.add_argument('--trash-file', type=str, default='trash_string.json', help="Path to trash_string.json to remove rubbish strings.")
args = parser.parse_args()

# Load dữ liệu
with open('tool_output.json', 'r', encoding='utf-8') as f:
    tool_data = json.load(f)  # Đây là list

with open('translation_strings.json', 'r', encoding='utf-8') as f:
    tstrings = json.load(f)   # Đây là dict

with open('translation_regexs.json', 'r', encoding='utf-8') as f:
    tregexs = json.load(f)    # Đây là dict

# Chuẩn bị tập hợp value đã dịch (sửa: dùng keys() để loại string gốc đã dịch)
existing_strs = set()
if isinstance(tstrings, dict):
    existing_strs.update(tstrings.keys())  # keys() thay vì values()
elif isinstance(tstrings, list):
    existing_strs.update(tstrings)
else:
    raise ValueError("Format file translation_strings không được hỗ trợ!")

# Chuẩn bị regex compile (sử dụng keys của tregexs)
regex_objs = [re.compile(rx) for rx in tregexs.keys()]

# Load old output nếu có
old_strs = set()
if args.old_output:
    with open(args.old_output, 'r', encoding='utf-8') as f:
        old_data = json.load(f)
    if isinstance(old_data, list):
        old_strs.update(item['value'] for item in old_data)
    elif isinstance(old_data, dict):
        old_strs.update(old_data.values())
    else:
        raise ValueError("Old output file must be a list or dict.")

# Load trash file nếu có (trash_string.json, loại strings rác exact match)
trash_strs = set()
try:
    with open(args.trash_file, 'r', encoding='utf-8') as f:
        trash_data = json.load(f)
    if isinstance(trash_data, list):
        trash_strs.update(trash_data)  # Nếu là list strings
    elif isinstance(trash_data, dict):
        trash_strs.update(trash_data.values())  # Nếu là dict, dùng values
    else:
        print(f"Warning: {args.trash_file} must be list or dict. Skipping.")
except FileNotFoundError:
    print(f"Warning: {args.trash_file} not found. Skipping trash filter.")

# Regex để kiểm tra ký tự Trung Quốc
chinese_regex = re.compile(r'[\u4e00-\u9fff]')

# Lọc chuỗi chưa dịch (result là dict với key=index, value=string)
result = {}
# Thêm vào phần lọc trong vòng lặp
for item in tool_data:
    k = item['index']
    v = item['value']
    
    # Debug: kiểm tra từng bước lọc
    if v in existing_strs:
        print(f"Skipped (already translated): {k} -> {v[:50]}...")
        continue
    if any(r.search(v) for r in regex_objs):
        print(f"Skipped (regex match): {k} -> {v[:50]}...")
        continue
    if v in old_strs:
        print(f"Skipped (old output): {k} -> {v[:50]}...")
        continue
    if v in trash_strs:
        print(f"Skipped (trash): {k} -> {v[:50]}...")  # Sẽ thấy dòng này
        continue
    if args.keep_chinese_only and not chinese_regex.search(v):
        print(f"Skipped (not Chinese): {k} -> {v[:50]}...")
        continue
    
    result[k] = v

# Lưu output
with open('filtered_tool_output.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print("Filtering done! Check filtered_tool_output.json")