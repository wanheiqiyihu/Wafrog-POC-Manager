"""
规则面板 - 用于编辑官方POC格式的rules部分
"""
import tkinter as tk
from tkinter import ttk, messagebox
import logging
from typing import Dict, Any, Callable

logger = logging.getLogger(__name__)


class RulesFrame(ttk.LabelFrame):
    """规则面板 - 编辑官方POC的rules部分"""
    
    def __init__(self, parent, on_changed: Callable):
        super().__init__(parent, text="规则配置 (Rules)")
        self.on_changed = on_changed
        self.template = None
        
        # 规则列表
        self.rules = {}  # 存储规则数据
        self.current_rule = None
        
        self._create_widgets()
        self._setup_layout()
        self._bind_events()
        logger.debug("规则面板初始化完成")
    
    def _create_widgets(self):
        """创建组件"""
        logger.debug("创建规则面板组件")
        
        # 规则列表框架
        rules_list_frame = ttk.Frame(self)
        rules_list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 规则列表标题
        ttk.Label(rules_list_frame, text="规则列表:").pack(anchor=tk.W)
        
        # 规则列表
        self.rules_listbox = tk.Listbox(rules_list_frame, height=8)
        rules_scrollbar = ttk.Scrollbar(rules_list_frame, orient="vertical", command=self.rules_listbox.yview)
        self.rules_listbox.configure(yscrollcommand=rules_scrollbar.set)
        
        # 规则列表布局
        self.rules_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        rules_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 规则操作按钮
        rules_btn_frame = ttk.Frame(rules_list_frame)
        rules_btn_frame.pack(fill=tk.X, pady=(5, 0))
        
        ttk.Button(rules_btn_frame, text="添加规则", command=self._add_rule).pack(side=tk.LEFT, padx=2)
        ttk.Button(rules_btn_frame, text="删除规则", command=self._delete_rule).pack(side=tk.LEFT, padx=2)
        ttk.Button(rules_btn_frame, text="复制规则", command=self._copy_rule).pack(side=tk.LEFT, padx=2)
        
        # 规则详情框架 - 使用标签页分离请求和表达式
        rule_detail_frame = ttk.LabelFrame(self, text="规则详情")
        rule_detail_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 规则ID
        ttk.Label(rule_detail_frame, text="规则ID:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.rule_id_var = tk.StringVar()
        self.rule_id_entry = ttk.Entry(rule_detail_frame, textvariable=self.rule_id_var, width=20)
        self.rule_id_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=2)
        
        # 创建标签页
        self.rule_notebook = ttk.Notebook(rule_detail_frame)
        self.rule_notebook.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=5, pady=5)
        
        # 请求配置标签页
        self._create_request_tab()
        
        # 表达式标签页
        self._create_expression_tab()
        
        # 配置列权重
        rule_detail_frame.columnconfigure(1, weight=1)
        rule_detail_frame.rowconfigure(1, weight=1)
    
    def _create_request_tab(self):
        """创建请求配置标签页"""
        request_frame = ttk.Frame(self.rule_notebook)
        self.rule_notebook.add(request_frame, text="请求配置")
        
        # 请求方法
        ttk.Label(request_frame, text="方法:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.method_var = tk.StringVar(value="GET")
        self.method_combo = ttk.Combobox(request_frame, textvariable=self.method_var, 
                                       values=["GET", "POST", "PUT", "DELETE", "HEAD", "OPTIONS", "PATCH"])
        self.method_combo.grid(row=0, column=1, sticky="ew", padx=5, pady=2)
        
        # 请求路径
        ttk.Label(request_frame, text="路径:").grid(row=1, column=0, sticky="w", padx=5, pady=2)
        self.path_var = tk.StringVar()
        self.path_entry = ttk.Entry(request_frame, textvariable=self.path_var, width=50)
        self.path_entry.grid(row=1, column=1, sticky="ew", padx=5, pady=2)
        
        # 请求头
        ttk.Label(request_frame, text="请求头:").grid(row=2, column=0, sticky="w", padx=5, pady=2)
        self.headers_text = tk.Text(request_frame, height=6, width=50)
        headers_scrollbar = ttk.Scrollbar(request_frame, orient="vertical", command=self.headers_text.yview)
        self.headers_text.configure(yscrollcommand=headers_scrollbar.set)
        self.headers_text.grid(row=2, column=1, sticky="ew", padx=5, pady=2)
        headers_scrollbar.grid(row=2, column=2, sticky="ns")
        
        # 请求体
        ttk.Label(request_frame, text="请求体:").grid(row=3, column=0, sticky="w", padx=5, pady=2)
        self.body_text = tk.Text(request_frame, height=6, width=50)
        body_scrollbar = ttk.Scrollbar(request_frame, orient="vertical", command=self.body_text.yview)
        self.body_text.configure(yscrollcommand=body_scrollbar.set)
        self.body_text.grid(row=3, column=1, sticky="ew", padx=5, pady=2)
        body_scrollbar.grid(row=3, column=2, sticky="ns")
        
        # 配置列权重
        request_frame.columnconfigure(1, weight=1)
    
    def _create_expression_tab(self):
        """创建表达式标签页"""
        expression_frame = ttk.Frame(self.rule_notebook)
        self.rule_notebook.add(expression_frame, text="匹配表达式")
        
        # 表达式输入框
        ttk.Label(expression_frame, text="表达式:").pack(anchor=tk.W, padx=5, pady=2)
        
        self.expression_var = tk.StringVar()
        self.expression_entry = ttk.Entry(expression_frame, textvariable=self.expression_var, width=80)
        self.expression_entry.pack(fill=tk.X, padx=5, pady=2)
        
        # 表达式说明
        help_text = """
表达式说明:
- response.status == 200  # 响应状态码为200
- response.body.bcontains(b'admin')  # 响应体包含指定内容
- response.body.bcontains(bytes(md5))  # 响应体包含变量内容
- response.headers.bcontains(b'Set-Cookie')  # 响应头包含指定内容
- response.body_size > 1000  # 响应体大小大于1000字节
        """
        
        help_label = ttk.Label(expression_frame, text=help_text, foreground="gray")
        help_label.pack(anchor=tk.W, padx=5, pady=5)
    
    def _setup_layout(self):
        """设置布局"""
        pass  # 布局已在创建组件时设置
    
    def _bind_events(self):
        """绑定事件"""
        # 规则列表选择事件
        self.rules_listbox.bind('<<ListboxSelect>>', self._on_rule_selected)
        
        # 输入框变化事件 - 添加防抖机制
        self.method_var.trace("w", lambda *args: self._on_rule_changed())
        self.path_var.trace("w", lambda *args: self._on_rule_changed())
        self.expression_var.trace("w", lambda *args: self._on_rule_changed())
        
        # 文本框变化事件
        self.headers_text.bind('<KeyRelease>', lambda e: self._on_rule_changed())
        self.body_text.bind('<KeyRelease>', lambda e: self._on_rule_changed())
        
        # 绑定粘贴快捷键
        self._bind_paste_shortcuts()
        
        # 添加标志位防止循环更新
        self._is_loading = False
    
    def _bind_paste_shortcuts(self):
        """绑定粘贴快捷键"""
        # 为所有Entry控件绑定Ctrl+V
        for widget in [self.rule_id_entry, self.path_entry]:
            widget.bind('<Control-v>', self._on_paste)
            widget.bind('<Control-V>', self._on_paste)
        
        # 为文本框绑定Ctrl+V
        for widget in [self.headers_text, self.body_text]:
            widget.bind('<Control-v>', self._on_text_paste)
            widget.bind('<Control-V>', self._on_text_paste)
    
    def _on_paste(self, event):
        """处理Entry粘贴事件"""
        try:
            # 获取剪贴板内容
            clipboard_content = self.clipboard_get()
            # 替换选中的文本
            event.widget.delete(0, tk.END)
            event.widget.insert(0, clipboard_content)
            # 阻止默认行为
            return "break"
        except:
            # 如果粘贴失败，使用默认行为
            pass
    
    def _on_text_paste(self, event):
        """处理Text粘贴事件"""
        try:
            # 获取剪贴板内容
            clipboard_content = self.clipboard_get()
            # 替换选中的文本
            event.widget.delete(tk.SEL_FIRST, tk.SEL_LAST)
            event.widget.insert(tk.INSERT, clipboard_content)
            # 阻止默认行为
            return "break"
        except:
            # 如果粘贴失败，使用默认行为
            pass
    
    def set_template(self, template):
        """设置模板"""
        logger.debug("设置模板到规则面板")
        self.template = template
        self._load_rules()
    
    def _load_rules(self):
        """加载规则"""
        logger.debug("加载规则")
        self.rules_listbox.delete(0, tk.END)
        self.rules = {}
        
        if self.template and self.template.rules:
            for rule_id, rule_data in self.template.rules.items():
                self.rules[rule_id] = rule_data
                request = rule_data.get('request', {})
                self.rules_listbox.insert(tk.END, f"{rule_id}: {request.get('method', 'GET')} {request.get('path', '/')}")
        
        logger.debug(f"加载了 {len(self.rules)} 个规则")
    
    def _on_rule_selected(self, event):
        """规则选择事件"""
        selection = self.rules_listbox.curselection()
        if selection:
            rule_id = list(self.rules.keys())[selection[0]]
            self._load_rule_detail(rule_id)
    
    def _load_rule_detail(self, rule_id):
        """加载规则详情"""
        logger.debug(f"加载规则详情: {rule_id}")
        
        # 设置加载标志，防止触发变化事件
        self._is_loading = True
        
        try:
            self.current_rule = rule_id
            rule_data = self.rules[rule_id]
            
            # 设置规则ID
            self.rule_id_var.set(rule_id)
            
            # 设置请求信息 - 使用当前规则的请求信息
            request = rule_data.get('request', {})
            self.method_var.set(request.get('method', 'GET'))
            self.path_var.set(request.get('path', ''))
            
            # 设置请求头
            headers = request.get('headers', {})
            headers_text = '\n'.join([f"{k}: {v}" for k, v in headers.items()])
            self.headers_text.delete(1.0, tk.END)
            self.headers_text.insert(1.0, headers_text)
            
            # 设置请求体
            body = request.get('body', '')
            self.body_text.delete(1.0, tk.END)
            self.body_text.insert(1.0, body)
            
            # 设置表达式
            expression = rule_data.get('expression', '')
            self.expression_var.set(expression)
            
            logger.debug(f"规则详情加载完成: {rule_id}")
            
        finally:
            # 恢复标志位
            self._is_loading = False
    
    def _add_rule(self):
        """添加规则"""
        logger.debug("添加规则")
        rule_id = f"r{len(self.rules)}"
        
        # 创建新规则
        new_rule = {
            'request': {
                'method': 'GET',
                'path': '/',
                'headers': {},
                'body': ''
            },
            'expression': 'response.status == 200'
        }
        
        self.rules[rule_id] = new_rule
        self._update_rules_list()
        self._update_template_rules()
        logger.info(f"添加规则成功: {rule_id}")
    
    def _delete_rule(self):
        """删除规则"""
        selection = self.rules_listbox.curselection()
        if selection:
            rule_id = list(self.rules.keys())[selection[0]]
            if messagebox.askyesno("确认", f"确定要删除规则 {rule_id} 吗？"):
                del self.rules[rule_id]
                self._update_rules_list()
                self._update_template_rules()
                logger.info(f"删除规则成功: {rule_id}")
    
    def _copy_rule(self):
        """复制规则"""
        selection = self.rules_listbox.curselection()
        if selection:
            rule_id = list(self.rules.keys())[selection[0]]
            new_rule_id = f"r{len(self.rules)}"
            
            # 深拷贝规则
            import copy
            new_rule = copy.deepcopy(self.rules[rule_id])
            self.rules[new_rule_id] = new_rule
            
            self._update_rules_list()
            self._update_template_rules()
            logger.info(f"复制规则成功: {rule_id} -> {new_rule_id}")
    
    def _update_rules_list(self):
        """更新规则列表"""
        self.rules_listbox.delete(0, tk.END)
        for rule_id, rule_data in self.rules.items():
            request = rule_data.get('request', {})
            self.rules_listbox.insert(tk.END, f"{rule_id}: {request.get('method', 'GET')} {request.get('path', '/')}")
    
    def _update_template_rules(self):
        """更新模板的规则"""
        if self.template:
            self.template.rules = self.rules.copy()
            self.on_changed()
            logger.debug("模板规则已更新")
            
            # 通知表达式面板更新规则列表
            if hasattr(self, 'expression_frame'):
                self.expression_frame._update_rule_list()
    
    def _on_rule_changed(self):
        """规则变化事件"""
        # 如果正在加载，不触发更新
        if self._is_loading:
            return
            
        if self.current_rule and self.current_rule in self.rules:
            # 更新当前规则
            rule_data = self.rules[self.current_rule]
            
            # 更新请求信息
            request = rule_data.get('request', {})
            request['method'] = self.method_var.get()
            request['path'] = self.path_var.get()
            
            # 更新请求头
            headers_text = self.headers_text.get(1.0, tk.END).strip()
            headers = {}
            if headers_text:
                for line in headers_text.split('\n'):
                    if ':' in line:
                        key, value = line.split(':', 1)
                        headers[key.strip()] = value.strip()
            request['headers'] = headers
            
            # 更新请求体
            request['body'] = self.body_text.get(1.0, tk.END).strip()
            
            # 更新表达式
            rule_data['expression'] = self.expression_var.get()
            
            # 更新模板
            self._update_template_rules()
            logger.debug(f"规则已更新: {self.current_rule}") 