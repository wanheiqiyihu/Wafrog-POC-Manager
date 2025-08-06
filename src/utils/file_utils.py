"""
文件操作工具函数
"""
import os
import json
import yaml
from typing import Dict, Any, Optional
from pathlib import Path


def save_template_to_file(template_data: Dict[str, Any], file_path: str, format_type: str = "json", official_format: bool = False) -> bool:
    """
    保存模板到文件
    
    Args:
        template_data: 模板数据
        file_path: 文件路径
        format_type: 文件格式 (json/yaml)
        official_format: 是否导出为官方格式
    
    Returns:
        bool: 是否保存成功
    """
    try:
        # 确保目录存在
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        # 如果需要导出为官方格式，先转换
        if official_format:
            template_data = convert_our_format_to_official(template_data)
        
        if format_type.lower() == "json":
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(template_data, f, indent=2, ensure_ascii=False)
        elif format_type.lower() == "yaml":
            with open(file_path, 'w', encoding='utf-8') as f:
                yaml.dump(template_data, f, default_flow_style=False, allow_unicode=True)
        else:
            raise ValueError(f"不支持的格式类型: {format_type}")
        
        return True
    except Exception as e:
        print(f"保存文件失败: {e}")
        return False


def load_template_from_file(file_path: str) -> Optional[Dict[str, Any]]:
    """
    从文件加载模板
    
    Args:
        file_path: 文件路径
    
    Returns:
        Dict[str, Any]: 模板数据，失败返回None
    """
    try:
        if not os.path.exists(file_path):
            return None
        
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext == ".json":
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        elif file_ext in [".yaml", ".yml"]:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                # 预处理内容：将制表符替换为空格，并处理其他可能的格式问题
                content = content.replace('\t', '    ')
                # 确保文件以换行符结尾
                if not content.endswith('\n'):
                    content += '\n'
                # 使用处理后的内容进行解析
                data = yaml.safe_load(content)
        else:
            raise ValueError(f"不支持的文件格式: {file_ext}")
        
        # 检查是否为官方格式
        if is_official_format(data):
            return convert_official_to_our_format(data)
        elif is_flat_format(data):
            return convert_flat_to_our_format(data)
        else:
            return data
    
    except Exception as e:
        print(f"加载文件失败: {e}")
        return None


def is_official_format(data: Dict[str, Any]) -> bool:
    """检查是否为官方格式"""
    return "id" in data and "info" in data and "rules" in data


def is_flat_format(data: Dict[str, Any]) -> bool:
    """检查是否为扁平化格式（直接包含所有字段）"""
    # 扁平化格式通常包含这些字段
    flat_fields = ["name", "description", "author", "severity", "method", "path"]
    return any(field in data for field in flat_fields) and "info" not in data


def convert_official_to_our_format(data: Dict[str, Any]) -> Dict[str, Any]:
    """将官方格式转换为我们的格式"""
    from ..models.afrog_template import AfrogTemplate
    template = AfrogTemplate.from_official_format(data)
    return template.to_dict()


def convert_flat_to_our_format(data: Dict[str, Any]) -> Dict[str, Any]:
    """将扁平化格式转换为我们的格式"""
    from ..models.afrog_template import AfrogTemplate
    template = AfrogTemplate.from_dict(data)
    return template.to_dict()


def convert_our_format_to_official(template_data: Dict[str, Any]) -> Dict[str, Any]:
    """将我们的格式转换为官方格式"""
    # 如果已经是官方格式，直接返回
    if "info" in template_data and "rules" in template_data:
        return template_data
    
    # 构建官方格式
    official_format = {
        "id": template_data.get("id", ""),
        "info": {
            "name": template_data.get("name", ""),
            "author": template_data.get("author", ""),
            "severity": template_data.get("severity", "info"),
            "description": template_data.get("description", ""),
            "reference": template_data.get("reference", []),
            "tags": template_data.get("tags", []),
            "verified": template_data.get("verified", False),
            "created": template_data.get("created", "")
        }
    }
    
    # 如果有variables，添加set字段
    if template_data.get("variables"):
        official_format["set"] = template_data["variables"]
    
    # 处理rules - 如果有原始rules，直接使用；否则从单个请求构建
    if template_data.get("rules") and isinstance(template_data["rules"], dict):
        # 如果有原始rules，直接使用
        official_format["rules"] = template_data["rules"]
    else:
        # 从单个请求构建rule
        official_format["rules"] = {
            "r0": {
                "request": {
                    "method": template_data.get("method", "GET"),
                    "path": template_data.get("path", ""),
                    "headers": template_data.get("headers", {}),
                    "body": template_data.get("body", "")
                }
            }
        }
        
        # 如果有matchers，添加到rule中
        if template_data.get("matchers"):
            official_format["rules"]["r0"]["matchers"] = template_data["matchers"]
        
        # 如果有extractors，添加到rule中
        if template_data.get("extractors"):
            official_format["rules"]["r0"]["extractors"] = template_data["extractors"]
        
        # 如果有expression，添加到rule中
        if template_data.get("expression"):
            official_format["rules"]["r0"]["expression"] = template_data["expression"]
    
    # 如果有顶层expression，添加expression字段
    if template_data.get("expression"):
        official_format["expression"] = template_data["expression"]
    
    return official_format


def get_file_extension(file_path: str) -> str:
    """获取文件扩展名"""
    return Path(file_path).suffix.lower()


def is_valid_template_file(file_path: str) -> bool:
    """检查是否为有效的模板文件"""
    if not os.path.exists(file_path):
        return False
    
    ext = get_file_extension(file_path)
    return ext in [".json", ".yaml", ".yml"]


def create_backup_file(file_path: str) -> str:
    """创建备份文件"""
    backup_path = f"{file_path}.backup"
    if os.path.exists(file_path):
        import shutil
        shutil.copy2(file_path, backup_path)
    return backup_path 