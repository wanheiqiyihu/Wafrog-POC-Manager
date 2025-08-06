"""
基本信息面板
"""
import tkinter as tk
from tkinter import ttk
from typing import Callable

from ..models.afrog_template import AfrogTemplate



class BasicInfoFrame(ttk.LabelFrame):
    """基本信息面板"""
    
    def __init__(self, parent, callback: Callable[[], None]):
        super().__init__(parent, text="基本信息")
        self.callback = callback
        self.template = None
        
        self._create_widgets()
        self._setup_layout()
    
    def _create_widgets(self):
        """创建组件"""
        # 模板名称
        ttk.Label(self, text="模板名称:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.name_var = tk.StringVar()
        self.name_entry = ttk.Entry(self, textvariable=self.name_var, width=50)
        self.name_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=2)
        
        # 描述
        ttk.Label(self, text="描述:").grid(row=1, column=0, sticky="w", padx=5, pady=2)
        self.description_var = tk.StringVar()
        self.description_entry = ttk.Entry(self, textvariable=self.description_var, width=50)
        self.description_entry.grid(row=1, column=1, sticky="ew", padx=5, pady=2)
        
        # 作者
        ttk.Label(self, text="作者:").grid(row=2, column=0, sticky="w", padx=5, pady=2)
        self.author_var = tk.StringVar()
        self.author_entry = ttk.Entry(self, textvariable=self.author_var, width=50)
        self.author_entry.grid(row=2, column=1, sticky="ew", padx=5, pady=2)
        
        # 严重级别
        ttk.Label(self, text="严重级别:").grid(row=3, column=0, sticky="w", padx=5, pady=2)
        self.severity_var = tk.StringVar()
        self.severity_combo = ttk.Combobox(
            self, 
            textvariable=self.severity_var,
            values=["info", "low", "medium", "high", "critical"],
            state="readonly",
            width=20
        )
        self.severity_combo.grid(row=3, column=1, sticky="w", padx=5, pady=2)
        
        # 标签
        ttk.Label(self, text="标签:").grid(row=4, column=0, sticky="w", padx=5, pady=2)
        self.tags_var = tk.StringVar()
        self.tags_entry = ttk.Entry(self, textvariable=self.tags_var, width=50)
        self.tags_entry.grid(row=4, column=1, sticky="ew", padx=5, pady=2)
        ttk.Label(self, text="(用逗号分隔)").grid(row=4, column=2, sticky="w", padx=2, pady=2)
        
        # 参考链接
        ttk.Label(self, text="参考链接:").grid(row=5, column=0, sticky="w", padx=5, pady=2)
        self.reference_var = tk.StringVar()
        self.reference_entry = ttk.Entry(self, textvariable=self.reference_var, width=50)
        self.reference_entry.grid(row=5, column=1, sticky="ew", padx=5, pady=2)
        ttk.Label(self, text="(用逗号分隔)").grid(row=5, column=2, sticky="w", padx=2, pady=2)
        
        # 创建时间
        ttk.Label(self, text="创建时间:").grid(row=6, column=0, sticky="w", padx=5, pady=2)
        self.created_var = tk.StringVar()
        self.created_entry = ttk.Entry(self, textvariable=self.created_var, width=50)
        self.created_entry.grid(row=6, column=1, sticky="ew", padx=5, pady=2)
        ttk.Label(self, text="(格式: YYYY/MM/DD)").grid(row=6, column=2, sticky="w", padx=2, pady=2)
    
    def _setup_layout(self):
        """设置布局"""
        self.columnconfigure(1, weight=1)
        
        # 设置事件绑定
        self._setup_trace_bindings()
    
    def _setup_trace_bindings(self):
        """设置事件绑定"""
        self._name_trace_id = self.name_var.trace("w", lambda *args: self._on_changed())
        self._description_trace_id = self.description_var.trace("w", lambda *args: self._on_changed())
        self._author_trace_id = self.author_var.trace("w", lambda *args: self._on_changed())
        self._severity_trace_id = self.severity_var.trace("w", lambda *args: self._on_changed())
        self._tags_trace_id = self.tags_var.trace("w", lambda *args: self._on_changed())
        self._reference_trace_id = self.reference_var.trace("w", lambda *args: self._on_changed())
        self._created_trace_id = self.created_var.trace("w", lambda *args: self._on_changed())
        
        # 绑定粘贴快捷键
        self._bind_paste_shortcuts()
    
    def _bind_paste_shortcuts(self):
        """绑定粘贴快捷键"""
        # 为所有Entry控件绑定Ctrl+V
        for widget in [self.name_entry, self.description_entry, self.author_entry, self.tags_entry, self.reference_entry, self.created_entry]:
            widget.bind('<Control-v>', self._on_paste)
            widget.bind('<Control-V>', self._on_paste)
    
    def _on_paste(self, event):
        """处理粘贴事件"""
        try:
            # 获取剪贴板内容
            clipboard_content = self.clipboard_get()
            # 获取当前选中的文本范围
            selection = event.widget.selection_get()
            # 替换选中的文本
            event.widget.delete(0, tk.END)
            event.widget.insert(0, clipboard_content)
            # 阻止默认行为
            return "break"
        except:
            # 如果粘贴失败，使用默认行为
            pass
    
    def _on_changed(self):
        """数据变化时的回调"""
        if self.template:
            self._update_template()
            self.callback()
    
    def _update_template(self):
        """更新模板数据"""
        if not self.template:
            return
        
        self.template.set_name(self.name_var.get())
        self.template.set_description(self.description_var.get())
        self.template.set_author(self.author_var.get())
        self.template.set_severity(self.severity_var.get())
        
        # 处理标签
        tags_str = self.tags_var.get()
        if tags_str:
            self.template.set_tags([tag.strip() for tag in tags_str.split(",") if tag.strip()])
        else:
            self.template.set_tags([])
        
        # 处理参考链接
        reference_str = self.reference_var.get()
        if reference_str:
            self.template.set_reference([ref.strip() for ref in reference_str.split(",") if ref.strip()])
        else:
            self.template.set_reference([])
        
        # 处理创建时间
        self.template.set_created(self.created_var.get())
    
    def set_template(self, template: AfrogTemplate):
        """设置模板数据"""
        self.template = template
        
        # 暂时禁用事件绑定，避免触发_on_changed
        self.name_var.trace_remove("write", self._name_trace_id)
        self.description_var.trace_remove("write", self._description_trace_id)
        self.author_var.trace_remove("write", self._author_trace_id)
        self.severity_var.trace_remove("write", self._severity_trace_id)
        self.tags_var.trace_remove("write", self._tags_trace_id)
        self.reference_var.trace_remove("write", self._reference_trace_id)
        self.created_var.trace_remove("write", self._created_trace_id)
        
        # 更新界面
        self.name_var.set(template.get_name())
        self.description_var.set(template.get_description())
        self.author_var.set(template.get_author())
        self.severity_var.set(template.get_severity())
        self.tags_var.set(", ".join(template.get_tags()))
        self.reference_var.set(", ".join(template.get_reference()))
        self.created_var.set(template.get_created())
        
        # 重新绑定事件
        self._setup_trace_bindings()
    
 