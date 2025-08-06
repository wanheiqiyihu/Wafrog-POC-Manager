"""
模板管理窗口
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json

from ..database.db_manager import DatabaseManager


class TemplateManager:
    """模板管理器"""
    
    def __init__(self, parent):
        self.parent = parent
        self.db_manager = DatabaseManager()
        
        # 创建管理窗口
        self.window = tk.Toplevel(parent)
        self.window.title("模板管理")
        self.window.geometry("800x500")
        self.window.transient(parent)
        self.window.grab_set()
        
        self._create_widgets()
        self._setup_layout()
        self._bind_events()
        self._load_templates()
    
    def _create_widgets(self):
        """创建组件"""
        # 搜索框架
        search_frame = ttk.LabelFrame(self.window, text="搜索筛选")
        search_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # 搜索条件
        ttk.Label(search_frame, text="名称:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.name_var = tk.StringVar()
        self.name_entry = ttk.Entry(search_frame, textvariable=self.name_var, width=20)
        self.name_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=2)
        
        ttk.Label(search_frame, text="作者:").grid(row=0, column=2, sticky="w", padx=5, pady=2)
        self.author_var = tk.StringVar()
        self.author_entry = ttk.Entry(search_frame, textvariable=self.author_var, width=15)
        self.author_entry.grid(row=0, column=3, sticky="ew", padx=5, pady=2)
        
        # 搜索按钮
        ttk.Button(search_frame, text="搜索", command=self._search_templates).grid(row=0, column=4, padx=5, pady=2)
        ttk.Button(search_frame, text="重置", command=self._reset_search).grid(row=0, column=5, padx=5, pady=2)
        
        search_frame.columnconfigure(1, weight=1)
        search_frame.columnconfigure(3, weight=1)
        
        # 模板列表框架
        list_frame = ttk.LabelFrame(self.window, text="模板列表")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 创建树形视图
        columns = ("名称", "描述", "作者", "严重级别", "路径")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)
        
        # 设置列标题
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120)
        
        # 调整列宽
        self.tree.column("名称", width=150)
        self.tree.column("描述", width=200)
        self.tree.column("路径", width=150)
        
        # 滚动条
        tree_scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=tree_scrollbar.set)
        
        # 按钮框架
        btn_frame = ttk.Frame(self.window)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # 左侧按钮
        left_btn_frame = ttk.Frame(btn_frame)
        left_btn_frame.pack(side=tk.LEFT)
        
        ttk.Button(left_btn_frame, text="新建", command=self._new_template).pack(side=tk.LEFT, padx=2)
        ttk.Button(left_btn_frame, text="编辑", command=self._edit_template).pack(side=tk.LEFT, padx=2)
        ttk.Button(left_btn_frame, text="删除", command=self._delete_template).pack(side=tk.LEFT, padx=2)
        
        # 右侧按钮
        right_btn_frame = ttk.Frame(btn_frame)
        right_btn_frame.pack(side=tk.RIGHT)
        
        ttk.Button(right_btn_frame, text="导入", command=self._import_templates).pack(side=tk.LEFT, padx=2)
        ttk.Button(right_btn_frame, text="导出", command=self._export_templates).pack(side=tk.LEFT, padx=2)
        ttk.Button(right_btn_frame, text="统计", command=self._show_stats).pack(side=tk.LEFT, padx=2)
        ttk.Button(right_btn_frame, text="关闭", command=self.window.destroy).pack(side=tk.LEFT, padx=2)
        
        # 状态栏
        self.status_var = tk.StringVar()
        self.status_bar = ttk.Label(self.window, textvariable=self.status_var, relief=tk.SUNKEN)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def _setup_layout(self):
        """设置布局"""
        # 树形视图布局
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def _bind_events(self):
        """绑定事件"""
        # 双击编辑
        self.tree.bind("<Double-1>", lambda e: self._edit_template())
        
        # 搜索框回车键
        self.name_entry.bind("<Return>", lambda e: self._search_templates())
        self.author_entry.bind("<Return>", lambda e: self._search_templates())
    
    def _load_templates(self):
        """加载模板列表"""
        self.tree.delete(*self.tree.get_children())
        
        templates = self.db_manager.get_all_templates()
        for template in templates:
            self.tree.insert("", "end", values=(
                template.get_name(),
                template.get_description()[:50] + "..." if len(template.get_description()) > 50 else template.get_description(),
                template.get_author(),
                template.get_severity(),
                template.get_path()
            ))
        
        self.status_var.set(f"共 {len(templates)} 个模板")
    
    def _search_templates(self):
        """搜索模板"""
        name = self.name_var.get().strip()
        author = self.author_var.get().strip()
        
        templates = self.db_manager.search_templates(
            name=name if name else None,
            author=author if author else None
        )
        
        self.tree.delete(*self.tree.get_children())
        for template in templates:
            self.tree.insert("", "end", values=(
                template.get_name(),
                template.get_description()[:50] + "..." if len(template.get_description()) > 50 else template.get_description(),
                template.get_author(),
                template.get_severity(),
                template.get_path()
            ))
        
        self.status_var.set(f"搜索到 {len(templates)} 个模板")
    
    def _reset_search(self):
        """重置搜索"""
        self.name_var.set("")
        self.author_var.set("")
        self._load_templates()
    
    def _new_template(self):
        """新建模板"""
        messagebox.showinfo("提示", "新建模板功能需要集成编辑器")
    
    def _edit_template(self):
        """编辑模板"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("警告", "请先选择一个模板")
            return
        
        messagebox.showinfo("提示", "编辑模板功能需要集成编辑器")
    
    def _delete_template(self):
        """删除模板"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("警告", "请先选择一个模板")
            return
        
        if messagebox.askyesno("确认", "确定要删除选中的模板吗？"):
            messagebox.showinfo("提示", "删除功能需要完善")
    
    def _import_templates(self):
        """导入模板"""
        file_path = filedialog.askopenfilename(
            title="选择模板文件",
            filetypes=[("JSON文件", "*.json"), ("YAML文件", "*.yaml;*.yml"), ("所有文件", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    if file_path.endswith('.json'):
                        templates_data = json.load(f)
                    else:
                        import yaml
                        templates_data = yaml.safe_load(f)
                
                if isinstance(templates_data, list):
                    imported_count = self.db_manager.import_templates(templates_data)
                    messagebox.showinfo("导入结果", f"成功导入 {imported_count} 个模板")
                else:
                    # 单个模板
                    imported_count = self.db_manager.import_templates([templates_data])
                    messagebox.showinfo("导入结果", f"成功导入 {imported_count} 个模板")
                
                self._load_templates()
                
            except Exception as e:
                messagebox.showerror("错误", f"导入失败: {str(e)}")
    
    def _export_templates(self):
        """导出模板"""
        selection = self.tree.selection()
        
        if not selection:
            # 导出所有模板
            templates_data = self.db_manager.export_templates()
        else:
            # 导出选中的模板
            templates_data = self.db_manager.export_templates()
        
        if templates_data:
            file_path = filedialog.asksaveasfilename(
                title="保存模板文件",
                defaultextension=".json",
                filetypes=[("JSON文件", "*.json"), ("YAML文件", "*.yaml"), ("所有文件", "*.*")]
            )
            
            if file_path:
                try:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        json.dump(templates_data, f, indent=2, ensure_ascii=False)
                    
                    messagebox.showinfo("导出结果", f"成功导出 {len(templates_data)} 个模板")
                    
                except Exception as e:
                    messagebox.showerror("错误", f"导出失败: {str(e)}")
    
    def _show_stats(self):
        """显示统计信息"""
        stats_window = tk.Toplevel(self.window)
        stats_window.title("模板统计")
        stats_window.geometry("400x300")
        stats_window.transient(self.window)
        
        # 获取统计信息
        total_count = self.db_manager.get_template_count()
        severity_stats = self.db_manager.get_severity_stats()
        author_stats = self.db_manager.get_author_stats()
        
        # 显示统计信息
        stats_text = f"""
模板总数: {total_count}

严重级别分布:
"""
        for severity, count in severity_stats.items():
            stats_text += f"  {severity}: {count}\n"
        
        stats_text += "\n作者分布:\n"
        for author, count in list(author_stats.items())[:10]:  # 显示前10名
            stats_text += f"  {author}: {count}\n"
        
        text_widget = tk.Text(stats_window, wrap=tk.WORD)
        text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        text_widget.insert(1.0, stats_text)
        text_widget.config(state=tk.DISABLED) 