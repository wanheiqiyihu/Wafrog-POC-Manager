"""
请求配置面板
"""
import tkinter as tk
from tkinter import ttk, scrolledtext
from typing import Callable, Dict

from ..models.afrog_template import AfrogTemplate



class RequestFrame(ttk.LabelFrame):
    """请求配置面板"""
    
    def __init__(self, parent, callback: Callable[[], None]):
        super().__init__(parent, text="请求配置")
        self.callback = callback
        self.template = None
        
        self._create_widgets()
        self._setup_layout()
    
    def _create_widgets(self):
        """创建组件"""
        # HTTP方法
        ttk.Label(self, text="HTTP方法:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.method_var = tk.StringVar(value="GET")
        self.method_combo = ttk.Combobox(
            self,
            textvariable=self.method_var,
            values=["GET", "POST", "PUT", "DELETE", "HEAD", "OPTIONS", "PATCH"],
            state="readonly",
            width=10
        )
        self.method_combo.grid(row=0, column=1, sticky="w", padx=5, pady=2)
        
        # 请求路径
        ttk.Label(self, text="请求路径:").grid(row=1, column=0, sticky="w", padx=5, pady=2)
        self.path_var = tk.StringVar()
        self.path_entry = ttk.Entry(self, textvariable=self.path_var, width=60)
        self.path_entry.grid(row=1, column=1, columnspan=2, sticky="ew", padx=5, pady=2)
        
        # 请求头
        ttk.Label(self, text="请求头:").grid(row=2, column=0, sticky="nw", padx=5, pady=2)
        self.headers_frame = ttk.Frame(self)
        self.headers_frame.grid(row=2, column=1, columnspan=2, sticky="ew", padx=5, pady=2)
        
        # 请求头列表
        self.headers_listbox = tk.Listbox(self.headers_frame, height=4)
        self.headers_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # 请求头按钮
        headers_btn_frame = ttk.Frame(self.headers_frame)
        headers_btn_frame.pack(side=tk.RIGHT, fill=tk.Y)
        
        ttk.Button(headers_btn_frame, text="添加", command=self._add_header).pack(fill=tk.X, pady=1)
        ttk.Button(headers_btn_frame, text="编辑", command=self._edit_header).pack(fill=tk.X, pady=1)
        ttk.Button(headers_btn_frame, text="删除", command=self._delete_header).pack(fill=tk.X, pady=1)
        
        # 请求体
        ttk.Label(self, text="请求体:").grid(row=3, column=0, sticky="nw", padx=5, pady=2)
        self.body_text = scrolledtext.ScrolledText(self, height=6, width=60)
        self.body_text.grid(row=3, column=1, columnspan=2, sticky="ew", padx=5, pady=2)
        
        # 变量定义区域
        ttk.Label(self, text="变量定义:").grid(row=4, column=0, sticky="nw", padx=5, pady=2)
        variables_frame = ttk.Frame(self)
        variables_frame.grid(row=4, column=1, columnspan=2, sticky="ew", padx=5, pady=2)
        
        # 变量列表
        self.variables_listbox = tk.Listbox(variables_frame, height=3)
        self.variables_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # 变量按钮
        variables_btn_frame = ttk.Frame(variables_frame)
        variables_btn_frame.pack(side=tk.RIGHT, fill=tk.Y)
        
        ttk.Button(variables_btn_frame, text="添加变量", command=self._add_variable).pack(fill=tk.X, pady=1)
        ttk.Button(variables_btn_frame, text="编辑变量", command=self._edit_variable).pack(fill=tk.X, pady=1)
        ttk.Button(variables_btn_frame, text="删除变量", command=self._delete_variable).pack(fill=tk.X, pady=1)
    
    def _setup_layout(self):
        """设置布局"""
        self.columnconfigure(1, weight=1)
        
        # 设置事件绑定
        self._setup_trace_bindings()
        self.body_text.bind("<KeyRelease>", lambda e: self._on_changed())
    
    def _on_changed(self):
        """数据变化时的回调"""
        if self.template:
            self._update_template()
            self.callback()
    
    def _update_template(self):
        """更新模板数据"""
        if not self.template:
            return
        
        method = self.method_var.get()
        path = self.path_var.get()
        body = self.body_text.get(1.0, tk.END).strip()
        
        # 更新请求头
        headers = {}
        for i in range(self.headers_listbox.size()):
            header_text = self.headers_listbox.get(i)
            if ":" in header_text:
                key, value = header_text.split(":", 1)
                headers[key.strip()] = value.strip()
        
        # 更新变量
        variables = {}
        for i in range(self.variables_listbox.size()):
            variable_text = self.variables_listbox.get(i)
            if "=" in variable_text:
                key, value = variable_text.split("=", 1)
                variables[key.strip()] = value.strip()
        
        # 设置第一个请求
        self.template.set_first_request(method, path, headers, body)
        
        # 设置变量
        self.template.set_variables(variables)
    
    def _add_header(self):
        """添加请求头"""
        dialog = HeaderDialog(self)
        if dialog.result:
            key, value = dialog.result
            header_text = f"{key}: {value}"
            self.headers_listbox.insert(tk.END, header_text)
            self._on_changed()
    
    def _edit_header(self):
        """编辑请求头"""
        selection = self.headers_listbox.curselection()
        if not selection:
            return
        
        index = selection[0]
        header_text = self.headers_listbox.get(index)
        
        if ":" in header_text:
            key, value = header_text.split(":", 1)
            dialog = HeaderDialog(self, key.strip(), value.strip())
            if dialog.result:
                new_key, new_value = dialog.result
                new_header_text = f"{new_key}: {new_value}"
                self.headers_listbox.delete(index)
                self.headers_listbox.insert(index, new_header_text)
                self._on_changed()
    
    def _delete_header(self):
        """删除请求头"""
        selection = self.headers_listbox.curselection()
        if selection:
            self.headers_listbox.delete(selection[0])
            self._on_changed()
    
    def _add_variable(self):
        """添加变量"""
        dialog = VariableDialog(self)
        if dialog.result:
            key, value = dialog.result
            variable_text = f"{key} = {value}"
            self.variables_listbox.insert(tk.END, variable_text)
            self._on_changed()
    
    def _edit_variable(self):
        """编辑变量"""
        selection = self.variables_listbox.curselection()
        if not selection:
            return
        
        index = selection[0]
        variable_text = self.variables_listbox.get(index)
        
        if "=" in variable_text:
            key, value = variable_text.split("=", 1)
            dialog = VariableDialog(self, key.strip(), value.strip())
            if dialog.result:
                new_key, new_value = dialog.result
                new_variable_text = f"{new_key} = {new_value}"
                self.variables_listbox.delete(index)
                self.variables_listbox.insert(index, new_variable_text)
                self._on_changed()
    
    def _delete_variable(self):
        """删除变量"""
        selection = self.variables_listbox.curselection()
        if selection:
            self.variables_listbox.delete(selection[0])
            self._on_changed()
    
    def set_template(self, template: AfrogTemplate):
        """设置模板数据"""
        self.template = template
        
        # 临时移除事件绑定，防止触发 _on_changed
        self.method_var.trace_remove("write", self._method_trace_id)
        self.path_var.trace_remove("write", self._path_trace_id)
        
        # 更新界面
        self.method_var.set(template.get_method())
        self.path_var.set(template.get_path())
        self.body_text.delete(1.0, tk.END)
        self.body_text.insert(1.0, template.get_body())
        
        # 更新请求头列表
        self.headers_listbox.delete(0, tk.END)
        for key, value in template.get_headers().items():
            self.headers_listbox.insert(tk.END, f"{key}: {value}")
        
        # 更新变量列表
        self.variables_listbox.delete(0, tk.END)
        for key, value in template.get_variables().items():
            self.variables_listbox.insert(tk.END, f"{key} = {value}")
        
        # 重新绑定事件
        self._setup_trace_bindings()
    

    
    def _setup_trace_bindings(self):
        """设置事件绑定"""
        self._method_trace_id = self.method_var.trace("w", lambda *args: self._on_changed())
        self._path_trace_id = self.path_var.trace("w", lambda *args: self._on_changed())


class HeaderDialog:
    """请求头编辑对话框"""
    
    def __init__(self, parent, key="", value=""):
        self.result = None
        
        # 创建对话框
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("编辑请求头")
        self.dialog.geometry("300x150")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # 居中显示
        self.dialog.geometry("+%d+%d" % (parent.winfo_rootx() + 50, parent.winfo_rooty() + 50))
        
        # 创建组件
        ttk.Label(self.dialog, text="键名:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.key_var = tk.StringVar(value=key)
        self.key_entry = ttk.Entry(self.dialog, textvariable=self.key_var, width=30)
        self.key_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        
        ttk.Label(self.dialog, text="值:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.value_var = tk.StringVar(value=value)
        self.value_entry = ttk.Entry(self.dialog, textvariable=self.value_var, width=30)
        self.value_entry.grid(row=1, column=1, sticky="ew", padx=5, pady=5)
        
        # 按钮
        btn_frame = ttk.Frame(self.dialog)
        btn_frame.grid(row=2, column=0, columnspan=2, pady=10)
        
        ttk.Button(btn_frame, text="确定", command=self._ok).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="取消", command=self._cancel).pack(side=tk.LEFT, padx=5)
        
        # 布局
        self.dialog.columnconfigure(1, weight=1)
        
        # 绑定回车键
        self.dialog.bind("<Return>", lambda e: self._ok())
        self.dialog.bind("<Escape>", lambda e: self._cancel())
        
        # 焦点设置
        if not key:
            self.key_entry.focus()
        else:
            self.value_entry.focus()
        
        # 等待对话框关闭
        self.dialog.wait_window()
    
    def _ok(self):
        """确定按钮"""
        key = self.key_var.get().strip()
        value = self.value_var.get().strip()
        
        if key and value:
            self.result = (key, value)
            self.dialog.destroy()
    
    def _cancel(self):
        """取消按钮"""
        self.dialog.destroy()


class VariableDialog:
    """变量编辑对话框"""
    
    def __init__(self, parent, key="", value=""):
        self.result = None
        
        # 创建对话框
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("编辑变量")
        self.dialog.geometry("300x150")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # 居中显示
        self.dialog.geometry("+%d+%d" % (parent.winfo_rootx() + 50, parent.winfo_rooty() + 50))
        
        # 创建组件
        ttk.Label(self.dialog, text="变量名:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.key_var = tk.StringVar(value=key)
        self.key_entry = ttk.Entry(self.dialog, textvariable=self.key_var, width=30)
        self.key_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        
        ttk.Label(self.dialog, text="变量值:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.value_var = tk.StringVar(value=value)
        self.value_entry = ttk.Entry(self.dialog, textvariable=self.value_var, width=30)
        self.value_entry.grid(row=1, column=1, sticky="ew", padx=5, pady=5)
        
        # 按钮
        btn_frame = ttk.Frame(self.dialog)
        btn_frame.grid(row=2, column=0, columnspan=2, pady=10)
        
        ttk.Button(btn_frame, text="确定", command=self._ok).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="取消", command=self._cancel).pack(side=tk.LEFT, padx=5)
        
        # 布局
        self.dialog.columnconfigure(1, weight=1)
        
        # 绑定回车键
        self.dialog.bind("<Return>", lambda e: self._ok())
        self.dialog.bind("<Escape>", lambda e: self._cancel())
        
        # 焦点设置
        if not key:
            self.key_entry.focus()
        else:
            self.value_entry.focus()
        
        # 等待对话框关闭
        self.dialog.wait_window()
    
    def _ok(self):
        """确定按钮"""
        key = self.key_var.get().strip()
        value = self.value_var.get().strip()
        
        if key and value:
            self.result = (key, value)
            self.dialog.destroy()
    
    def _cancel(self):
        """取消按钮"""
        self.dialog.destroy() 