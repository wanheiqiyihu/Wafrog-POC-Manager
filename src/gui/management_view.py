"""
管理界面
"""
import tkinter as tk
import sqlite3
from tkinter import ttk, messagebox, filedialog
from typing import Callable, List, Dict, Any, Optional

from ..models.afrog_template import AfrogTemplate
from ..database.db_manager import DatabaseManager
from ..utils.file_utils import load_template_from_file, save_template_to_file



class ManagementView(ttk.Frame):
    """管理界面"""
    
    def __init__(self, parent, switch_to_editor_callback: Callable):
        super().__init__(parent)
        self.switch_to_editor_callback = switch_to_editor_callback
        self.db_manager = DatabaseManager()
        
        # 当前筛选条件
        self.current_filters = {
            'name': '',
            'tags': '',
            'severity': 'all'
        }
        
        # 分页设置
        self.page_size = 50  # 默认每页显示50条
        self.current_page = 1
        self.total_templates = 0
        self.filtered_templates = []
        
        # 模板列表
        self.templates = []
        
        # 框选相关变量
        self.selection_start = None
        self.selection_end = None
        self.is_selecting = False
        self.mouse_down_x = 0
        self.mouse_down_y = 0
        
        # 创建界面组件
        self._create_widgets()
        self._setup_layout()
        self._load_templates()
    
    def _create_widgets(self):
        """创建界面组件"""
        # 顶部工具栏
        self.toolbar_frame = ttk.Frame(self)
        
        # 搜索筛选区域
        self.filter_frame = ttk.LabelFrame(self.toolbar_frame, text="搜索筛选")
        
        # 模板名称搜索
        ttk.Label(self.filter_frame, text="模板名称:").grid(row=0, column=0, sticky="w", padx=3, pady=2)
        self.name_filter_var = tk.StringVar()
        self.name_filter_entry = ttk.Entry(self.filter_frame, textvariable=self.name_filter_var, width=20)
        self.name_filter_entry.grid(row=0, column=1, sticky="ew", padx=3, pady=2)
        
        # 标签搜索
        ttk.Label(self.filter_frame, text="标签:").grid(row=0, column=2, sticky="w", padx=3, pady=2)
        self.tags_filter_var = tk.StringVar()
        self.tags_filter_entry = ttk.Entry(self.filter_frame, textvariable=self.tags_filter_var, width=15)
        self.tags_filter_entry.grid(row=0, column=3, sticky="ew", padx=3, pady=2)
        
        # 危害等级筛选
        ttk.Label(self.filter_frame, text="危害等级:").grid(row=0, column=4, sticky="w", padx=3, pady=2)
        self.severity_filter_var = tk.StringVar(value="all")
        self.severity_filter_combo = ttk.Combobox(
            self.filter_frame,
            textvariable=self.severity_filter_var,
            values=["all", "info", "low", "medium", "high", "critical"],
            state="readonly",
            width=10
        )
        self.severity_filter_combo.grid(row=0, column=5, sticky="w", padx=3, pady=2)
        
        # 搜索按钮
        ttk.Button(self.filter_frame, text="搜索", command=self._search_templates, width=6).grid(row=0, column=6, padx=3, pady=2)
        ttk.Button(self.filter_frame, text="重置", command=self._reset_filters, width=6).grid(row=0, column=7, padx=3, pady=2)
        
        # 分页设置
        ttk.Label(self.filter_frame, text="每页显示:").grid(row=0, column=8, sticky="w", padx=3, pady=2)
        self.page_size_var = tk.StringVar(value="50")
        self.page_size_combo = ttk.Combobox(
            self.filter_frame,
            textvariable=self.page_size_var,
            values=["10", "20", "50", "100", "500"],
            state="readonly",
            width=6
        )
        self.page_size_combo.grid(row=0, column=9, sticky="w", padx=3, pady=2)
        self.page_size_combo.bind("<<ComboboxSelected>>", self._on_page_size_changed)
        
        # 操作按钮区域
        self.action_frame = ttk.Frame(self.toolbar_frame)
        
        # 第一行按钮
        action_row1 = ttk.Frame(self.action_frame)
        action_row1.pack(side=tk.TOP, fill=tk.X)
        
        ttk.Button(action_row1, text="新建模板", command=self._new_template, width=8).pack(side=tk.LEFT, padx=1)
        ttk.Button(action_row1, text="编辑选中", command=self._edit_template, width=8).pack(side=tk.LEFT, padx=1)
        ttk.Button(action_row1, text="删除选中", command=self._delete_selected_templates, width=8).pack(side=tk.LEFT, padx=1)
        ttk.Button(action_row1, text="删除筛选", command=self._delete_filtered_templates, width=8).pack(side=tk.LEFT, padx=1)
        
        # 第二行按钮
        action_row2 = ttk.Frame(self.action_frame)
        action_row2.pack(side=tk.TOP, fill=tk.X)
        
        ttk.Button(action_row2, text="复制模板", command=self._copy_template, width=8).pack(side=tk.LEFT, padx=1)
        ttk.Button(action_row2, text="导入", command=self._import_templates, width=8).pack(side=tk.LEFT, padx=1)
        ttk.Button(action_row2, text="导出选中", command=self._export_templates, width=8).pack(side=tk.LEFT, padx=1)
        ttk.Button(action_row2, text="导出筛选", command=self._export_all_templates, width=8).pack(side=tk.LEFT, padx=1)
        
        # 第三行按钮
        action_row3 = ttk.Frame(self.action_frame)
        action_row3.pack(side=tk.TOP, fill=tk.X)
        
        ttk.Button(action_row3, text="刷新", command=self._load_templates, width=8).pack(side=tk.LEFT, padx=1)
        ttk.Button(action_row3, text="重新排序", command=self._reorder_templates, width=8).pack(side=tk.LEFT, padx=1)
        ttk.Button(action_row3, text="去重", command=self._deduplicate_templates, width=8).pack(side=tk.LEFT, padx=1)
        
        # 模板列表
        self.list_frame = ttk.LabelFrame(self, text="模板列表")
        
        # 创建树形视图
        columns = ("id", "name", "severity", "author", "description", "tags", "reference", "created", "path", "method")
        self.tree = ttk.Treeview(self.list_frame, columns=columns, show="headings", height=20)
        
        # 设置列标题
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="模板名称")
        self.tree.heading("severity", text="危害等级")
        self.tree.heading("author", text="作者")
        self.tree.heading("description", text="描述")
        self.tree.heading("tags", text="标签")
        self.tree.heading("reference", text="参考链接")
        self.tree.heading("created", text="创建时间")
        self.tree.heading("path", text="请求路径")
        self.tree.heading("method", text="HTTP方法")
        
        # 设置列宽
        self.tree.column("id", width=50)
        self.tree.column("name", width=150)
        self.tree.column("severity", width=80)
        self.tree.column("author", width=100)
        self.tree.column("description", width=150)
        self.tree.column("tags", width=100)
        self.tree.column("reference", width=120)
        self.tree.column("created", width=100)
        self.tree.column("path", width=150)
        self.tree.column("method", width=80)
        
        # 添加滚动条
        self.tree_scrollbar = ttk.Scrollbar(self.list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=self.tree_scrollbar.set)
        
        # 分页控件 - 移到页面底部
        self.pagination_frame = ttk.Frame(self)
        
        # 分页信息
        self.page_info_label = ttk.Label(self.pagination_frame, text="", font=("Arial", 10))
        
        # 分页按钮
        self.first_button = ttk.Button(self.pagination_frame, text="首页", command=self._first_page, width=8)
        self.prev_button = ttk.Button(self.pagination_frame, text="上一页", command=self._prev_page, width=8)
        self.next_button = ttk.Button(self.pagination_frame, text="下一页", command=self._next_page, width=8)
        self.last_button = ttk.Button(self.pagination_frame, text="末页", command=self._last_page, width=8)
        
        # 状态栏 - 已移除，使用主窗口状态栏
    
    def _setup_layout(self):
        """设置布局"""
        # 工具栏
        self.toolbar_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # 筛选区域
        self.filter_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.filter_frame.columnconfigure(1, weight=1)
        
        # 操作按钮区域
        self.action_frame.pack(side=tk.RIGHT, padx=5)
        
        # 模板列表
        self.list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 树形视图和滚动条
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.tree_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 分页控件布局 - 移到页面底部
        self.pagination_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # 分页按钮布局 - 使用简单直接的布局
        self.first_button.pack(side=tk.LEFT, padx=3)
        self.prev_button.pack(side=tk.LEFT, padx=3)
        self.page_info_label.pack(side=tk.LEFT, padx=15)
        self.next_button.pack(side=tk.LEFT, padx=3)
        self.last_button.pack(side=tk.LEFT, padx=3)
        
        # 绑定双击事件
        self.tree.bind("<Double-1>", self._on_template_double_click)
        
        # 绑定键盘事件 - Ctrl+A全选
        self.tree.bind("<Control-a>", self._select_all_templates)
        self.tree.bind("<Control-A>", self._select_all_templates)
        
        # 绑定鼠标事件 - 框选功能和Ctrl+单击多选
        self.tree.bind("<Button-1>", self._on_mouse_down, add="+")
        self.tree.bind("<B1-Motion>", self._on_mouse_drag, add="+")
        self.tree.bind("<ButtonRelease-1>", self._on_mouse_up, add="+")
        
        # 绑定键盘事件 - 取消选择
        self.tree.bind("<Escape>", self._clear_selection)
    
    def _load_templates(self):
        """加载模板列表"""
        try:
            self.templates = self.db_manager.get_all_templates()
            self.filtered_templates = self.templates.copy()
            self.total_templates = len(self.templates)
            self.current_page = 1
            self._refresh_tree()
            self._update_pagination()
            self._update_status(f"已加载 {self.total_templates} 个模板")
        except Exception as e:
            messagebox.showerror("错误", f"加载模板失败: {str(e)}")
    
    def _refresh_templates_keep_page(self):
        """刷新模板列表但保持当前页面"""
        try:
            # 保存当前页面
            current_page = self.current_page
            
            # 重新加载模板
            self.templates = self.db_manager.get_all_templates()
            self.filtered_templates = self.templates.copy()
            self.total_templates = len(self.templates)
            
            # 计算总页数
            total_pages = (self.total_templates + self.page_size - 1) // self.page_size
            if total_pages == 0:
                total_pages = 1
            
            # 保持当前页面，只有在当前页面超出范围时才调整
            if current_page > total_pages:
                self.current_page = total_pages
            else:
                self.current_page = current_page
            
            self._refresh_tree()
            self._update_pagination()
            self._update_status(f"已刷新模板列表，共 {self.total_templates} 个模板")
        except Exception as e:
            messagebox.showerror("错误", f"刷新模板失败: {str(e)}")
    
    def _refresh_tree(self):
        """刷新树形视图"""
        # 清空现有项目
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # 计算分页
        start_index = (self.current_page - 1) * self.page_size
        end_index = start_index + self.page_size
        current_page_templates = self.filtered_templates[start_index:end_index]
        
        # 添加当前页的模板到树形视图
        for template in current_page_templates:
            # 获取模板ID（需要从数据库查询）
            template_id = self._get_template_id_by_name(template.get_name())
            # 格式化标签显示
            tags_display = ", ".join(template.get_tags()) if template.get_tags() else ""
            # 格式化参考链接显示
            reference_display = ", ".join(template.get_reference()) if template.get_reference() else ""
            # 格式化创建时间显示
            created_display = template.get_created() if template.get_created() else ""
            
            self.tree.insert("", "end", values=(
                template_id,
                template.get_name(),
                template.get_severity(),
                template.get_author(),
                template.get_description()[:30] + "..." if len(template.get_description()) > 30 else template.get_description(),
                tags_display,
                reference_display,
                created_display,
                template.get_path(),
                template.get_method()
            ))
    
    def _search_templates(self):
        """搜索模板"""
        name_filter = self.name_filter_var.get().strip()
        tags_filter = self.tags_filter_var.get().strip()
        severity_filter = self.severity_filter_var.get()
        
        try:
            # 准备搜索参数
            search_params = {
                'name': name_filter if name_filter else None,
                'severity': severity_filter if severity_filter != "all" else None,
                'tags': [tag.strip() for tag in tags_filter.split(',')] if tags_filter else None
            }
            
            # 使用新的搜索方法
            self.filtered_templates = self.db_manager.search_templates(**search_params)
            
            self.total_templates = len(self.filtered_templates)
            self.current_page = 1
            self._refresh_tree()
            self._update_pagination()
            self._update_status(f"找到 {self.total_templates} 个模板")
        except Exception as e:
            messagebox.showerror("错误", f"搜索失败: {str(e)}")
    
    def _reset_filters(self):
        """重置筛选条件"""
        self.name_filter_var.set("")
        self.tags_filter_var.set("")
        self.severity_filter_var.set("all")
        self.filtered_templates = self.templates.copy()
        self.total_templates = len(self.templates)
        self.current_page = 1
        self._refresh_tree()
        self._update_pagination()
        self._update_status(f"已重置筛选条件，共 {self.total_templates} 个模板")
    
    def _new_template(self):
        """新建模板"""
        self.switch_to_editor_callback()
    
    def _edit_template(self):
        """编辑模板"""
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("警告", "请先选择一个模板")
            return
        
        # 获取选中的模板ID
        item = self.tree.item(selected_item[0])
        template_id = item['values'][0]  # 第一列现在是ID
        
        # 从数据库直接获取模板
        try:
            selected_template = self.db_manager.get_template(template_id)
            if selected_template:
                self.switch_to_editor_callback(selected_template)
            else:
                messagebox.showerror("错误", f"无法找到模板ID: {template_id}")
        except Exception as e:
            messagebox.showerror("错误", f"获取模板失败: {str(e)}")
    
    def _delete_selected_templates(self):
        """删除选中的模板"""
        selected_items = self.tree.selection()
        if not selected_items:
            messagebox.showwarning("警告", "请先选择要删除的模板")
            return
        
        # 获取选中的模板
        if len(selected_items) == 1:
            # 单个删除
            item = self.tree.item(selected_items[0])
            template_id = item['values'][0]  # 第一列是ID
            template_name = item['values'][1]  # 第二列是名称
            
            if messagebox.askyesno("确认删除", f"确定要删除模板 '{template_name}' 吗？"):
                try:
                    success = self.db_manager.delete_template(template_id)
                    if success:
                        self._refresh_templates_keep_page()
                        self._update_status(f"已删除模板: {template_name}")
                    else:
                        messagebox.showerror("错误", "删除模板失败")
                except Exception as e:
                    messagebox.showerror("错误", f"删除失败: {str(e)}")
        else:
            # 批量删除
            template_names = []
            template_ids = []
            for item_id in selected_items:
                item = self.tree.item(item_id)
                template_id = item['values'][0]
                template_name = item['values'][1]
                template_ids.append(template_id)
                template_names.append(template_name)
            
            # 确认批量删除
            result = messagebox.askyesno("确认批量删除", 
                f"确定要删除以下 {len(selected_items)} 个模板吗？\n\n" + 
                "\n".join([f"• {name}" for name in template_names]))
            
            if result:
                try:
                    deleted_count = 0
                    for template_id in template_ids:
                        success = self.db_manager.delete_template(template_id)
                        if success:
                            deleted_count += 1
                    
                    self._refresh_templates_keep_page()
                    self._update_status(f"已批量删除 {deleted_count} 个模板")
                except Exception as e:
                    messagebox.showerror("错误", f"批量删除模板失败: {str(e)}")
    
    def _delete_filtered_templates(self):
        """删除当前筛选条件下的所有模板"""
        # 获取当前筛选条件下的所有模板
        templates_to_delete = self.filtered_templates
        
        if not templates_to_delete:
            messagebox.showwarning("警告", "当前条件下没有模板可删除")
            return
        
        # 确认删除
        result = messagebox.askyesno("确认删除", 
            f"确定要删除当前筛选条件下的 {len(templates_to_delete)} 个模板吗？\n\n"
            "这将删除所有符合条件的模板，此操作不可恢复！")
        
        if not result:
            return
        
        try:
            deleted_count = 0
            failed_templates = []
            
            for template in templates_to_delete:
                try:
                    # 根据模板名称获取ID
                    template_id = self._get_template_id_by_name(template.get_name())
                    if template_id:
                        success = self.db_manager.delete_template(template_id)
                        if success:
                            deleted_count += 1
                        else:
                            failed_templates.append(template.get_name())
                    else:
                        failed_templates.append(template.get_name())
                except Exception as e:
                    failed_templates.append(f"{template.get_name()} (错误: {str(e)})")
            
            # 刷新模板列表
            self._refresh_templates_keep_page()
            
            # 显示删除结果
            if deleted_count > 0:
                self._update_status(f"已删除 {deleted_count} 个模板")
                
                if failed_templates:
                    failed_msg = f"删除成功 {deleted_count} 个模板\n\n失败的模板:\n" + "\n".join(failed_templates[:5])
                    if len(failed_templates) > 5:
                        failed_msg += f"\n... 还有 {len(failed_templates) - 5} 个模板"
                    messagebox.showwarning("删除结果", failed_msg)
                else:
                    messagebox.showinfo("删除成功", f"已成功删除 {deleted_count} 个模板")
            else:
                messagebox.showerror("删除失败", "没有成功删除任何模板")
                
        except Exception as e:
            messagebox.showerror("错误", f"删除筛选模板失败: {str(e)}")
    
    def _copy_template(self):
        """复制模板"""
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("警告", "请先选择一个模板")
            return
        
        # 获取选中的模板ID
        item = self.tree.item(selected_item[0])
        template_id = item['values'][0]  # 第一列现在是ID
        template_name = item['values'][1]  # 第二列是名称
        
        try:
            # 从数据库获取原模板
            original_template = self.db_manager.get_template(template_id)
            if not original_template:
                messagebox.showerror("错误", f"无法找到模板: {template_name}")
                return
            
            # 创建副本
            template_copy = AfrogTemplate(
                id=f"{original_template.id}_copy" if original_template.id else "template_copy",
                info=original_template.info.copy(),
                set=original_template.set.copy(),
                rules=original_template.rules.copy(),
                expression=original_template.expression
            )
            # 修改副本的名称
            template_copy.set_name(f"{original_template.get_name()}_copy")
            
            success = self.db_manager.add_template(template_copy)
            if success:
                self._refresh_templates_keep_page()
                self._update_status(f"已复制模板: {template_name}")
            else:
                messagebox.showerror("错误", "复制模板失败")
        except Exception as e:
            messagebox.showerror("错误", f"复制失败: {str(e)}")
    
    def _import_templates(self):
        """导入模板"""
        file_paths = filedialog.askopenfilenames(
            title="选择模板文件",
            filetypes=[("YAML文件", "*.yaml;*.yml"), ("JSON文件", "*.json"), ("所有文件", "*.*")]
        )
        
        if file_paths:
            imported_count = 0
            failed_files = []
            validation_errors = []
            
            for file_path in file_paths:
                try:
                    template_data = load_template_from_file(file_path)
                    if template_data:
                        template = AfrogTemplate.from_dict(template_data)
                        
                        # 验证模板的可用性
                        validation_errors = self._validate_template_for_import(template)
                        if validation_errors:
                            failed_files.append(f"{file_path} (验证失败: {', '.join(validation_errors)})")
                            continue
                        
                        # 使用save_template方法而不是add_template
                        template_id = self.db_manager.save_template(template)
                        if template_id:
                            imported_count += 1
                        else:
                            failed_files.append(file_path)
                    else:
                        failed_files.append(file_path)
                except Exception as e:
                    failed_files.append(f"{file_path} (解析失败: {str(e)})")
                    print(f"导入文件 {file_path} 失败: {str(e)}")
            
            # 显示导入结果
            if imported_count > 0:
                self._load_templates()
                self._update_status(f"已导入 {imported_count} 个模板")
                
                if failed_files:
                    failed_msg = f"导入成功 {imported_count} 个模板\n\n失败的文件:\n" + "\n".join(failed_files[:5])
                    if len(failed_files) > 5:
                        failed_msg += f"\n... 还有 {len(failed_files) - 5} 个文件"
                    messagebox.showwarning("导入结果", failed_msg)
                else:
                    messagebox.showinfo("导入成功", f"已成功导入 {imported_count} 个模板")
            else:
                messagebox.showerror("导入失败", "没有成功导入任何模板")
    
    def _validate_template_for_import(self, template: AfrogTemplate) -> List[str]:
        """验证导入的模板"""
        errors = []
        
        # 检查基本信息
        if not template.get_name() or not template.get_name().strip():
            errors.append("模板名称不能为空")
        
        # 判断是否为官方格式
        is_official_format = bool(template.id and template.rules)
        
        # 如果是官方格式，检查id和rules
        if is_official_format:
            if not template.id:
                errors.append("官方格式模板缺少id字段")
            if not template.rules:
                errors.append("官方格式模板缺少rules字段")
        else:
            # 非官方格式也允许空路径，因为某些POC可能不需要路径
            # if not template.path or not template.path.strip():
            #     errors.append("请求路径不能为空")
            pass
        
        # 对于官方格式，描述可以为空（使用名称作为描述）
        if not is_official_format and (not template.get_description() or not template.get_description().strip()):
            errors.append("模板描述不能为空")
        
        # 确保作者信息是字符串且不为空
        if not template.get_author() or not str(template.get_author()).strip():
            errors.append("作者信息不能为空")
        
        # 检查严重级别（支持大小写）
        severity_lower = template.get_severity().lower() if template.get_severity() else ""
        if severity_lower not in ["info", "low", "medium", "high", "critical"]:
            errors.append("严重级别必须是: info, low, medium, high, critical")
        
        # 检查HTTP方法（如果不是官方格式）
        if not is_official_format and template.get_method() and template.get_method() not in ["GET", "POST", "PUT", "DELETE", "HEAD", "OPTIONS", "PATCH"]:
            errors.append("HTTP方法无效")
        
        # 检查路径格式（如果不是官方格式）
        # 允许更灵活的路径格式，包括空路径、相对路径、URL等
        # if not is_official_format and template.path and not template.path.startswith('/'):
        #     errors.append("请求路径必须以/开头")
        pass
        
        # 检查匹配器（如果不是官方格式）
        if not is_official_format and not template.get_matchers():
            errors.append("至少需要一个匹配器")
        elif template.get_matchers():
            for i, matcher in enumerate(template.get_matchers()):
                if not isinstance(matcher, dict):
                    errors.append(f"匹配器 {i+1} 格式错误")
                    continue
                
                matcher_type = matcher.get("type")
                if not matcher_type:
                    errors.append(f"匹配器 {i+1} 缺少类型")
                    continue
                
                if matcher_type not in ["word", "regex", "status", "binary", "dsl", "size"]:
                    errors.append(f"匹配器 {i+1} 类型无效: {matcher_type}")
        
        # 检查提取器（如果不是官方格式）
        for i, extractor in enumerate(template.get_extractors()):
            if not isinstance(extractor, dict):
                errors.append(f"提取器 {i+1} 格式错误")
                continue
            
            extractor_type = extractor.get("type")
            if not extractor_type:
                errors.append(f"提取器 {i+1} 缺少类型")
                continue
            
            if extractor_type not in ["regex", "xpath", "json", "kval", "part", "word", "dsl"]:
                errors.append(f"提取器 {i+1} 类型无效: {extractor_type}")
        
        return errors
    
    def _export_templates(self):
        """导出模板"""
        selected_items = self.tree.selection()
        if not selected_items:
            messagebox.showwarning("警告", "请先选择要导出的模板")
            return
        
        # 选择保存目录
        save_dir = filedialog.askdirectory(title="选择保存目录")
        if not save_dir:
            return
        
        exported_count = 0
        failed_templates = []
        
        for item in selected_items:
            try:
                template_id = self.tree.item(item)['values'][0]  # 第一列是ID
                template_name = self.tree.item(item)['values'][1]  # 第二列是名称
                template = self.db_manager.get_template(template_id)
                
                if template:
                    # 确保模板ID不为空
                    if not template.id:
                        template.id = f"template_{template_id}"
                    
                    # 生成安全的文件名
                    safe_name = template_name
                    
                    # 移除或替换不允许的字符
                    import re
                    # 移除Windows不允许的字符: < > : " | ? * \ /
                    safe_name = re.sub(r'[<>:"|?*\\/]', '', safe_name)
                    # 移除或替换其他可能导致问题的字符
                    safe_name = re.sub(r'[^\w\s\-_.]', '', safe_name)
                    # 将多个空格替换为单个下划线
                    safe_name = re.sub(r'\s+', '_', safe_name)
                    # 移除开头和结尾的下划线
                    safe_name = safe_name.strip('_')
                    
                    # 确保文件名不为空
                    if not safe_name:
                        safe_name = f"template_{exported_count + 1}"
                    
                    # 确保文件名不超过255个字符（包括扩展名）
                    if len(safe_name) > 250:
                        safe_name = safe_name[:250]
                    
                    file_path = f"{save_dir}/{safe_name}.yaml"
                    success = save_template_to_file(template.to_dict(), file_path, "yaml", official_format=True)
                    if success:
                        exported_count += 1
                    else:
                        failed_templates.append(template_name)
                else:
                    failed_templates.append(template_name)
            except Exception as e:
                failed_templates.append(f"{template_name} (错误: {str(e)})")
        
        # 显示导出结果
        if exported_count > 0:
            self._update_status(f"已导出 {exported_count} 个模板")
            
            if failed_templates:
                failed_msg = f"导出成功 {exported_count} 个模板\n\n失败的模板:\n" + "\n".join(failed_templates[:5])
                if len(failed_templates) > 5:
                    failed_msg += f"\n... 还有 {len(failed_templates) - 5} 个模板"
                messagebox.showwarning("导出结果", failed_msg)
            else:
                messagebox.showinfo("导出成功", f"已成功导出 {exported_count} 个模板")
        else:
            messagebox.showerror("导出失败", "没有成功导出任何模板")
    
    def _export_all_templates(self):
        """导出当前条件下的所有模板"""
        # 获取当前筛选条件下的所有模板
        templates_to_export = self.filtered_templates
        
        if not templates_to_export:
            messagebox.showwarning("警告", "当前条件下没有模板可导出")
            return
        
        # 选择保存目录
        save_dir = filedialog.askdirectory(title="选择保存目录")
        if not save_dir:
            return
        
        # 确认导出
        result = messagebox.askyesno("确认导出", 
            f"确定要导出当前条件下的 {len(templates_to_export)} 个模板吗？\n\n"
            "这将导出所有符合条件的模板到指定目录。")
        
        if not result:
            return
        
        exported_count = 0
        failed_templates = []
        
        for template in templates_to_export:
            try:
                # 确保模板ID不为空
                if not template.id:
                    template.id = f"template_{exported_count + 1}"
                
                # 生成安全的文件名
                safe_name = template.get_name()
                
                # 移除或替换不允许的字符
                import re
                # 移除Windows不允许的字符: < > : " | ? * \ /
                safe_name = re.sub(r'[<>:"|?*\\/]', '', safe_name)
                # 移除或替换其他可能导致问题的字符
                safe_name = re.sub(r'[^\w\s\-_.]', '', safe_name)
                # 将多个空格替换为单个下划线
                safe_name = re.sub(r'\s+', '_', safe_name)
                # 移除开头和结尾的下划线
                safe_name = safe_name.strip('_')
                
                # 确保文件名不为空
                if not safe_name:
                    safe_name = f"template_{exported_count + 1}"
                
                # 确保文件名不超过255个字符（包括扩展名）
                if len(safe_name) > 250:
                    safe_name = safe_name[:250]
                
                file_path = f"{save_dir}/{safe_name}.yaml"
                success = save_template_to_file(template.to_dict(), file_path, "yaml", official_format=True)
                if success:
                    exported_count += 1
                else:
                    failed_templates.append(template.get_name())
            except Exception as e:
                failed_templates.append(f"{template.get_name()} (错误: {str(e)})")
        
        # 显示导出结果
        if exported_count > 0:
            self._update_status(f"已导出 {exported_count} 个模板到 {save_dir}")
            
            if failed_templates:
                failed_msg = f"导出成功 {exported_count} 个模板\n\n失败的模板:\n" + "\n".join(failed_templates[:5])
                if len(failed_templates) > 5:
                    failed_msg += f"\n... 还有 {len(failed_templates) - 5} 个模板"
                messagebox.showwarning("导出结果", failed_msg)
            else:
                messagebox.showinfo("导出成功", f"已成功导出 {exported_count} 个模板到 {save_dir}")
        else:
            messagebox.showerror("导出失败", "没有成功导出任何模板")
    
    def _show_statistics(self):
        """显示统计信息"""
        try:
            stats = self.db_manager.get_statistics()
            
            stats_text = f"""
模板统计信息:

总模板数量: {stats['total_count']}
按严重级别分布:
  - Info: {stats['severity_distribution'].get('info', 0)}
  - Low: {stats['severity_distribution'].get('low', 0)}
  - Medium: {stats['severity_distribution'].get('medium', 0)}
  - High: {stats['severity_distribution'].get('high', 0)}
  - Critical: {stats['severity_distribution'].get('critical', 0)}

按作者分布:
"""
            for author, count in stats['author_distribution'].items():
                stats_text += f"  - {author}: {count}\n"
            
            messagebox.showinfo("统计信息", stats_text)
        except Exception as e:
            messagebox.showerror("错误", f"获取统计信息失败: {str(e)}")
    
    def _on_template_double_click(self, event):
        """双击模板事件"""
        self._edit_template()
    
    def _get_template_id(self, template_name: str) -> int:
        """根据模板名称获取模板ID"""
        try:
            template = self.db_manager.get_template_by_name(template_name)
            if template:
                # 从数据库查询获取ID
                conn = sqlite3.connect(self.db_manager.db_path)
                cursor = conn.cursor()
                cursor.execute('SELECT id FROM templates WHERE info LIKE ?', (f'%"name":"{template_name}"%',))
                result = cursor.fetchone()
                conn.close()
                return result[0] if result else 0
            return 0
        except Exception:
            return 0
    
    def _get_template_id_by_name(self, template_name: str) -> int:
        """根据模板名称获取模板ID - 使用JSON查询"""
        try:
            conn = sqlite3.connect(self.db_manager.db_path)
            cursor = conn.cursor()
            # 使用更宽松的查询，只匹配name字段和模板名称
            cursor.execute('SELECT id FROM templates WHERE info LIKE ?', (f'%"name":%"{template_name}"%',))
            result = cursor.fetchone()
            conn.close()
            return result[0] if result else 0
        except Exception:
            return 0
    
    def _update_pagination(self):
        """更新分页信息"""
        total_pages = (self.total_templates + self.page_size - 1) // self.page_size
        if total_pages == 0:
            total_pages = 1
        
        # 更新分页信息标签
        page_info = f"第 {self.current_page} 页，共 {total_pages} 页 (共 {self.total_templates} 个模板)"
        self.page_info_label.config(text=page_info)
        
        # 更新按钮状态
        self.first_button.config(state="normal" if self.current_page > 1 else "disabled")
        self.prev_button.config(state="normal" if self.current_page > 1 else "disabled")
        self.next_button.config(state="normal" if self.current_page < total_pages else "disabled")
        self.last_button.config(state="normal" if self.current_page < total_pages else "disabled")
    
    def _on_page_size_changed(self, event=None):
        """每页显示数量改变时的处理"""
        try:
            new_page_size = int(self.page_size_var.get())
            if new_page_size != self.page_size:
                self.page_size = new_page_size
                self.current_page = 1
                self._refresh_tree()
                self._update_pagination()
        except ValueError:
            pass
    
    def _prev_page(self):
        """上一页"""
        if self.current_page > 1:
            self.current_page -= 1
            self._refresh_tree()
            self._update_pagination()
    
    def _next_page(self):
        """下一页"""
        total_pages = (self.total_templates + self.page_size - 1) // self.page_size
        if self.current_page < total_pages:
            self.current_page += 1
            self._refresh_tree()
            self._update_pagination()
    
    def _first_page(self):
        """首页"""
        if self.current_page != 1:
            self.current_page = 1
            self._refresh_tree()
            self._update_pagination()
    
    def _last_page(self):
        """末页"""
        total_pages = (self.total_templates + self.page_size - 1) // self.page_size
        if self.current_page != total_pages:
            self.current_page = total_pages
            self._refresh_tree()
            self._update_pagination()
    
    def _update_status(self, message: str):
        """更新状态栏 - 已移除，使用主窗口状态栏"""
        pass 

    def _select_all_templates(self, event=None):
        """全选所有模板"""
        # 选择当前页面的所有项目
        for item in self.tree.get_children():
            self.tree.selection_add(item)
        return "break"  # 阻止默认行为
    
    def _clear_selection(self, event=None):
        """清除选择"""
        self.tree.selection_remove(self.tree.selection())
        return "break"
    
    def _on_mouse_down(self, event):
        """鼠标按下事件"""
        # 检查是否点击在项目上
        item = self.tree.identify_row(event.y)
        if item:
            # 检查是否按下了Ctrl键
            if event.state & 0x4:  # Ctrl键被按下
                # Ctrl+单击：切换选择状态
                if item in self.tree.selection():
                    self.tree.selection_remove(item)
                else:
                    self.tree.selection_add(item)
                # 阻止默认行为，让我们的逻辑生效
                return "break"
            else:
                # 普通单击：清除其他选择，只选择当前项目
                if item not in self.tree.selection():
                    self.tree.selection_remove(self.tree.selection())
                    self.tree.selection_add(item)
            self.selection_start = item
            self.is_selecting = True
        else:
            # 点击在空白区域，开始框选
            self.selection_start = None
            self.is_selecting = True
        
        # 记录鼠标按下位置，用于框选
        self.mouse_down_x = event.x
        self.mouse_down_y = event.y
    
    def _on_mouse_drag(self, event):
        """鼠标拖动事件"""
        if not self.is_selecting:
            return
        
        # 获取当前鼠标位置对应的项目
        current_item = self.tree.identify_row(event.y)
        
        if current_item and self.selection_start:
            # 获取起始和当前项目的索引
            start_idx = None
            current_idx = None
            
            children = self.tree.get_children()
            for i, child in enumerate(children):
                if child == self.selection_start:
                    start_idx = i
                if child == current_item:
                    current_idx = i
                if start_idx is not None and current_idx is not None:
                    break
            
            if start_idx is not None and current_idx is not None:
                # 清除当前选择
                self.tree.selection_remove(self.tree.selection())
                
                # 选择范围内的所有项目
                start = min(start_idx, current_idx)
                end = max(start_idx, current_idx)
                
                for i in range(start, end + 1):
                    if i < len(children):
                        self.tree.selection_add(children[i])
    
    def _on_mouse_up(self, event):
        """鼠标释放事件"""
        self.is_selecting = False
        self.selection_start = None
    
    def _reorder_templates(self):
        """重新排序模板ID"""
        try:
            # 获取所有模板
            all_templates = self.db_manager.get_all_templates()
            
            if not all_templates:
                messagebox.showinfo("提示", "没有模板需要重新排序")
                return
            
            # 确认操作
            result = messagebox.askyesno("确认重新排序", 
                f"确定要重新排序 {len(all_templates)} 个模板的ID吗？\n\n"
                "这将重新分配所有模板的ID，使其连续排列。")
            
            if not result:
                return
            
            # 创建临时表
            conn = sqlite3.connect(self.db_manager.db_path)
            cursor = conn.cursor()
            
            # 首先检查当前表结构
            cursor.execute("PRAGMA table_info(templates)")
            columns = cursor.fetchall()
            column_names = [col[1] for col in columns]
            
            print(f"当前数据库列名: {column_names}")  # 调试信息
            
            # 删除可能存在的临时表
            cursor.execute("DROP TABLE IF EXISTS templates_temp")
            
            # 根据当前表结构创建临时表
            if 'template_id' in column_names:
                # 新结构
                print("使用新结构创建临时表")  # 调试信息
                cursor.execute('''
                    CREATE TABLE templates_temp (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        template_id TEXT UNIQUE NOT NULL,
                        info TEXT,
                        set_data TEXT,
                        rules TEXT,
                        expression TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # 验证临时表结构
                cursor.execute("PRAGMA table_info(templates_temp)")
                temp_columns = cursor.fetchall()
                temp_column_names = [col[1] for col in temp_columns]
                print(f"临时表列名: {temp_column_names}")  # 调试信息
                
                # 将数据复制到临时表
                cursor.execute('''
                    INSERT INTO templates_temp 
                    (template_id, info, set_data, rules, expression, created_at, updated_at)
                    SELECT template_id, info, set_data, rules, expression, created_at, updated_at
                    FROM templates
                    ORDER BY updated_at DESC
                ''')
            else:
                # 旧结构 - 兼容性处理
                print("使用旧结构创建临时表")  # 调试信息
                cursor.execute('''
                    CREATE TABLE templates_temp (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        description TEXT,
                        author TEXT,
                        severity TEXT DEFAULT 'info',
                        tags TEXT,
                        method TEXT DEFAULT 'GET',
                        path TEXT,
                        headers TEXT,
                        body TEXT,
                        matchers TEXT,
                        extractors TEXT,
                        variables TEXT,
                        workflows TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # 将数据复制到临时表
                cursor.execute('''
                    INSERT INTO templates_temp 
                    (name, description, author, severity, tags, method, path, headers, 
                     body, matchers, extractors, variables, workflows, created_at, updated_at)
                    SELECT name, description, author, severity, tags, method, path, headers,
                           body, matchers, extractors, variables, workflows, created_at, updated_at
                    FROM templates
                    ORDER BY updated_at DESC
                ''')
            
            # 删除原表
            cursor.execute('DROP TABLE templates')
            
            # 重命名临时表
            cursor.execute('ALTER TABLE templates_temp RENAME TO templates')
            
            conn.commit()
            conn.close()
            
            # 重新加载模板
            self._load_templates()
            messagebox.showinfo("成功", f"已重新排序 {len(all_templates)} 个模板的ID")
            
        except Exception as e:
            messagebox.showerror("错误", f"重新排序失败: {str(e)}")
            print(f"重新排序详细错误: {e}")  # 调试信息
    
    def _deduplicate_templates(self):
        """去重模板 - 删除除了ID之外所有字段完全相同的重复模板"""
        try:
            # 获取所有模板
            all_templates = self.db_manager.get_all_templates()
            
            if not all_templates:
                messagebox.showinfo("提示", "没有模板需要去重")
                return
            
            # 用于存储去重后的模板（保留第一个出现的模板）
            unique_templates = []
            duplicate_templates = []
            
            # 遍历所有模板，比较除ID外的所有字段
            for template in all_templates:
                is_duplicate = False
                
                # 与已保存的唯一模板比较
                for unique_template in unique_templates:
                    if self._templates_are_identical(template, unique_template):
                        is_duplicate = True
                        duplicate_templates.append(template)
                        break
                
                if not is_duplicate:
                    unique_templates.append(template)
            
            if not duplicate_templates:
                messagebox.showinfo("提示", "没有发现重复的模板")
                return
            
            # 确认删除重复模板
            result = messagebox.askyesno("确认去重", 
                f"发现 {len(duplicate_templates)} 个重复模板，确定要删除吗？\n\n"
                f"删除后将保留 {len(unique_templates)} 个唯一模板。")
            
            if not result:
                return
            
            # 删除重复模板
            deleted_count = 0
            for duplicate_template in duplicate_templates:
                try:
                    # 根据模板名称获取数据库ID
                    template_id = self._get_template_id_by_name(duplicate_template.get_name())
                    if template_id:
                        success = self.db_manager.delete_template(template_id)
                        if success:
                            deleted_count += 1
                except Exception as e:
                    print(f"删除重复模板失败: {duplicate_template.get_name()}, 错误: {e}")
            
            # 重新加载模板
            self._refresh_templates_keep_page()
            messagebox.showinfo("成功", f"已删除 {deleted_count} 个重复模板，保留 {len(unique_templates)} 个唯一模板")
            
        except Exception as e:
            messagebox.showerror("错误", f"去重失败: {str(e)}")
    
    def _templates_are_identical(self, template1: AfrogTemplate, template2: AfrogTemplate) -> bool:
        """比较两个模板是否完全相同（除ID外）"""
        try:
            # 比较除ID外的所有字段
            return (
                template1.get_name() == template2.get_name() and
                template1.get_description() == template2.get_description() and
                template1.get_author() == template2.get_author() and
                template1.get_severity() == template2.get_severity() and
                template1.get_tags() == template2.get_tags() and
                template1.get_method() == template2.get_method() and
                template1.get_path() == template2.get_path() and
                template1.get_headers() == template2.get_headers() and
                template1.get_body() == template2.get_body() and
                template1.get_matchers() == template2.get_matchers() and
                template1.get_extractors() == template2.get_extractors() and
                template1.get_variables() == template2.get_variables() and
                template1.get_rules() == template2.get_rules() and
                template1.get_expression() == template2.get_expression() and
                template1.get_set() == template2.get_set()
            )
        except Exception:
            return False
    
 