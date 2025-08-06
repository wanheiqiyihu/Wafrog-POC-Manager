"""
主窗口类
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Optional
import logging
import copy

from ..models.afrog_template import AfrogTemplate
from ..utils.file_utils import save_template_to_file, load_template_from_file


from .basic_info_frame import BasicInfoFrame
from .rules_frame import RulesFrame  # 新增规则面板
from .expression_frame import ExpressionFrame  # 新增表达式面板
from .management_view import ManagementView

# 配置日志
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class MainWindow:
    """主窗口类"""
    
    def __init__(self):
        logger.info("初始化主窗口")
        self.root = tk.Tk()
        self.root.title("Wafrog POC Manager")
        self.root.geometry("1800x1100")
        
        # 设置最小窗口大小
        self.root.minsize(1400, 800)
        
        # 当前模板
        self.current_template = AfrogTemplate()
        
        # 撤销历史记录
        self.undo_history = []
        self.undo_index = -1
        self.max_undo_history = 50  # 最大撤销历史记录数
        
        # 创建界面组件
        self._create_widgets()
        self._setup_layout()
        self._bind_events()
        
        # 显示管理界面
        self._show_management_view()
        logger.info("主窗口初始化完成")
    
    def _create_widgets(self):
        """创建界面组件"""
        logger.debug("创建界面组件")
        # 主框架
        self.main_frame = ttk.Frame(self.root)
        
        # 创建标签页
        self.notebook = ttk.Notebook(self.main_frame)
        
        # 管理界面
        self.management_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.management_frame, text="管理")
        
        # 编辑界面
        self.editor_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.editor_frame, text="编辑")
        
        # 创建编辑界面的工具栏
        self._create_editor_toolbar()
        
        # 创建编辑界面的各个面板 - 稍后在布局中创建
        self.basic_info_frame = None
        self.rules_frame = None  # 新增规则面板
        self.expression_frame = None  # 新增表达式面板
        
        # 预览面板
        self._create_preview_panel()
        
        # 状态栏
        self.status_var = tk.StringVar()
        self.status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN)
        # 初始状态栏文本
        self.status_var.set("欢迎使用 Wafrog POC Manager")
        logger.debug("界面组件创建完成")

    def _create_editor_toolbar(self):
        """创建编辑界面工具栏"""
        logger.debug("创建编辑界面工具栏")
        toolbar_frame = ttk.Frame(self.editor_frame)
        toolbar_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # 左侧按钮
        left_btn_frame = ttk.Frame(toolbar_frame)
        left_btn_frame.pack(side=tk.LEFT)
        
        ttk.Button(left_btn_frame, text="新建模板", command=self._new_template).pack(side=tk.LEFT, padx=2)
        ttk.Button(left_btn_frame, text="打开", command=self._open_template).pack(side=tk.LEFT, padx=2)
        ttk.Button(left_btn_frame, text="保存", command=self._save_template).pack(side=tk.LEFT, padx=2)
        ttk.Button(left_btn_frame, text="另存为", command=self._save_template_as).pack(side=tk.LEFT, padx=2)
        
        # 右侧按钮
        right_btn_frame = ttk.Frame(toolbar_frame)
        right_btn_frame.pack(side=tk.RIGHT)
        
        ttk.Button(right_btn_frame, text="验证模板", command=self._validate_template).pack(side=tk.LEFT, padx=2)
        ttk.Button(right_btn_frame, text="YAML预览", command=self._preview_yaml).pack(side=tk.LEFT, padx=2)
        ttk.Button(right_btn_frame, text="请求预览", command=self._preview_request).pack(side=tk.LEFT, padx=2)
    
    def _create_preview_panel(self):
        """创建预览面板"""
        logger.debug("创建预览面板")
        preview_frame = ttk.LabelFrame(self.editor_frame, text="预览")
        
        # 使用网格布局来确保预览和粘贴区域高度一致
        preview_frame.columnconfigure(0, weight=1)
        preview_frame.rowconfigure(0, weight=1)
        preview_frame.rowconfigure(1, weight=1)
        
        # 创建预览标签页
        self.preview_notebook = ttk.Notebook(preview_frame)
        self.preview_notebook.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        # YAML预览标签页
        yaml_frame = ttk.Frame(self.preview_notebook)
        self.preview_notebook.add(yaml_frame, text="YAML预览")
        
        # YAML预览文本框 - 移除固定宽度，让它自适应
        self.preview_text = tk.Text(yaml_frame, height=12)
        yaml_scrollbar = ttk.Scrollbar(yaml_frame, orient="vertical", command=self.preview_text.yview)
        self.preview_text.configure(yscrollcommand=yaml_scrollbar.set)
        
        # YAML预览布局
        self.preview_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        yaml_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 请求包预览标签页
        request_frame = ttk.Frame(self.preview_notebook)
        self.preview_notebook.add(request_frame, text="请求包预览")
        
        # 请求包预览文本框 - 移除固定宽度，让它自适应
        self.request_preview_text = tk.Text(request_frame, height=12)
        request_scrollbar = ttk.Scrollbar(request_frame, orient="vertical", command=self.request_preview_text.yview)
        self.request_preview_text.configure(yscrollcommand=request_scrollbar.set)
        
        # 请求包预览布局
        self.request_preview_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        request_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 粘贴请求包区域
        paste_frame = ttk.LabelFrame(preview_frame, text="粘贴请求包")
        paste_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        
        # 解析按钮 - 放在文本框上方
        parse_btn_frame = ttk.Frame(paste_frame)
        parse_btn_frame.pack(side=tk.TOP, fill=tk.X, padx=5, pady=2)
        
        ttk.Button(parse_btn_frame, text="解析请求包", command=self._parse_request_packet).pack(side=tk.RIGHT, padx=2)
        ttk.Button(parse_btn_frame, text="清空", command=self._clear_paste_request).pack(side=tk.RIGHT, padx=2)
        
        # 粘贴请求包文本框 - 与预览框相同高度
        self.paste_request_text = tk.Text(paste_frame, height=12)
        paste_scrollbar = ttk.Scrollbar(paste_frame, orient="vertical", command=self.paste_request_text.yview)
        self.paste_request_text.configure(yscrollcommand=paste_scrollbar.set)
        
        # 添加示例文本
        example_text = """# 支持的请求格式示例：

