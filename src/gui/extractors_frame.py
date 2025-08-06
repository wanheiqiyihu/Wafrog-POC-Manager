"""
提取器面板
"""
import tkinter as tk
import json
from tkinter import ttk, messagebox
from typing import Callable, Dict, Any

from ..models.afrog_template import AfrogTemplate



class ExtractorsFrame(ttk.LabelFrame):
    """提取器面板"""
    
    def __init__(self, parent, callback: Callable[[], None]):
        super().__init__(parent, text="提取器")
        self.callback = callback
        self.template = None
        
        self._create_widgets()
        self._setup_layout()
    
    def _create_widgets(self):
        """创建组件"""
        # 提取器列表
        self.extractors_listbox = tk.Listbox(self, height=4)
        self.extractors_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 按钮框架
        btn_frame = ttk.Frame(self)
        btn_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=5)
        
        ttk.Button(btn_frame, text="添加", command=self._add_extractor).pack(fill=tk.X, pady=2)
        ttk.Button(btn_frame, text="编辑", command=self._edit_extractor).pack(fill=tk.X, pady=2)
        ttk.Button(btn_frame, text="删除", command=self._delete_extractor).pack(fill=tk.X, pady=2)
    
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
        
        # 从列表框中重建提取器数据
        extractors = []
        for i in range(self.extractors_listbox.size()):
            extractor_text = self.extractors_listbox.get(i)
            # 简化处理：创建简单的提取器
            extractors.append({"type": "regex", "regex": extractor_text})
        
        self.template.set_extractors(extractors)
    
    def _add_extractor(self):
        """添加提取器"""
        dialog = ExtractorDialog(self)
        if dialog.result:
            extractor_data = dialog.result
            display_text = self._format_extractor_display(extractor_data)
            self.extractors_listbox.insert(tk.END, display_text)
            self._on_changed()
    
    def _edit_extractor(self):
        """编辑提取器"""
        selection = self.extractors_listbox.curselection()
        if not selection:
            messagebox.showwarning("警告", "请先选择一个提取器")
            return
        
        index = selection[0]
        dialog = ExtractorDialog(self)
        if dialog.result:
            extractor_data = dialog.result
            display_text = self._format_extractor_display(extractor_data)
            self.extractors_listbox.delete(index)
            self.extractors_listbox.insert(index, display_text)
            self._on_changed()
    
    def _delete_extractor(self):
        """删除提取器"""
        selection = self.extractors_listbox.curselection()
        if selection:
            self.extractors_listbox.delete(selection[0])
            self._on_changed()
    
    def _format_extractor_display(self, extractor_data: Dict[str, Any]) -> str:
        """格式化提取器显示文本"""
        extractor_type = extractor_data.get("type", "unknown")
        
        if extractor_type == "regex":
            # 处理官方格式的提取器结构
            if "extractor" in extractor_data:
                extractor = extractor_data["extractor"]
                # 获取正则表达式和变量名
                regex = extractor.get("ext", extractor.get("search", ""))
                # 获取变量名（除了ext和search之外的其他键）
                variables = [k for k in extractor.keys() if k not in ["ext", "search"]]
                if variables:
                    return f"Regex: {regex} -> {', '.join(variables)}"
                else:
                    return f"Regex: {regex}"
            else:
                # 兼容旧格式
                regex = extractor_data.get("regex", "")
                return f"Regex: {regex}"
        elif extractor_type == "word":
            # 处理word类型提取器
            if "extractor" in extractor_data:
                extractor = extractor_data["extractor"]
                # word类型通常是键值对
                items = []
                for key, value in extractor.items():
                    items.append(f"{key}: {value}")
                return f"Word: {', '.join(items)}"
            else:
                return f"Word: {extractor_data}"
        elif extractor_type == "xpath":
            if "extractor" in extractor_data:
                extractor = extractor_data["extractor"]
                xpath = extractor.get("xpath", "")
                variables = [k for k in extractor.keys() if k != "xpath"]
                if variables:
                    return f"XPath: {xpath} -> {', '.join(variables)}"
                else:
                    return f"XPath: {xpath}"
            else:
                xpath = extractor_data.get("xpath", "")
                return f"XPath: {xpath}"
        elif extractor_type == "json":
            if "extractor" in extractor_data:
                extractor = extractor_data["extractor"]
                json_path = extractor.get("json", "")
                variables = [k for k in extractor.keys() if k != "json"]
                if variables:
                    return f"JSON: {json_path} -> {', '.join(variables)}"
                else:
                    return f"JSON: {json_path}"
            else:
                json_path = extractor_data.get("json", "")
                return f"JSON: {json_path}"
        elif extractor_type == "kval":
            if "extractor" in extractor_data:
                extractor = extractor_data["extractor"]
                kval = extractor.get("kval", "")
                variables = [k for k in extractor.keys() if k != "kval"]
                if variables:
                    return f"KVal: {kval} -> {', '.join(variables)}"
                else:
                    return f"KVal: {kval}"
            else:
                key = extractor_data.get("kval", "")
                return f"KVal: {key}"
        elif extractor_type == "part":
            if "extractor" in extractor_data:
                extractor = extractor_data["extractor"]
                part_name = extractor.get("part", "")
                variables = [k for k in extractor.keys() if k != "part"]
                if variables:
                    return f"Part: {part_name} -> {', '.join(variables)}"
                else:
                    return f"Part: {part_name}"
            else:
                part_name = extractor_data.get("part", "")
                return f"Part: {part_name}"
        elif extractor_type == "dsl":
            if "extractor" in extractor_data:
                extractor = extractor_data["extractor"]
                dsl_expression = extractor.get("dsl", "")
                variables = [k for k in extractor.keys() if k != "dsl"]
                if variables:
                    return f"DSL: {dsl_expression} -> {', '.join(variables)}"
                else:
                    return f"DSL: {dsl_expression}"
            else:
                dsl_expression = extractor_data.get("dsl", "")
                return f"DSL: {dsl_expression}"
        else:
            return str(extractor_data)
    
    def set_template(self, template: AfrogTemplate):
        """设置模板数据"""
        self.template = template
        
        # 更新提取器列表
        self.extractors_listbox.delete(0, tk.END)
        for extractor in template.get_extractors():
            display_text = self._format_extractor_display(extractor)
            self.extractors_listbox.insert(tk.END, display_text)
    



