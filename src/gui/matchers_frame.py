"""
匹配器面板
"""
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Callable, Dict, Any, List

from ..models.afrog_template import AfrogTemplate



class MatchersFrame(ttk.LabelFrame):
    """匹配器面板"""
    
    def __init__(self, parent, callback: Callable[[], None]):
        super().__init__(parent, text="匹配器")
        self.callback = callback
        self.template = None
        
        self._create_widgets()
        self._setup_layout()
    
    def _create_widgets(self):
        """创建组件"""
        # 匹配器列表
        self.matchers_listbox = tk.Listbox(self, height=6)
        self.matchers_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 按钮框架
        btn_frame = ttk.Frame(self)
        btn_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=5)
        
        ttk.Button(btn_frame, text="添加", command=self._add_matcher).pack(fill=tk.X, pady=2)
        ttk.Button(btn_frame, text="编辑", command=self._edit_matcher).pack(fill=tk.X, pady=2)
        ttk.Button(btn_frame, text="删除", command=self._delete_matcher).pack(fill=tk.X, pady=2)
        ttk.Button(btn_frame, text="上移", command=self._move_up).pack(fill=tk.X, pady=2)
        ttk.Button(btn_frame, text="下移", command=self._move_down).pack(fill=tk.X, pady=2)
    
    def _setup_layout(self):
        """设置布局"""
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
        
        # 从列表框中重建匹配器数据
        matchers = []
        for i in range(self.matchers_listbox.size()):
            matcher_text = self.matchers_listbox.get(i)
            # 这里需要解析匹配器文本，实际应用中可能需要更复杂的解析
            # 简化处理：假设存储的是JSON格式的字符串
            try:
                import json
                matcher_data = json.loads(matcher_text)
                matchers.append(matcher_data)
            except:
                # 如果解析失败，创建简单的匹配器
                matchers.append({"type": "word", "words": [matcher_text]})
        
        self.template.set_matchers(matchers)
    
    def _add_matcher(self):
        """添加匹配器"""
        dialog = MatcherDialog(self)
        if dialog.result:
            matcher_data = dialog.result
            # 显示匹配器信息
            display_text = self._format_matcher_display(matcher_data)
            self.matchers_listbox.insert(tk.END, display_text)
            self._on_changed()
    
    def _edit_matcher(self):
        """编辑匹配器"""
        selection = self.matchers_listbox.curselection()
        if not selection:
            messagebox.showwarning("警告", "请先选择一个匹配器")
            return
        
        index = selection[0]
        # 这里需要从显示文本中解析出原始数据
        # 简化处理：创建新的匹配器
        dialog = MatcherDialog(self)
        if dialog.result:
            matcher_data = dialog.result
            display_text = self._format_matcher_display(matcher_data)
            self.matchers_listbox.delete(index)
            self.matchers_listbox.insert(index, display_text)
            self._on_changed()
    
    def _delete_matcher(self):
        """删除匹配器"""
        selection = self.matchers_listbox.curselection()
        if selection:
            self.matchers_listbox.delete(selection[0])
            self._on_changed()
    
    def _move_up(self):
        """上移匹配器"""
        selection = self.matchers_listbox.curselection()
        if selection and selection[0] > 0:
            index = selection[0]
            text = self.matchers_listbox.get(index)
            self.matchers_listbox.delete(index)
            self.matchers_listbox.insert(index - 1, text)
            self.matchers_listbox.selection_set(index - 1)
            self._on_changed()
    
    def _move_down(self):
        """下移匹配器"""
        selection = self.matchers_listbox.curselection()
        if selection and selection[0] < self.matchers_listbox.size() - 1:
            index = selection[0]
            text = self.matchers_listbox.get(index)
            self.matchers_listbox.delete(index)
            self.matchers_listbox.insert(index + 1, text)
            self.matchers_listbox.selection_set(index + 1)
            self._on_changed()
    
    def _format_matcher_display(self, matcher_data: Dict[str, Any]) -> str:
        """格式化匹配器显示文本"""
        matcher_type = matcher_data.get("type", "unknown")
        
        if matcher_type == "word":
            words = matcher_data.get("words", [])
            return f"Word: {', '.join(words)}"
        elif matcher_type == "regex":
            regex = matcher_data.get("regex", "")
            return f"Regex: {regex}"
        elif matcher_type == "status":
            status = matcher_data.get("status", [])
            return f"Status: {', '.join(map(str, status))}"
        elif matcher_type == "binary":
            binary = matcher_data.get("binary", "")
            return f"Binary: {binary[:50]}{'...' if len(binary) > 50 else ''}"
        elif matcher_type == "dsl":
            dsl = matcher_data.get("dsl", "")
            return f"DSL: {dsl[:50]}{'...' if len(dsl) > 50 else ''}"
        elif matcher_type == "size":
            min_size = matcher_data.get("min", "")
            max_size = matcher_data.get("max", "")
            return f"Size: {min_size}-{max_size}"
        elif matcher_type == "expression":
            expression = matcher_data.get("expression", "")
            # 截断过长的表达式
            if len(expression) > 50:
                return f"Expression: {expression[:50]}..."
            else:
                return f"Expression: {expression}"
        else:
            return str(matcher_data)
    
    def set_template(self, template: AfrogTemplate):
        """设置模板数据"""
        self.template = template
        
        # 更新匹配器列表
        self.matchers_listbox.delete(0, tk.END)
        for matcher in template.get_matchers():
            display_text = self._format_matcher_display(matcher)
            self.matchers_listbox.insert(tk.END, display_text)
    