# 1. 标准HTTP格式
GET /api/users HTTP/1.1
Host: example.com
Authorization: Bearer token123
Content-Type: application/json

{"id": 1, "name": "test"}

# 2. 简化格式
POST /login
Content-Type: application/x-www-form-urlencoded
Cookie: session=abc123

username=admin&password=123456

# 3. 仅URL格式
/api/admin/users

# 4. 完整URL格式
https://example.com/api/v1/users

请粘贴您的请求包内容到上方文本框，然后点击"解析请求包"按钮。"""
        
        self.paste_request_text.insert(1.0, example_text)
        
        # 粘贴请求包布局
        self.paste_request_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        paste_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.preview_frame = preview_frame
    
    def _setup_layout(self):
        """设置布局"""
        logger.debug("设置布局")
        # 主框架
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 标签页
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # 编辑界面布局 - 使用pack布局，通过调整顺序和expand来控制比例
        # 左侧预览面板 - 占更多空间，设置最小宽度
        self.preview_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        self.preview_frame.configure(width=800)  # 设置最小宽度
        
        # 编辑界面右侧面板布局 - 占较少空间
        editor_right_frame = ttk.Frame(self.editor_frame)
        editor_right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # 在右侧框架中创建面板 - 重构为官方POC格式
        self.basic_info_frame = BasicInfoFrame(editor_right_frame, self._on_template_changed)
        self.rules_frame = RulesFrame(editor_right_frame, self._on_template_changed)  # 新增规则面板
        self.expression_frame = ExpressionFrame(editor_right_frame, self._on_template_changed)  # 新增表达式面板
        
        # 让规则面板能够访问表达式面板
        self.rules_frame.expression_frame = self.expression_frame
        
        # 在右侧框架中放置面板
        self.basic_info_frame.pack(fill=tk.X, pady=(0, 5))
        self.rules_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 5))  # 规则面板占更多空间
        self.expression_frame.pack(fill=tk.X, pady=(0, 5))  # 表达式面板
        
        # 状态栏
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        logger.debug("布局设置完成")
    
    def _bind_events(self):
        """绑定事件"""
        self.root.protocol("WM_DELETE_WINDOW", self._on_closing)
        
        # 绑定撤销快捷键
        self.root.bind('<Control-z>', self._undo)
        self.root.bind('<Control-Z>', self._undo)
    
    def _on_template_changed(self):
        """模板数据变化时的回调"""
        logger.debug("模板数据发生变化")
        self._update_preview()
        self._update_status("模板已修改")
        
        # 保存到撤销历史
        self._save_to_undo_history()
    
    def _update_preview(self):
        """更新预览"""
        logger.debug("更新预览")
        try:
            # 更新YAML预览
            yaml_str = self.current_template.to_yaml()
            self.preview_text.delete(1.0, tk.END)
            self.preview_text.insert(1.0, yaml_str)
            
            # 更新请求包预览
            request_str = self._generate_request_preview()
            self.request_preview_text.delete(1.0, tk.END)
            self.request_preview_text.insert(1.0, request_str)
            logger.debug("预览更新成功")
        except Exception as e:
            error_msg = f"预览生成失败: {str(e)}"
            logger.error(f"预览更新失败: {e}")
            self.preview_text.delete(1.0, tk.END)
            self.preview_text.insert(1.0, error_msg)
            self.request_preview_text.delete(1.0, tk.END)
            self.request_preview_text.insert(1.0, error_msg)
    
    def _generate_request_preview(self):
        """生成请求包预览"""
        logger.debug("生成请求包预览")
        try:
            template = self.current_template
            
            # 构建简洁的请求包预览
            preview_lines = []
            
            # 获取第一个请求
            first_request = template.get_first_request()
            if first_request:
                # 请求行
                method = first_request.get("method", "GET")
                path = first_request.get("path", "/")
                preview_lines.append(f"{method} {path} HTTP/1.1")
                
                # 请求头
                headers = first_request.get("headers", {})
                if headers:
                    for key, value in headers.items():
                        preview_lines.append(f"{key}: {value}")
                
                # 空行分隔请求头和请求体
                preview_lines.append("")
                
                # 请求体
                body = first_request.get("body", "")
                if body:
                    preview_lines.append(body)
            
            return "\n".join(preview_lines)
            
        except Exception as e:
            logger.error(f"请求预览生成失败: {e}")
            return f"请求预览生成失败: {str(e)}"
    
    def _update_ui(self):
        """更新界面"""
        logger.debug("更新界面")
        # 更新各个面板的数据
        self.basic_info_frame.set_template(self.current_template)
        self.rules_frame.set_template(self.current_template)  # 新增规则面板
        self.expression_frame.set_template(self.current_template)  # 新增表达式面板
        
        # 更新预览
        self._update_preview()
        logger.debug("界面更新完成")
    
    def _new_template(self):
        """新建模板"""
        logger.info("创建新模板")
        if messagebox.askyesno("确认", "确定要创建新模板吗？当前模板的修改将丢失。"):
            self.current_template = AfrogTemplate()
            self._update_ui()
            self._update_status("模板已创建")
            logger.info("新模板创建成功")
    
    def _open_template(self):
        """打开模板"""
        logger.info("打开模板")
        file_path = filedialog.askopenfilename(
            title="打开模板文件",
            filetypes=[("YAML文件", "*.yaml;*.yml"), ("JSON文件", "*.json"), ("所有文件", "*.*")]
        )
        
        if file_path:
            logger.debug(f"打开文件: {file_path}")
            template_data = load_template_from_file(file_path)
            if template_data:
                self.current_template = AfrogTemplate.from_dict(template_data)
                self._update_ui()
                self._update_status(f"模板已加载: {file_path}")
                logger.info(f"模板加载成功: {file_path}")
            else:
                messagebox.showerror("错误", "加载模板失败")
                logger.error(f"模板加载失败: {file_path}")
    
    def _save_template(self):
        """保存模板到数据库"""
        logger.info("保存模板到数据库")
        try:
            # 验证模板数据
            errors = self.current_template.validate()
            if errors:
                error_msg = f"验证失败:\n" + "\n".join(f"• {error}" for error in errors)
                messagebox.showerror("验证失败", error_msg)
                logger.error(f"模板验证失败: {errors}")
                return
            
            # 保存到数据库
            from ..database.db_manager import DatabaseManager
            db_manager = DatabaseManager()
            template_id = db_manager.save_template(self.current_template)
            
            if template_id:
                self._update_status(f"模板已保存 (ID: {template_id})")
                messagebox.showinfo("成功", f"模板 '{self.current_template.get_name()}' 已保存")
                logger.info(f"模板保存成功，ID: {template_id}")
            else:
                messagebox.showerror("错误", "保存模板失败")
                logger.error("保存模板失败")
        except Exception as e:
            messagebox.showerror("错误", f"保存模板失败: {str(e)}")
            logger.error(f"保存模板异常: {e}")
    
    def _save_template_as(self):
        """另存为模板文件"""
        logger.info("另存为模板文件")
        file_path = filedialog.asksaveasfilename(
            title="另存为",
            defaultextension=".yaml",
            filetypes=[("YAML文件", "*.yaml"), ("JSON文件", "*.json"), ("所有文件", "*.*")]
        )
        
        if file_path:
            try:
                # 验证模板数据
                errors = self.current_template.validate()
                if errors:
                    error_msg = "模板验证失败:\n" + "\n".join(f"• {error}" for error in errors)
                    messagebox.showerror("验证失败", error_msg)
                    logger.error(f"模板验证失败: {errors}")
                    return
                
                success = save_template_to_file(
                    self.current_template.to_dict(),
                    file_path,
                    "yaml" if file_path.endswith((".yaml", ".yml")) else "json",
                    official_format=True
                )
                
                if success:
                    self._update_status(f"模板已保存到文件: {file_path}")
                    messagebox.showinfo("成功", f"模板已保存到文件: {file_path}")
                    logger.info(f"模板保存到文件成功: {file_path}")
                else:
                    messagebox.showerror("错误", "保存文件失败")
                    logger.error(f"保存文件失败: {file_path}")
            except Exception as e:
                messagebox.showerror("错误", f"保存文件失败: {str(e)}")
                logger.error(f"保存文件异常: {e}")
    
    def _validate_template(self):
        """验证模板"""
        logger.info("验证模板")
        errors = self.current_template.validate()
        
        if not errors:
            messagebox.showinfo("验证结果", "模板验证通过")
            self._update_status("模板验证通过")
            logger.info("模板验证通过")
        else:
            error_msg = f"模板验证失败:\n" + "\n".join(f"• {error}" for error in errors)
            messagebox.showerror("验证失败", error_msg)
            self._update_status("模板验证失败")
            logger.error(f"模板验证失败: {errors}")
    
    def _preview_yaml(self):
        """预览YAML"""
        logger.info("预览YAML")
        try:
            yaml_str = self.current_template.to_yaml()
            # 在左侧预览面板中显示YAML
            self.preview_text.delete(1.0, tk.END)
            self.preview_text.insert(1.0, yaml_str)
            self._update_status("YAML预览已更新")
            logger.info("YAML预览更新成功")
        except Exception as e:
            messagebox.showerror("错误", f"YAML预览生成失败: {str(e)}")
            logger.error(f"YAML预览生成失败: {e}")
    
    def _preview_request(self):
        """预览请求包"""
        logger.info("预览请求包")
        try:
            request_str = self._generate_request_preview()
            # 切换到请求包预览标签页
            self.preview_notebook.select(1)
            self._update_status("请求包预览已更新")
            logger.info("请求包预览更新成功")
        except Exception as e:
            messagebox.showerror("错误", f"请求预览生成失败: {str(e)}")
            logger.error(f"请求预览生成失败: {e}")
    
    def _parse_request_packet(self):
        """解析粘贴的请求包"""
        logger.info("解析请求包")
        try:
            request_text = self.paste_request_text.get(1.0, tk.END).strip()
            if not request_text:
                messagebox.showwarning("警告", "请先粘贴请求包内容")
                logger.warning("未找到请求包内容")
                return
            
            # 解析请求包
            parsed_data = self._parse_http_request(request_text)
            if parsed_data:
                # 更新模板数据
                self._update_template_from_request(parsed_data)
                
                # 自动填充基本信息
                self._auto_fill_basic_info(parsed_data)
                
                # 显示解析结果摘要
                self._show_parse_summary(parsed_data)
                
                self._update_ui()
                self._update_status("请求包解析成功，已自动填充请求信息")
                logger.info("请求包解析成功")
            else:
                messagebox.showerror("解析失败", "无法解析请求包格式，请检查请求包内容")
                logger.error("请求包解析失败")
                
        except Exception as e:
            messagebox.showerror("错误", f"解析错误: {str(e)}")
            logger.error(f"请求包解析异常: {e}")
    
    def _auto_fill_basic_info(self, parsed_data):
        """根据解析的请求包自动填充基本信息"""
        logger.debug("自动填充基本信息")
        try:
            # 从路径中提取可能的模板名称
            path = parsed_data.get('path', '')
            if path:
                # 提取路径的最后一部分作为模板名称
                path_parts = path.strip('/').split('/')
                if path_parts and path_parts[-1]:
                    template_name = path_parts[-1].replace('-', ' ').replace('_', ' ')
                    # 首字母大写
                    template_name = ' '.join(word.capitalize() for word in template_name.split())
                    self.current_template.set_name(template_name)
                    logger.debug(f"自动设置模板名称: {template_name}")
            
            # 从请求头中提取可能的描述信息
            headers = parsed_data.get('headers', {})
            content_type = headers.get('Content-Type', '').lower()
            if 'json' in content_type:
                description = "API接口JSON请求"
            elif 'form' in content_type:
                description = "表单提交请求"
            elif 'xml' in content_type:
                description = "XML数据请求"
            else:
                description = "HTTP请求"
            
            self.current_template.set_description(description)
            logger.debug(f"自动设置描述: {description}")
            
            # 设置默认严重级别
            if not self.current_template.get_severity():
                self.current_template.set_severity("medium")
            
            # 设置默认标签
            if not self.current_template.get_tags():
                tags = []
                if parsed_data.get('method') == 'GET':
                    tags.append('get')
                elif parsed_data.get('method') == 'POST':
                    tags.append('post')
                
                # 根据路径特征添加标签
                path_lower = path.lower()
                if 'api' in path_lower:
                    tags.append('api')
                if 'admin' in path_lower:
                    tags.append('admin')
                if 'login' in path_lower:
                    tags.append('auth')
                if 'upload' in path_lower or 'file' in path_lower:
                    tags.append('upload')
                
                if tags:
                    self.current_template.set_tags(tags)
                    logger.debug(f"自动设置标签: {tags}")
            
        except Exception as e:
            logger.error(f"自动填充基本信息失败: {e}")
    
    def _show_parse_summary(self, parsed_data):
        """显示解析结果摘要"""
        logger.debug("显示解析结果摘要")
        try:
            method = parsed_data.get('method', 'GET')
            path = parsed_data.get('path', '/')
            headers = parsed_data.get('headers', {})
            body = parsed_data.get('body', '')
            
            # 构建摘要信息
            summary_lines = [
                "解析结果摘要:",
                f"• 请求方法: {method}",
                f"• 请求路径: {path}",
                f"• 请求头数量: {len(headers)}",
                f"• 请求体长度: {len(body)} 字符"
            ]
            
            # 添加重要的请求头信息
            important_headers = ['Authorization', 'Cookie', 'Content-Type', 'User-Agent']
            for header in important_headers:
                if header in headers:
                    summary_lines.append(f"• {header}: {headers[header]}")
            
            summary_text = "\n".join(summary_lines)
            
            # 显示摘要对话框
            messagebox.showinfo("解析成功", summary_text)
            logger.debug("解析结果摘要已显示")
            
        except Exception as e:
            logger.error(f"显示解析结果摘要失败: {e}")
    
    def _clear_paste_request(self):
        """清空粘贴的请求包"""
        logger.debug("清空粘贴的请求包")
        self.paste_request_text.delete(1.0, tk.END)
        self._update_status("清空成功")
    
    def _parse_http_request(self, request_text):
        """解析HTTP请求包 - 增强版本"""
        logger.debug("解析HTTP请求包")
        try:
            lines = request_text.split('\n')
            if not lines:
                return None
            
            # 清理空行和注释
            cleaned_lines = []
            for line in lines:
                line = line.strip()
                if line and not line.startswith('#'):
                    cleaned_lines.append(line)
            
            if not cleaned_lines:
                return None
            
            # 解析请求行
            first_line = cleaned_lines[0]
            if not first_line:
                return None
            
            # 支持多种请求格式
            parsed_data = self._parse_request_line(first_line)
            if not parsed_data:
                return None
            
            # 解析请求头和请求体
            headers, body = self._parse_headers_and_body(cleaned_lines[1:])
            parsed_data['headers'] = headers
            parsed_data['body'] = body
            
            logger.debug(f"解析结果: {parsed_data}")
            return parsed_data
            
        except Exception as e:
            logger.error(f"解析HTTP请求失败: {str(e)}")
            return None
    
    def _parse_request_line(self, request_line):
        """解析请求行 - 支持多种格式"""
        logger.debug(f"解析请求行: {request_line}")
        
        # 标准HTTP格式: GET /path HTTP/1.1
        if 'HTTP/' in request_line:
            parts = request_line.split()
            if len(parts) >= 2:
                return {
                    'method': parts[0].upper(),
                    'path': parts[1]
                }
        
        # 简化格式: GET /path
        elif request_line.startswith(('GET', 'POST', 'PUT', 'DELETE', 'HEAD', 'OPTIONS', 'PATCH')):
            parts = request_line.split(' ', 1)
            if len(parts) == 2:
                return {
                    'method': parts[0].upper(),
                    'path': parts[1]
                }
        
        # URL格式: /path
        elif request_line.startswith('/'):
            return {
                'method': 'GET',
                'path': request_line
            }
        
        # 完整URL格式: https://example.com/path
        elif request_line.startswith(('http://', 'https://')):
            from urllib.parse import urlparse
            parsed_url = urlparse(request_line)
            return {
                'method': 'GET',
                'path': parsed_url.path or '/'
            }
        
        logger.warning(f"无法解析请求行格式: {request_line}")
        return None
    
    def _parse_headers_and_body(self, lines):
        """解析请求头和请求体"""
        headers = {}
        body_lines = []
        in_body = False
        
        # 常用POC请求头的优先级顺序
        priority_headers = [
            'authorization', 'cookie', 'content-type', 'user-agent',
            'x-forwarded-for', 'x-real-ip', 'x-forwarded-host',
            'referer', 'origin', 'accept', 'content-length',
            'x-requested-with', 'x-csrf-token', 'x-api-key'
        ]
        
        # 需要过滤的请求头
        filtered_headers = {'host', 'connection', 'accept-encoding', 'accept-language', 'cache-control', 'pragma'}
        
        # 先收集所有请求头
        all_headers = {}
        
        for line in lines:
            if not line:
                in_body = True
                continue
            
            if in_body:
                body_lines.append(line)
            else:
                # 解析请求头
                if ':' in line:
                    key, value = line.split(':', 1)
                    header_key = key.strip().lower()
                    
                    # 过滤不需要的请求头
                    if header_key not in filtered_headers:
                        all_headers[key.strip()] = value.strip()
        
        # 按优先级重新排序请求头
        for priority_header in priority_headers:
            for key, value in all_headers.items():
                if key.lower() == priority_header:
                    headers[key] = value
        
        # 添加剩余的请求头
        for key, value in all_headers.items():
            if key not in headers:
                headers[key] = value
        
        # 合并请求体
        body = '\n'.join(body_lines) if body_lines else ""
        
        return headers, body
    
    def _update_template_from_request(self, parsed_data):
        """根据解析的请求包更新模板"""
        logger.debug("根据解析的请求包更新模板")
        try:
            # 更新第一个请求
            self.current_template.set_first_request(
                parsed_data['method'],
                parsed_data['path'],
                parsed_data['headers'],
                parsed_data['body']
            )
            logger.debug("模板更新成功")
            
        except Exception as e:
            logger.error(f"更新模板失败: {str(e)}")
    
    def _show_management_view(self):
        """显示管理界面"""
        logger.info("显示管理界面")
        try:
            # 清除管理界面
            for widget in self.management_frame.winfo_children():
                widget.destroy()
            
            # 创建管理界面
            self.management_view = ManagementView(self.management_frame, self._switch_to_editor)
            self.management_view.pack(fill=tk.BOTH, expand=True)
            
            # 切换到管理界面
            self.notebook.select(0)
            logger.info("管理界面显示成功")
            
        except ImportError:
            messagebox.showinfo("提示", "管理界面功能正在开发中...")
            logger.error("管理界面导入失败")
    
    def _switch_to_editor(self, template=None):
        """切换到编辑界面"""
        logger.info("切换到编辑界面")
        if template:
            self.current_template = template
            # 确保面板已经创建后再更新
            if hasattr(self, 'basic_info_frame') and self.basic_info_frame is not None:
                self._update_ui()
        
        # 切换到编辑界面
        self.notebook.select(1)
        logger.info("编辑界面切换成功")
    
    def _switch_to_management(self):
        """切换到管理界面"""
        logger.info("切换到管理界面")
        # 刷新管理界面的模板列表
        if hasattr(self, 'management_view'):
            self.management_view._refresh_templates_keep_page()
        
        # 切换到管理界面
        self.notebook.select(0)
        logger.info("管理界面切换成功")
    
    def _on_closing(self):
        """窗口关闭事件"""
        logger.info("窗口关闭事件")
        if messagebox.askyesno("确认", "确定要退出程序吗？"):
            self.root.destroy()
            logger.info("程序退出")
    
    def _update_status(self, message: str):
        """更新状态栏"""
        self.status_var.set(f"wanheiqiyihu - {message}")
        logger.debug(f"状态栏更新: {message}")
    
    def run(self):
        """运行主窗口"""
        logger.info("启动主窗口")
        self.root.mainloop()
    
    def _save_to_undo_history(self):
        """保存当前状态到撤销历史"""
        logger.debug("保存到撤销历史")
        try:
            # 深拷贝当前模板
            template_copy = copy.deepcopy(self.current_template)
            
            # 添加到历史记录
            self.undo_history.append(template_copy)
            self.undo_index += 1
            
            # 限制历史记录数量
            if len(self.undo_history) > self.max_undo_history:
                self.undo_history.pop(0)
                self.undo_index -= 1
            
            logger.debug(f"撤销历史已保存，当前索引: {self.undo_index}")
            
        except Exception as e:
            logger.error(f"保存撤销历史失败: {e}")
    
    def _undo(self, event=None):
        """撤销操作"""
        logger.info("执行撤销操作")
        try:
            if self.undo_index > 0:
                # 回退到上一个状态
                self.undo_index -= 1
                self.current_template = copy.deepcopy(self.undo_history[self.undo_index])
                
                # 更新界面
                self._update_ui()
                self._update_status("已撤销")
                logger.info("撤销操作成功")
            else:
                logger.debug("没有可撤销的操作")
                self._update_status("没有可撤销的操作")
                
        except Exception as e:
            logger.error(f"撤销操作失败: {e}")
            self._update_status("撤销操作失败")
        
        return "break"  # 阻止事件继续传播 