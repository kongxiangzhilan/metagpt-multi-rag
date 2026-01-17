import os
import re
import importlib
import sys

# MetaGPT 项目根目录（根据你的实际路径修改！）
METAGPT_ROOT = r"E:\sci\MetaGPT"
# 排除 Python 内置库（避免误判）
BUILTIN_MODULES = set(sys.builtin_module_names)
# 额外排除的目录（非代码目录，可根据需要添加）
EXCLUDE_DIRS = {"__pycache__", "tests", "docs", "examples", "build", "dist", "venv"}
# 排除明显的非第三方包（MetaGPT 自身模块）
SELF_MODULES = {"metagpt", "tests", "scripts"}

# 导入语句匹配正则（优化版，避免匹配空值）
IMPORT_PATTERN = re.compile(
    r'(?:^|\n)\s*(?:import|from)\s+([a-zA-Z0-9_][a-zA-Z0-9_.]*)\s',
    re.MULTILINE
)

def get_third_party_imports(file_path):
    """解析单个 Python 文件，提取第三方包名（增加空值过滤）"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except (UnicodeDecodeError, PermissionError, FileNotFoundError) as e:
        # 忽略编码错误/权限问题/不存在的文件
        return []
    
    imports = set()
    matches = IMPORT_PATTERN.findall(content)
    for mod in matches:
        if not mod:  # 过滤空模块名
            continue
        # 取最顶层包名（如 from a.b.c import d → 取 a）
        top_mod = mod.split('.')[0].strip()
        # 过滤内置库、自身模块、下划线开头的私有模块
        if (top_mod not in BUILTIN_MODULES and 
            top_mod not in SELF_MODULES and 
            not top_mod.startswith('_') and 
            top_mod.isidentifier()):  # 校验是否为合法的模块名
            imports.add(top_mod)
    return list(imports)

def scan_project_imports(root_dir):
    """扫描整个项目，提取所有第三方依赖（增加异常捕获）"""
    all_imports = set()
    for root, dirs, files in os.walk(root_dir):
        # 排除不需要的目录
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        for file in files:
            if file.endswith('.py'):
                file_path = os.path.join(root, file)
                try:
                    mods = get_third_party_imports(file_path)
                    all_imports.update(mods)
                except Exception as e:
                    # 忽略单个文件的解析错误
                    continue
    return sorted(all_imports)

def check_installed_packages(package_list):
    """检查包是否已安装，并映射 pip 安装名（增加空值过滤）"""
    # 手动补充 导入名≠安装名 的映射（解决 grep_ast→grep-ast 这类问题）
    name_mapping = {
        "bs4": "beautifulsoup4",
        "sklearn": "scikit-learn",
        "grep_ast": "grep-ast",
        "docx": "python-docx",
        "google": "google-generativeai",
        "PIL": "Pillow"  # 补充常见的 PIL/Pillow 映射
    }
    
    missing = []
    installed = []
    for pkg in package_list:
        if not pkg:  # 过滤空值
            continue
        install_name = name_mapping.get(pkg, pkg)
        try:
            # 安全导入，避免无效模块名
            importlib.import_module(pkg)
            installed.append((pkg, install_name))
        except ModuleNotFoundError:
            missing.append(install_name)
        except ValueError:
            # 忽略无效模块名的报错
            continue
    return installed, missing

if __name__ == "__main__":
    print(f"🔍 开始扫描 MetaGPT 项目: {METAGPT_ROOT}")
    # 1. 扫描项目所有第三方依赖
    all_pkgs = scan_project_imports(METAGPT_ROOT)
    print(f"\n📊 共扫描到 {len(all_pkgs)} 个潜在第三方依赖")
    
    # 2. 检查哪些已安装
    installed_pkgs, missing_pkgs = check_installed_packages(all_pkgs)
    
    # 3. 输出结果
    print("\n✅ 已安装的依赖:")
    for imp_name, install_name in installed_pkgs[:20]:  # 只显示前20个，避免刷屏
        print(f"   - {imp_name} (pip 包名: {install_name})")
    if len(installed_pkgs) > 20:
        print(f"   ... 共 {len(installed_pkgs)} 个已安装依赖（仅显示前20个）")
    
    print("\n❌ 缺失的依赖:")
    if not missing_pkgs:
        print("   无缺失依赖！")
    else:
        # 去重并排序缺失包
        missing_pkgs = sorted(list(set(missing_pkgs)))
        for idx, pkg in enumerate(missing_pkgs, 1):
            print(f"   {idx}. {pkg}")
        
        # 生成一键安装命令（去重）
        install_cmd = f"pip install {' '.join(missing_pkgs)} -i https://pypi.tuna.tsinghua.edu.cn/simple"
        print(f"\n📌 一键安装命令:")
        print(install_cmd)
        
        # 特殊提示
        if "playwright" in missing_pkgs:
            print("\n⚠️  安装 playwright 后，需额外执行: playwright install")
        if "grep-ast" in missing_pkgs:
            print("\n⚠️  grep-ast 安装后若仍报错，确认包名：pip install grep-ast==0.0.21")