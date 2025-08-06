"""
验证工具函数
"""
import re
from typing import List, Dict, Any


def validate_url(url: str) -> bool:
    """验证URL格式"""
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
        r'localhost|'  # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    return bool(url_pattern.match(url))


def validate_path(path: str) -> bool:
    """验证路径格式"""
    if not path:
        return True  # 允许空路径
    
    # 对于非空路径，允许更灵活的格式
    # 允许相对路径、绝对路径、URL等
    # 只检查真正有问题的字符
    invalid_chars = ['<', '>', '"', '|', '*']
    for char in invalid_chars:
        if char in path:
            return False
    
    return True


def validate_http_method(method: str) -> bool:
    """验证HTTP方法"""
    valid_methods = ['GET', 'POST', 'PUT', 'DELETE', 'HEAD', 'OPTIONS', 'PATCH']
    return method.upper() in valid_methods


def validate_severity(severity: str) -> bool:
    """验证严重级别"""
    valid_severities = ['info', 'low', 'medium', 'high', 'critical']
    return severity.lower() in valid_severities


def validate_headers(headers: Dict[str, str]) -> List[str]:
    """验证请求头"""
    errors = []
    
    for key, value in headers.items():
        if not key.strip():
            errors.append("请求头键名不能为空")
        if not value.strip():
            errors.append(f"请求头 '{key}' 的值不能为空")
    
    return errors


def validate_matchers(matchers: List[Dict[str, Any]]) -> List[str]:
    """验证匹配器配置"""
    errors = []
    
    for i, matcher in enumerate(matchers):
        if not isinstance(matcher, dict):
            errors.append(f"匹配器 {i+1} 必须是字典格式")
            continue
        
        matcher_type = matcher.get('type', '')
        if not matcher_type:
            errors.append(f"匹配器 {i+1} 缺少类型字段")
        
        # 根据类型验证具体字段
        if matcher_type == 'word':
            if 'words' not in matcher:
                errors.append(f"匹配器 {i+1} (word类型) 缺少words字段")
        elif matcher_type == 'regex':
            if 'regex' not in matcher:
                errors.append(f"匹配器 {i+1} (regex类型) 缺少regex字段")
        elif matcher_type == 'status':
            if 'status' not in matcher:
                errors.append(f"匹配器 {i+1} (status类型) 缺少status字段")
        elif matcher_type == 'dsl':
            # dsl类型匹配器，检查是否有dsl字段
            if 'dsl' not in matcher:
                errors.append(f"匹配器 {i+1} (dsl类型) 缺少dsl字段")
        elif matcher_type == 'binary':
            # binary类型匹配器，检查是否有words字段
            if 'words' not in matcher:
                errors.append(f"匹配器 {i+1} (binary类型) 缺少words字段")
        else:
            # 对于其他类型，只检查是否有type字段，不进行严格验证
            # 这样可以支持未来可能添加的新类型
            pass
    
    return errors


def validate_extractors(extractors: List[Dict[str, Any]]) -> List[str]:
    """验证提取器配置"""
    errors = []
    
    for i, extractor in enumerate(extractors):
        if not isinstance(extractor, dict):
            errors.append(f"提取器 {i+1} 必须是字典格式")
            continue
        
        extractor_type = extractor.get('type', '')
        if not extractor_type:
            errors.append(f"提取器 {i+1} 缺少类型字段")
        
        # 根据类型验证具体字段
        if extractor_type == 'regex':
            if 'regex' not in extractor:
                errors.append(f"提取器 {i+1} (regex类型) 缺少regex字段")
        elif extractor_type == 'xpath':
            if 'xpath' not in extractor:
                errors.append(f"提取器 {i+1} (xpath类型) 缺少xpath字段")
        elif extractor_type == 'json':
            if 'json' not in extractor:
                errors.append(f"提取器 {i+1} (json类型) 缺少json字段")
        elif extractor_type == 'word':
            # word类型提取器，检查是否有extractor字段
            if 'extractor' not in extractor:
                errors.append(f"提取器 {i+1} (word类型) 缺少extractor字段")
        elif extractor_type == 'dsl':
            # dsl类型提取器，检查是否有extractor字段
            if 'extractor' not in extractor:
                errors.append(f"提取器 {i+1} (dsl类型) 缺少extractor字段")
        elif extractor_type == 'kval':
            # kval类型提取器，检查是否有kval字段
            if 'kval' not in extractor:
                errors.append(f"提取器 {i+1} (kval类型) 缺少kval字段")
        else:
            # 对于其他类型，只检查是否有type字段，不进行严格验证
            # 这样可以支持未来可能添加的新类型
            pass
    
    return errors


def validate_template_data(template_data: Dict[str, Any]) -> List[str]:
    """验证完整的模板数据"""
    errors = []
    
    # 基本信息验证
    name = template_data.get('name', '')
    if not name or not name.strip():
        errors.append("模板名称不能为空")
    
    path = template_data.get('path', '')
    if path and path.strip():  # 如果路径不为空，则验证格式
        if not validate_path(path):
            errors.append("请求路径格式不正确")
    
    # HTTP方法验证
    method = template_data.get('method', 'GET')
    if not validate_http_method(method):
        errors.append(f"不支持的HTTP方法: {method}")
    
    # 严重级别验证
    severity = template_data.get('severity', 'info')
    if not validate_severity(severity):
        errors.append(f"无效的严重级别: {severity}")
    
    # 请求头验证
    headers = template_data.get('headers', {})
    errors.extend(validate_headers(headers))
    
    # 匹配器验证
    matchers = template_data.get('matchers', [])
    errors.extend(validate_matchers(matchers))
    
    # 提取器验证
    extractors = template_data.get('extractors', [])
    errors.extend(validate_extractors(extractors))
    
    return errors 