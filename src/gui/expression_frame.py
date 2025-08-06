"""
表达式面板 - 用于编辑官方POC格式的顶层expression
"""
import tkinter as tk
from tkinter import ttk
import logging
from typing import Callable

logger = logging.getLogger(__name__)


class ExpressionFrame(ttk.LabelFrame):
    """表达式面板 - 编辑官方POC的顶层expression"""
    
    def __init__(self, parent, on_changed: Callable):
        super().__init__(parent, text="顶层表达式 (Expression)")
        self.on_changed = on_changed
        self.template = None
        
        self._create_widgets()
        self._setup_layout()
        self._bind_events()
        logger.debug("表达式面板初始化完成")
    
    def _create_widgets(self):
        """创建组件"""
        logger.debug("创建表达式面板组件")
        
        # 表达式构建框架
        expression_build_frame = ttk.Frame(self)
        expression_build_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # 规则选择下拉框
        ttk.Label(expression_build_frame, text="选择规则:").pack(side=tk.LEFT, padx=(0, 5))
        self.rule_var = tk.StringVar()
        self.rule_combo = ttk.Combobox(expression_build_frame, textvariable=self.rule_var, 
                                      values=[], width=10, state="readonly")
        self.rule_combo.pack(side=tk.LEFT, padx=(0, 5))
        
        # 操作符选择
        ttk.Label(expression_build_frame, text="操作符:").pack(side=tk.LEFT, padx=(10, 5))
        self.operator_var = tk.StringVar(value="&&")
        self.operator_combo = ttk.Combobox(expression_build_frame, textvariable=self.operator_var,
                                         values=["&&", "||", "!", "()"], width=8, state="readonly")
        self.operator_combo.pack(side=tk.LEFT, padx=(0, 5))
        
        # 添加按钮
        self.add_btn = ttk.Button(expression_build_frame, text="添加到表达式", command=self._add_to_expression)
        self.add_btn.pack(side=tk.LEFT, padx=(10, 0))
        
        # 清空按钮
        self.clear_btn = ttk.Button(expression_build_frame, text="清空表达式", command=self._clear_expression)
        self.clear_btn.pack(side=tk.LEFT, padx=(5, 0))
        
        # 表达式输入框
        ttk.Label(self, text="顶层表达式:").pack(anchor=tk.W, padx=5, pady=2)
        
        self.expression_var = tk.StringVar()
        self.expression_entry = ttk.Entry(self, textvariable=self.expression_var, width=80)
        self.expression_entry.pack(fill=tk.X, padx=5, pady=2)
        
        # 表达式说明
        help_text = """
表达式说明:
- r0() && r1() && r2()  # 所有规则都必须匹配
- r0() || r1()          # 任一规则匹配即可
- r0() && !r1()         # r0匹配且r1不匹配
- response.status == 200  # 直接匹配响应状态
- response.body.bcontains(b'admin')  # 响应体包含指定内容
        """
        
        help_label = ttk.Label(self, text=help_text, foreground="gray")
        help_label.pack(anchor=tk.W, padx=5, pady=5)
    
    def _setup_layout(self):
        """设置布局"""
        pass  # 布局已在创建组件时设置
    
    def _bind_events(self):
        """绑定事件"""
        self.expression_var.trace("w", lambda *args: self._on_expression_changed())
        
        # 绑定粘贴快捷键
        self._bind_paste_shortcuts()
    
    def _bind_paste_shortcuts(self):
        """绑定粘贴快捷键"""
        # 为表达式输入框绑定Ctrl+V
        self.expression_entry.bind('<Control-v>', self._on_paste)
        self.expression_entry.bind('<Control-V>', self._on_paste)
    
    def _on_paste(self, event):
        """处理粘贴事件"""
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
    
    def set_template(self, template):
        """设置模板"""
        logger.debug("设置模板到表达式面板")
        self.template = template
        self._load_expression()
        self._update_rule_list()
    
    def _load_expression(self):
        """加载表达式"""
        logger.debug("加载表达式")
        if self.template:
            expression = self.template.expression or ""
            self.expression_var.set(expression)
            logger.debug(f"加载表达式: {expression}")
    
    def _update_rule_list(self):
        """更新规则列表"""
        if self.template and self.template.rules:
            rule_names = list(self.template.rules.keys())
            self.rule_combo['values'] = rule_names
            if rule_names:
                self.rule_combo.set(rule_names[0])
            logger.debug(f"更新规则列表: {rule_names}")
    
    def _add_to_expression(self):
        """添加规则到表达式"""
        selected_rule = self.rule_var.get()
        operator = self.operator_var.get()
        current_expression = self.expression_var.get()
        
        if selected_rule:
            if operator == "()":
                # 添加括号包围的规则
                new_part = f"({selected_rule}())"
            elif operator == "!":
                # 添加否定规则
                new_part = f"!{selected_rule}()"
            else:
                # 添加普通规则
                new_part = f"{selected_rule}()"
            
            # 构建新表达式
            if current_expression:
                new_expression = f"{current_expression} {operator} {new_part}"
            else:
                new_expression = new_part
            
            self.expression_var.set(new_expression)
            logger.debug(f"添加规则到表达式: {new_expression}")
    
    def _clear_expression(self):
        """清空表达式"""
        self.expression_var.set("")
        logger.debug("清空表达式")
    
    def _on_expression_changed(self):
        """表达式变化事件"""
        if self.template:
            expression = self.expression_var.get()
            self.template.expression = expression
            self.on_changed()
            logger.debug(f"表达式已更新: {expression}") 