class MatcherDialog:
    """匹配器编辑对话框"""
    
    def __init__(self, parent):
        self.result = None
        
        # 创建对话框
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("编辑匹配器")
        self.dialog.geometry("400x300")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # 居中显示
        self.dialog.geometry("+%d+%d" % (parent.winfo_rootx() + 50, parent.winfo_rooty() + 50))
        
        # 创建组件
        self._create_widgets()
        self._setup_layout()
        
        # 等待对话框关闭
        self.dialog.wait_window()
    
    def _create_widgets(self):
        """创建组件"""
        # 匹配器类型
        ttk.Label(self.dialog, text="类型:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.type_var = tk.StringVar(value="word")
        self.type_combo = ttk.Combobox(
            self.dialog,
            textvariable=self.type_var,
            values=["word", "regex", "status", "binary", "dsl", "size", "expression"],
            state="readonly",
            width=15
        )
        self.type_combo.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        
        # 绑定类型变化事件
        self.type_var.trace("w", lambda *args: self._on_type_changed())
        
        # 创建不同类型的输入框架
        self._create_word_frame()
        self._create_regex_frame()
        self._create_status_frame()
        self._create_binary_frame()
        self._create_dsl_frame()
        self._create_size_frame()
        self._create_expression_frame()
        
        # 按钮
        btn_frame = ttk.Frame(self.dialog)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=10)
        
        ttk.Button(btn_frame, text="确定", command=self._ok).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="取消", command=self._cancel).pack(side=tk.LEFT, padx=5)
    
    def _create_word_frame(self):
        """创建word类型框架"""
        self.word_frame = ttk.LabelFrame(self.dialog, text="Word匹配")
        self.word_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=5, pady=5)
        
        ttk.Label(self.word_frame, text="关键词:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.words_text = tk.Text(self.word_frame, height=4, width=40)
        self.words_text.grid(row=0, column=1, sticky="ew", padx=5, pady=2)
        ttk.Label(self.word_frame, text="(每行一个关键词)").grid(row=1, column=1, sticky="w", padx=5)
        
        self.word_frame.columnconfigure(1, weight=1)
    
    def _create_regex_frame(self):
        """创建regex类型框架"""
        self.regex_frame = ttk.LabelFrame(self.dialog, text="Regex匹配")
        self.regex_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=5, pady=5)
        
        ttk.Label(self.regex_frame, text="正则表达式:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.regex_var = tk.StringVar()
        self.regex_entry = ttk.Entry(self.regex_frame, textvariable=self.regex_var, width=40)
        self.regex_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=2)
        
        self.regex_frame.columnconfigure(1, weight=1)
    
    def _create_status_frame(self):
        """创建status类型框架"""
        self.status_frame = ttk.LabelFrame(self.dialog, text="Status匹配")
        self.status_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=5, pady=5)
        
        ttk.Label(self.status_frame, text="状态码:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.status_text = tk.Text(self.status_frame, height=4, width=40)
        self.status_text.grid(row=0, column=1, sticky="ew", padx=5, pady=2)
        ttk.Label(self.status_frame, text="(每行一个状态码)").grid(row=1, column=1, sticky="w", padx=5)
        
        self.status_frame.columnconfigure(1, weight=1)
    
    def _create_binary_frame(self):
        """创建binary类型框架"""
        self.binary_frame = ttk.LabelFrame(self.dialog, text="Binary匹配")
        self.binary_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=5, pady=5)
        
        ttk.Label(self.binary_frame, text="二进制数据:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.binary_text = tk.Text(self.binary_frame, height=4, width=40)
        self.binary_text.grid(row=0, column=1, sticky="ew", padx=5, pady=2)
        ttk.Label(self.binary_frame, text="(十六进制格式)").grid(row=1, column=1, sticky="w", padx=5)
        
        self.binary_frame.columnconfigure(1, weight=1)
    
    def _create_dsl_frame(self):
        """创建dsl类型框架"""
        self.dsl_frame = ttk.LabelFrame(self.dialog, text="DSL匹配")
        self.dsl_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=5, pady=5)
        
        ttk.Label(self.dsl_frame, text="DSL表达式:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.dsl_text = tk.Text(self.dsl_frame, height=4, width=40)
        self.dsl_text.grid(row=0, column=1, sticky="ew", padx=5, pady=2)
        ttk.Label(self.dsl_frame, text="(DSL语法)").grid(row=1, column=1, sticky="w", padx=5)
        
        self.dsl_frame.columnconfigure(1, weight=1)
    
    def _create_size_frame(self):
        """创建size类型框架"""
        self.size_frame = ttk.LabelFrame(self.dialog, text="Size匹配")
        self.size_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=5, pady=5)
        
        ttk.Label(self.size_frame, text="最小大小:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.min_size_var = tk.StringVar()
        self.min_size_entry = ttk.Entry(self.size_frame, textvariable=self.min_size_var, width=20)
        self.min_size_entry.grid(row=0, column=1, sticky="w", padx=5, pady=2)
        
        ttk.Label(self.size_frame, text="最大大小:").grid(row=1, column=0, sticky="w", padx=5, pady=2)
        self.max_size_var = tk.StringVar()
        self.max_size_entry = ttk.Entry(self.size_frame, textvariable=self.max_size_var, width=20)
        self.max_size_entry.grid(row=1, column=1, sticky="w", padx=5, pady=2)
        
        self.size_frame.columnconfigure(1, weight=1)
    
    def _create_expression_frame(self):
        """创建expression类型框架"""
        self.expression_frame = ttk.LabelFrame(self.dialog, text="Expression匹配")
        self.expression_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=5, pady=5)
        
        ttk.Label(self.expression_frame, text="DSL表达式:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.expression_text = tk.Text(self.expression_frame, height=6, width=40)
        self.expression_text.grid(row=0, column=1, sticky="ew", padx=5, pady=2)
        ttk.Label(self.expression_frame, text="(DSL语法，如: response.status == 200)").grid(row=1, column=1, sticky="w", padx=5)
        
        self.expression_frame.columnconfigure(1, weight=1)
    
    def _setup_layout(self):
        """设置布局"""
        self.dialog.columnconfigure(1, weight=1)
        
        # 初始显示
        self._on_type_changed()
    
    def _on_type_changed(self):
        """类型变化时的处理"""
        matcher_type = self.type_var.get()
        
        # 隐藏所有框架
        self.word_frame.grid_remove()
        self.regex_frame.grid_remove()
        self.status_frame.grid_remove()
        self.binary_frame.grid_remove()
        self.dsl_frame.grid_remove()
        self.size_frame.grid_remove()
        self.expression_frame.grid_remove()
        
        # 显示对应框架
        if matcher_type == "word":
            self.word_frame.grid()
        elif matcher_type == "regex":
            self.regex_frame.grid()
        elif matcher_type == "status":
            self.status_frame.grid()
        elif matcher_type == "binary":
            self.binary_frame.grid()
        elif matcher_type == "dsl":
            self.dsl_frame.grid()
        elif matcher_type == "size":
            self.size_frame.grid()
        elif matcher_type == "expression":
            self.expression_frame.grid()
    
    def _ok(self):
        """确定按钮"""
        matcher_type = self.type_var.get()
        matcher_data = {"type": matcher_type}
        
        if matcher_type == "word":
            words_text = self.words_text.get(1.0, tk.END).strip()
            if words_text:
                words = [word.strip() for word in words_text.split('\n') if word.strip()]
                matcher_data["words"] = words
            else:
                messagebox.showwarning("警告", "请输入关键词")
                return
        
        elif matcher_type == "regex":
            regex = self.regex_var.get().strip()
            if regex:
                matcher_data["regex"] = regex
            else:
                messagebox.showwarning("警告", "请输入正则表达式")
                return
        
        elif matcher_type == "status":
            status_text = self.status_text.get(1.0, tk.END).strip()
            if status_text:
                status_codes = []
                for line in status_text.split('\n'):
                    line = line.strip()
                    if line:
                        try:
                            status_codes.append(int(line))
                        except ValueError:
                            messagebox.showwarning("警告", f"无效的状态码: {line}")
                            return
                matcher_data["status"] = status_codes
            else:
                messagebox.showwarning("警告", "请输入状态码")
                return
        
        elif matcher_type == "binary":
            binary_text = self.binary_text.get(1.0, tk.END).strip()
            if binary_text:
                matcher_data["binary"] = binary_text
            else:
                messagebox.showwarning("警告", "请输入二进制数据")
                return
        
        elif matcher_type == "dsl":
            dsl_text = self.dsl_text.get(1.0, tk.END).strip()
            if dsl_text:
                matcher_data["dsl"] = dsl_text
            else:
                messagebox.showwarning("警告", "请输入DSL表达式")
                return
        
        elif matcher_type == "size":
            min_size = self.min_size_var.get().strip()
            max_size = self.max_size_var.get().strip()
            if min_size or max_size:
                if min_size:
                    try:
                        matcher_data["min"] = int(min_size)
                    except ValueError:
                        messagebox.showwarning("警告", "最小大小必须是数字")
                        return
                if max_size:
                    try:
                        matcher_data["max"] = int(max_size)
                    except ValueError:
                        messagebox.showwarning("警告", "最大大小必须是数字")
                        return
            else:
                messagebox.showwarning("警告", "请输入至少一个大小值")
                return
        
        elif matcher_type == "expression":
            expression = self.expression_text.get("1.0", tk.END).strip()
            if expression:
                matcher_data["expression"] = expression
            else:
                messagebox.showwarning("警告", "请输入DSL表达式")
                return
        
        self.result = matcher_data
        self.dialog.destroy()
    
    def _cancel(self):
        """取消按钮"""
        self.dialog.destroy() 