class ExtractorDialog:
    """提取器编辑对话框"""
    
    def __init__(self, parent):
        self.result = None
        
        # 创建对话框
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("编辑提取器")
        self.dialog.geometry("400x200")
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
        # 提取器类型
        ttk.Label(self.dialog, text="类型:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.type_var = tk.StringVar(value="regex")
        self.type_combo = ttk.Combobox(
            self.dialog,
            textvariable=self.type_var,
            values=["regex", "xpath", "json", "kval", "part", "word", "dsl"],
            state="readonly",
            width=15
        )
        self.type_combo.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        
        # 绑定类型变化事件
        self.type_var.trace("w", lambda *args: self._on_type_changed())
        
        # 创建不同类型的输入框架
        self._create_regex_frame()
        self._create_xpath_frame()
        self._create_json_frame()
        self._create_kval_frame()
        self._create_part_frame()
        self._create_word_frame()
        self._create_dsl_frame()
        
        # 按钮
        btn_frame = ttk.Frame(self.dialog)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=10)
        
        ttk.Button(btn_frame, text="确定", command=self._ok).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="取消", command=self._cancel).pack(side=tk.LEFT, padx=5)
    
    def _create_regex_frame(self):
        """创建regex类型框架"""
        self.regex_frame = ttk.LabelFrame(self.dialog, text="Regex提取")
        self.regex_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=5, pady=5)
        
        ttk.Label(self.regex_frame, text="正则表达式:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.regex_var = tk.StringVar()
        self.regex_entry = ttk.Entry(self.regex_frame, textvariable=self.regex_var, width=40)
        self.regex_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=2)
        
        self.regex_frame.columnconfigure(1, weight=1)
    
    def _create_xpath_frame(self):
        """创建xpath类型框架"""
        self.xpath_frame = ttk.LabelFrame(self.dialog, text="XPath提取")
        self.xpath_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=5, pady=5)
        
        ttk.Label(self.xpath_frame, text="XPath表达式:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.xpath_var = tk.StringVar()
        self.xpath_entry = ttk.Entry(self.xpath_frame, textvariable=self.xpath_var, width=40)
        self.xpath_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=2)
        
        self.xpath_frame.columnconfigure(1, weight=1)
    
    def _create_json_frame(self):
        """创建json类型框架"""
        self.json_frame = ttk.LabelFrame(self.dialog, text="JSON提取")
        self.json_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=5, pady=5)
        
        ttk.Label(self.json_frame, text="JSON路径:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.json_var = tk.StringVar()
        self.json_entry = ttk.Entry(self.json_frame, textvariable=self.json_var, width=40)
        self.json_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=2)
        
        self.json_frame.columnconfigure(1, weight=1)
    
    def _create_kval_frame(self):
        """创建kval类型框架"""
        self.kval_frame = ttk.LabelFrame(self.dialog, text="KVal提取")
        self.kval_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=5, pady=5)
        
        ttk.Label(self.kval_frame, text="键名:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.kval_key_var = tk.StringVar()
        self.kval_key_entry = ttk.Entry(self.kval_frame, textvariable=self.kval_key_var, width=40)
        self.kval_key_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=2)
        
        self.kval_frame.columnconfigure(1, weight=1)
    
    def _create_part_frame(self):
        """创建part类型框架"""
        self.part_frame = ttk.LabelFrame(self.dialog, text="Part提取")
        self.part_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=5, pady=5)
        
        ttk.Label(self.part_frame, text="部分名称:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.part_name_var = tk.StringVar()
        self.part_name_entry = ttk.Entry(self.part_frame, textvariable=self.part_name_var, width=40)
        self.part_name_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=2)
        
        self.part_frame.columnconfigure(1, weight=1)
    
    def _create_word_frame(self):
        """创建word类型框架"""
        self.word_frame = ttk.LabelFrame(self.dialog, text="Word提取")
        self.word_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=5, pady=5)
        
        ttk.Label(self.word_frame, text="键值对 (JSON格式):").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.word_var = tk.StringVar()
        self.word_entry = ttk.Entry(self.word_frame, textvariable=self.word_var, width=40)
        self.word_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=2)
        
        self.word_frame.columnconfigure(1, weight=1)
    
    def _create_dsl_frame(self):
        """创建dsl类型框架"""
        self.dsl_frame = ttk.LabelFrame(self.dialog, text="DSL提取")
        self.dsl_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=5, pady=5)
        
        ttk.Label(self.dsl_frame, text="DSL表达式:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.dsl_var = tk.StringVar()
        self.dsl_entry = ttk.Entry(self.dsl_frame, textvariable=self.dsl_var, width=40)
        self.dsl_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=2)
        
        self.dsl_frame.columnconfigure(1, weight=1)
    
    def _setup_layout(self):
        """设置布局"""
        self.dialog.columnconfigure(1, weight=1)
        
        # 初始显示
        self._on_type_changed()
    
    def _on_type_changed(self):
        """类型变化时的处理"""
        extractor_type = self.type_var.get()
        
        # 隐藏所有框架
        self.regex_frame.grid_remove()
        self.xpath_frame.grid_remove()
        self.json_frame.grid_remove()
        self.kval_frame.grid_remove()
        self.part_frame.grid_remove()
        self.word_frame.grid_remove()
        self.dsl_frame.grid_remove()
        
        # 显示对应框架
        if extractor_type == "regex":
            self.regex_frame.grid()
        elif extractor_type == "xpath":
            self.xpath_frame.grid()
        elif extractor_type == "json":
            self.json_frame.grid()
        elif extractor_type == "kval":
            self.kval_frame.grid()
        elif extractor_type == "part":
            self.part_frame.grid()
        elif extractor_type == "word":
            self.word_frame.grid()
        elif extractor_type == "dsl":
            self.dsl_frame.grid()
    
    def _ok(self):
        """确定按钮"""
        extractor_type = self.type_var.get()
        extractor_data = {"type": extractor_type}
        
        if extractor_type == "regex":
            regex = self.regex_var.get().strip()
            if regex:
                extractor_data["regex"] = regex
            else:
                messagebox.showwarning("警告", "请输入正则表达式")
                return
        
        elif extractor_type == "xpath":
            xpath = self.xpath_var.get().strip()
            if xpath:
                extractor_data["xpath"] = xpath
            else:
                messagebox.showwarning("警告", "请输入XPath表达式")
                return
        
        elif extractor_type == "json":
            json_path = self.json_var.get().strip()
            if json_path:
                extractor_data["json"] = json_path
            else:
                messagebox.showwarning("警告", "请输入JSON路径")
                return
        
        elif extractor_type == "kval":
            key = self.kval_key_var.get().strip()
            if key:
                extractor_data["kval"] = key
            else:
                messagebox.showwarning("警告", "请输入键名")
                return
        
        elif extractor_type == "part":
            part_name = self.part_name_var.get().strip()
            if part_name:
                extractor_data["part"] = part_name
            else:
                messagebox.showwarning("警告", "请输入部分名称")
                return
        
        elif extractor_type == "word":
            word_data = self.word_var.get().strip()
            if word_data:
                try:
                    # 尝试解析JSON字符串
                    extractor_data["extractor"] = json.loads(word_data)
                except json.JSONDecodeError:
                    messagebox.showwarning("警告", "请输入有效的JSON字符串")
                    return
            else:
                messagebox.showwarning("警告", "请输入键值对")
                return
        
        elif extractor_type == "dsl":
            dsl_expression = self.dsl_var.get().strip()
            if dsl_expression:
                extractor_data["dsl"] = dsl_expression
            else:
                messagebox.showwarning("警告", "请输入DSL表达式")
                return
        
        self.result = extractor_data
        self.dialog.destroy()
    
    def _cancel(self):
        """取消按钮"""
        self.dialog.destroy() 