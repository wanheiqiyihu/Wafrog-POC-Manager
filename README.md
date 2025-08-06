# Wafrog POC Manager

一个专为Afrog安全工具设计的POC模板管理工具，支持官方POC格式的创建、编辑、导入、导出和管理。

## 功能特性

- ✅ **POC模板管理**: 创建、编辑、删除、复制POC模板
- ✅ **官方格式支持**: 完全兼容Afrog官方POC格式
- ✅ **批量操作**: 支持批量导入、导出、删除模板
- ✅ **智能搜索**: 按名称、标签、严重级别筛选模板
- ✅ **实时预览**: YAML格式和请求包实时预览

## 安装要求

- Python 3.7+
- Windows

## 快速开始

### 1. 运行程序
```bash
python main.py
```

### 2. 基本使用

#### 管理界面
- **新建模板**: 点击"新建模板"按钮

- **编辑模板**: 双击模板或选中后点击"编辑选中"

- **删除模板**: 选中模板后点击"删除选中"

- **多选操作**: 按住Ctrl键点击多个模板进行多选

- **搜索筛选**: 在搜索框中输入关键词进行筛选

  ![image-20250807004123080](https://raw.githubusercontent.com/wanheiqiyihu/typora_image/main/image-20250807004123080.png)

#### 编辑界面
- **基本信息**: 编辑模板名称、描述、作者、严重级别、标签、参考链接、创建时间

- **规则配置**: 添加、删除、复制规则，配置请求方法和路径

- **表达式配置**: 编辑顶层匹配表达式

- **预览功能**: 实时预览YAML格式和HTTP请求包

  ![image-20250807004140058](https://raw.githubusercontent.com/wanheiqiyihu/typora_image/main/image-20250807004140058.png)

### 3. 快捷键

| 快捷键 | 功能 |
|--------|------|
| Ctrl+Z | 撤销编辑操作 |
| Ctrl+A | 全选当前页面模板 |
| Ctrl+V | 粘贴内容到输入框 |
| Escape | 清除选择 |

## 数据格式

### 官方POC格式
```yaml
id: template-id
info:
  name: "模板名称"
  author: "作者"
  severity: "medium"
  description: "描述"
  reference: ["参考链接1", "参考链接2"]
  tags: ["tag1", "tag2"]
  verified: false
  created: "2024/01/07"
set:
  variable1: "value1"
rules:
  r0:
    request:
      method: "GET"
      path: "/api/test"
      headers:
        User-Agent: "Mozilla/5.0"
      body: ""
    expression: "response.status == 200"
expression: "r0()"
```

![image-20250807004207828](https://raw.githubusercontent.com/wanheiqiyihu/typora_image/main/image-20250807004207828.png)

导出的模板测试成功，可以在afrog中使用。

### 支持的导入格式

- **YAML文件**: `.yaml`, `.yml`
- **JSON文件**: `.json`
- **官方POC**: 完全兼容Afrog官方POC格式

## 项目结构

```
wafrog-poc-manager/
├── src/
│   ├── gui/                 # 图形界面
│   ├── models/              # 数据模型
│   ├── database/            # 数据库
│   └── utils/               # 工具类
├── test/                    # 测试文件
└── main.py                  # 程序入口
```

## 技术栈

- **GUI框架**: Tkinter
- **数据库**: SQLite
- **数据格式**: YAML/JSON
- **日志系统**: Python logging

## 更新日志

### v1.0.0 (2025-08-07)
- ✅ 基础POC模板管理功能
- ✅ 官方POC格式支持
- ✅ 图形化界面
- ✅ 导入导出功能
- ✅ 模板验证功能
- ✅ 搜索筛选功能
- ✅ 批量操作功能
- ✅ 撤销功能
- ✅ Ctrl+多选功能
- ✅ 新增reference和created字段

## 参考文档

编写POC模板时请参考Afrog官方文档：
## 作者

愿意和我搞一辈子网络安全吗

​                                   ---------wanheiqiyihu



---

**Wafrog POC Manager** - 让POC管理更简单、更高效！ 