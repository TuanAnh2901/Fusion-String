import json

# Load stringliteral.json từ output của Il2CppDumper
with open('D:/dump_output/stringliteral.json', 'r', encoding='utf-8') as f:  # Thay đường dẫn
    il2cpp_data = json.load(f)

# Convert sang format tool_output.json (list dict với 'index' và 'value')
tool_output = []
for item in il2cpp_data:
    tool_output.append({
        "index": item["Index"],  # Hoặc item.get("Index") nếu key khác
        "value": item["Value"]
    })

# Lưu thành tool_output.json mới (đầy đủ hơn)
with open('tool_output.json', 'w', encoding='utf-8') as f:
    json.dump(tool_output, f, ensure_ascii=False, indent=2)

print("Converted! Now run translation_filter.py on this new tool_output.json")