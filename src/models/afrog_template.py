"""
Afrog模板数据模型 - 完全符合官方格式
"""
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
import json
import yaml


@dataclass
class AfrogTemplate:
    """Afrog模板数据模型 - 完全符合官方格式"""
    
    # 官方格式字段
    id: str = ""
    
    # info字段
    info: Dict[str, Any] = field(default_factory=lambda: {
        "name": "",
        "author": "wanheiqiyihu",
        "severity": "info",
        "description": "",
        "reference": [],
        "tags": [],
        "verified": False,
        "created": ""
    })
    
    # set字段 (variables)
    set: Dict[str, Any] = field(default_factory=dict)
    
    # rules字段
    rules: Dict[str, Any] = field(default_factory=dict)
    
    # expression字段
    expression: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为官方格式字典"""
        result = {
            "id": self.id
        }
        
        # 添加info字段
        if self.info:
            result["info"] = self.info
        
        # 添加set字段
        if self.set:
            result["set"] = self.set
        
        # 添加rules字段
        if self.rules:
            result["rules"] = self.rules
        
        # 添加expression字段
        if self.expression:
            result["expression"] = self.expression
        
        return result
    
    def to_json(self) -> str:
        """转换为JSON格式"""
        return json.dumps(self.to_dict(), indent=2, ensure_ascii=False)
    
    def to_yaml(self) -> str:
        """转换为YAML格式"""
        return yaml.dump(self.to_dict(), default_flow_style=False, allow_unicode=True, sort_keys=False)
    
    @classmethod
    def from_official_format(cls, data: Dict[str, Any]) -> 'AfrogTemplate':
        """从官方格式转换"""
        return cls(
            id=data.get("id", ""),
            info=data.get("info", {}),
            set=data.get("set", {}),
            rules=data.get("rules", {}),
            expression=data.get("expression", "")
        )
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AfrogTemplate':
        """从字典创建模板"""
        # 检查是否为官方格式
        if "info" in data and "rules" in data:
            return cls.from_official_format(data)
        else:
            # 扁平格式，转换为官方格式
            return cls._from_flat_format(data)
    
    @classmethod
    def _from_flat_format(cls, data: Dict[str, Any]) -> 'AfrogTemplate':
        """从扁平格式转换为官方格式"""
        # 构建info
        info = {
            "name": data.get("name", ""),
            "author": data.get("author", "wanheiqiyihu"),
            "severity": data.get("severity", "info"),
            "description": data.get("description", ""),
            "reference": data.get("reference", []),
            "tags": data.get("tags", []),
            "verified": data.get("verified", False),
            "created": data.get("created", "")
        }
        
        # 构建rules
        rules = {}
        if data.get("method") or data.get("path") or data.get("headers") or data.get("body"):
            rules["r0"] = {
                "request": {
                    "method": data.get("method", "GET"),
                    "path": data.get("path", ""),
                    "headers": data.get("headers", {}),
                    "body": data.get("body", "")
                }
            }
            
            # 添加matchers
            if data.get("matchers"):
                rules["r0"]["matchers"] = data["matchers"]
            
            # 添加extractors
            if data.get("extractors"):
                rules["r0"]["extractors"] = data["extractors"]
            
            # 添加expression
            if data.get("expression"):
                rules["r0"]["expression"] = data["expression"]
        
        return cls(
            id=data.get("id", ""),
            info=info,
            set=data.get("variables", {}),
            rules=rules,
            expression=data.get("expression", "")
        )
    
    @classmethod
    def from_json(cls, json_str: str) -> 'AfrogTemplate':
        """从JSON字符串创建模板"""
        data = json.loads(json_str)
        return cls.from_dict(data)
    
    def validate(self) -> List[str]:
        """验证模板数据，返回错误信息列表"""
        errors = []
        
        if not self.id:
            errors.append("模板ID不能为空")
        
        if not self.info.get("name"):
            errors.append("模板名称不能为空")
        
        if self.info.get("severity") not in ["info", "low", "medium", "high", "critical"]:
            errors.append("严重级别必须是: info, low, medium, high, critical")
        
        return errors
    
    def get_name(self) -> str:
        """获取模板名称"""
        return self.info.get("name", "")
    
    def get_description(self) -> str:
        """获取模板描述"""
        return self.info.get("description", "")
    
    def get_author(self) -> str:
        """获取作者"""
        return self.info.get("author", "wanheiqiyihu")
    
    def get_severity(self) -> str:
        """获取严重级别"""
        return self.info.get("severity", "info")
    
    def get_tags(self) -> List[str]:
        """获取标签"""
        tags = self.info.get("tags", [])
        # 如果tags是字符串，按逗号分割
        if isinstance(tags, str):
            return [tag.strip() for tag in tags.split(",") if tag.strip()]
        # 如果tags是列表，直接返回
        elif isinstance(tags, list):
            return tags
        else:
            return []
    
    def get_reference(self) -> List[str]:
        """获取参考链接"""
        return self.info.get("reference", [])
    
    def get_verified(self) -> bool:
        """获取验证状态"""
        return self.info.get("verified", False)
    
    def get_created(self) -> str:
        """获取创建时间"""
        return self.info.get("created", "")
    
    def get_first_request(self) -> Dict[str, Any]:
        """获取第一个请求"""
        if self.rules:
            first_rule = list(self.rules.values())[0]
            return first_rule.get("request", {})
        return {}
    
    def get_method(self) -> str:
        """获取请求方法"""
        request = self.get_first_request()
        return request.get("method", "GET")
    
    def get_path(self) -> str:
        """获取请求路径"""
        request = self.get_first_request()
        return request.get("path", "")
    
    def get_headers(self) -> Dict[str, str]:
        """获取请求头"""
        request = self.get_first_request()
        return request.get("headers", {})
    
    def get_body(self) -> str:
        """获取请求体"""
        request = self.get_first_request()
        return request.get("body", "")
    
    def get_matchers(self) -> List[Dict[str, Any]]:
        """获取匹配器"""
        if self.rules:
            first_rule = list(self.rules.values())[0]
            return first_rule.get("matchers", [])
        return []
    
    def get_extractors(self) -> List[Dict[str, Any]]:
        """获取提取器"""
        extractors = []
        for rule in self.rules.values():
            if "extractors" in rule:
                extractors.extend(rule["extractors"])
        return extractors
    
    def get_variables(self) -> Dict[str, Any]:
        """获取变量"""
        return self.set
    
    def set_name(self, name: str):
        """设置模板名称"""
        self.info["name"] = name
    
    def set_description(self, description: str):
        """设置模板描述"""
        self.info["description"] = description
    
    def set_author(self, author: str):
        """设置作者"""
        self.info["author"] = author
    
    def set_severity(self, severity: str):
        """设置严重级别"""
        self.info["severity"] = severity
    
    def set_tags(self, tags: List[str]):
        """设置标签"""
        # 将标签列表转换为逗号分隔的字符串，符合官方格式
        if tags:
            self.info["tags"] = ",".join(tags)
        else:
            self.info["tags"] = ""
    
    def set_reference(self, reference: List[str]):
        """设置参考链接"""
        self.info["reference"] = reference
    
    def set_verified(self, verified: bool):
        """设置验证状态"""
        self.info["verified"] = verified
    
    def set_created(self, created: str):
        """设置创建时间"""
        self.info["created"] = created
    
    def set_first_request(self, method: str, path: str, headers: Dict[str, str], body: str):
        """设置第一个请求"""
        if not self.rules:
            self.rules = {}
        
        self.rules["r0"] = {
            "request": {
                "method": method,
                "path": path,
                "headers": headers,
                "body": body
            }
        }
    
    def set_matchers(self, matchers: List[Dict[str, Any]]):
        """设置匹配器"""
        if self.rules and "r0" in self.rules:
            self.rules["r0"]["matchers"] = matchers
    
    def set_extractors(self, extractors: List[Dict[str, Any]]):
        """设置提取器"""
        if self.rules and "r0" in self.rules:
            self.rules["r0"]["extractors"] = extractors
    
    def set_variables(self, variables: Dict[str, Any]):
        """设置变量"""
        self.set = variables
    
    def set_method(self, method: str):
        """设置请求方法"""
        if not self.rules:
            self.rules = {}
        if "r0" not in self.rules:
            self.rules["r0"] = {}
        if "request" not in self.rules["r0"]:
            self.rules["r0"]["request"] = {}
        self.rules["r0"]["request"]["method"] = method
    
    def set_path(self, path: str):
        """设置请求路径"""
        if not self.rules:
            self.rules = {}
        if "r0" not in self.rules:
            self.rules["r0"] = {}
        if "request" not in self.rules["r0"]:
            self.rules["r0"]["request"] = {}
        self.rules["r0"]["request"]["path"] = path
    
    def set_headers(self, headers: Dict[str, str]):
        """设置请求头"""
        if not self.rules:
            self.rules = {}
        if "r0" not in self.rules:
            self.rules["r0"] = {}
        if "request" not in self.rules["r0"]:
            self.rules["r0"]["request"] = {}
        self.rules["r0"]["request"]["headers"] = headers
    
    def set_body(self, body: str):
        """设置请求体"""
        if not self.rules:
            self.rules = {}
        if "r0" not in self.rules:
            self.rules["r0"] = {}
        if "request" not in self.rules["r0"]:
            self.rules["r0"]["request"] = {}
        self.rules["r0"]["request"]["body"] = body 