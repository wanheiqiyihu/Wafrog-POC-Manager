"""
数据库管理器
使用SQLite数据库存储模板
"""
import sqlite3
import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime

from ..models.afrog_template import AfrogTemplate


class DatabaseManager:
    """数据库管理器"""
    
    def __init__(self, db_path: str = "templates.db"):
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        """初始化数据库"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 创建模板表 - 存储官方格式
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS templates (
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
        
        # 创建标签表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tags (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def save_template(self, template: AfrogTemplate) -> int:
        """保存模板到数据库"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 准备数据
        template_data = template.to_dict()
        
        # 先删除同ID的旧模板
        cursor.execute('DELETE FROM templates WHERE template_id = ?', (template_data['id'],))
        
        # 插入新模板
        cursor.execute('''
            INSERT INTO templates 
            (template_id, info, set_data, rules, expression, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            template_data['id'],
            json.dumps(template_data.get('info', {}), ensure_ascii=False),
            json.dumps(template_data.get('set', {}), ensure_ascii=False),
            json.dumps(template_data.get('rules', {}), ensure_ascii=False),
            template_data.get('expression', ''),
            datetime.now().isoformat()
        ))
        
        template_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return template_id
    
    def add_template(self, template: AfrogTemplate) -> bool:
        """添加模板到数据库"""
        try:
            template_id = self.save_template(template)
            return template_id is not None
        except Exception as e:
            print(f"添加模板失败: {e}")
            return False
    
    def get_template(self, template_id: int) -> Optional[AfrogTemplate]:
        """根据ID获取模板"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM templates WHERE id = ?', (template_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return self._row_to_template(row)
        return None
    
    def get_all_templates(self) -> List[AfrogTemplate]:
        """获取所有模板"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM templates ORDER BY updated_at DESC')
        rows = cursor.fetchall()
        conn.close()
        
        return [self._row_to_template(row) for row in rows]
    
    def search_templates(self, 
                        name: str = None, 
                        author: str = None, 
                        severity: str = None,
                        tags: List[str] = None,
                        limit: int = 100) -> List[AfrogTemplate]:
        """搜索模板"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = 'SELECT * FROM templates WHERE 1=1'
        params = []
        
        if name:
            query += ' AND info LIKE ?'
            params.append(f'%"name": "%{name}%"%')
        
        if author:
            query += ' AND info LIKE ?'
            params.append(f'%"author": "%{author}%"%')
        
        if severity:
            query += ' AND info LIKE ?'
            params.append(f'%"severity": "{severity}"%')
        
        if tags:
            # 标签搜索 - 支持逗号分隔的标签
            for tag in tags:
                query += ' AND (info LIKE ? OR info LIKE ?)'
                params.append(f'%"tags": "%{tag}%"%')  # 标签在字符串中
                params.append(f'%"tags": ["%{tag}%"%')  # 标签在数组中
        
        query += ' ORDER BY updated_at DESC LIMIT ?'
        params.append(limit)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        return [self._row_to_template(row) for row in rows]
    
    def search_templates_by_name(self, name: str = "") -> List[AfrogTemplate]:
        """根据名称搜索模板"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if name:
            # 搜索模板名称，支持模糊匹配
            cursor.execute('SELECT * FROM templates WHERE info LIKE ? ORDER BY updated_at DESC', (f'%"name": "%{name}%"%',))
        else:
            cursor.execute('SELECT * FROM templates ORDER BY updated_at DESC')
        
        rows = cursor.fetchall()
        conn.close()
        
        return [self._row_to_template(row) for row in rows]
    
    def search_templates_by_name_and_severity(self, name: str = "", severity: str = "all") -> List[AfrogTemplate]:
        """根据名称和严重级别搜索模板"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if severity == "all":
            if name:
                cursor.execute('SELECT * FROM templates WHERE info LIKE ? ORDER BY updated_at DESC', (f'%"name": "%{name}%"%',))
            else:
                cursor.execute('SELECT * FROM templates ORDER BY updated_at DESC')
        else:
            if name:
                cursor.execute('SELECT * FROM templates WHERE info LIKE ? AND info LIKE ? ORDER BY updated_at DESC', 
                             (f'%"name": "%{name}%"%', f'%"severity": "{severity}"%'))
            else:
                cursor.execute('SELECT * FROM templates WHERE info LIKE ? ORDER BY updated_at DESC', (f'%"severity": "{severity}"%',))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [self._row_to_template(row) for row in rows]
    
    def get_template_by_name(self, name: str) -> Optional[AfrogTemplate]:
        """根据名称获取模板"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM templates WHERE info LIKE ?', (f'%"name": "{name}"%',))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return self._row_to_template(row)
        return None
    
    def delete_template(self, template_id: int) -> bool:
        """删除模板"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM templates WHERE id = ?', (template_id,))
        affected_rows = cursor.rowcount
        
        conn.commit()
        conn.close()
        
        return affected_rows > 0
    
    def delete_template_by_name(self, template_name: str) -> bool:
        """根据名称删除模板"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM templates WHERE info LIKE ?', (f'%"name": "{template_name}"%',))
        affected_rows = cursor.rowcount
        
        conn.commit()
        conn.close()
        
        return affected_rows > 0
    
    def update_template(self, template_id: int, template: AfrogTemplate) -> bool:
        """更新模板"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        template_data = template.to_dict()
        
        cursor.execute('''
            UPDATE templates SET
            template_id = ?, info = ?, set_data = ?, rules = ?, expression = ?, updated_at = ?
            WHERE id = ?
        ''', (
            template_data['id'],
            json.dumps(template_data.get('info', {}), ensure_ascii=False),
            json.dumps(template_data.get('set', {}), ensure_ascii=False),
            json.dumps(template_data.get('rules', {}), ensure_ascii=False),
            template_data.get('expression', ''),
            datetime.now().isoformat(),
            template_id
        ))
        
        affected_rows = cursor.rowcount
        conn.commit()
        conn.close()
        
        return affected_rows > 0
    
    def get_template_count(self) -> int:
        """获取模板总数"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM templates')
        count = cursor.fetchone()[0]
        conn.close()
        
        return count
    
    def get_severity_stats(self) -> Dict[str, int]:
        """获取严重级别统计"""
        # 由于现在severity存储在JSON中，需要从所有模板中提取
        templates = self.get_all_templates()
        stats = {}
        
        for template in templates:
            severity = template.get_severity()
            stats[severity] = stats.get(severity, 0) + 1
        
        return stats
    
    def get_author_stats(self) -> Dict[str, int]:
        """获取作者统计"""
        # 由于现在author存储在JSON中，需要从所有模板中提取
        templates = self.get_all_templates()
        stats = {}
        
        for template in templates:
            author = template.get_author()
            if author:
                stats[author] = stats.get(author, 0) + 1
        
        return stats
    
    def _row_to_template(self, row) -> AfrogTemplate:
        """将数据库行转换为模板对象"""
        # 数据库字段顺序：
        # 0: id, 1: template_id, 2: info, 3: set_data, 4: rules, 5: expression,
        # 6: created_at, 7: updated_at
        
        template_data = {
            'id': row[1] if row[1] else '',
            'info': json.loads(row[2]) if row[2] else {},
            'set': json.loads(row[3]) if row[3] else {},
            'rules': json.loads(row[4]) if row[4] else {},
            'expression': row[5] if row[5] else ''
        }
        
        return AfrogTemplate.from_official_format(template_data)
    
    def export_templates(self, template_ids: List[int] = None) -> List[Dict[str, Any]]:
        """导出模板"""
        if template_ids:
            templates = []
            for template_id in template_ids:
                template = self.get_template(template_id)
                if template:
                    templates.append(template.to_dict())
            return templates
        else:
            return [template.to_dict() for template in self.get_all_templates()]
    
    def import_templates(self, templates_data: List[Dict[str, Any]]) -> int:
        """导入模板"""
        imported_count = 0
        
        for template_data in templates_data:
            try:
                template = AfrogTemplate.from_dict(template_data)
                self.save_template(template)
                imported_count += 1
            except Exception as e:
                print(f"导入模板失败: {e}")
                continue
        
        return imported_count
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        return {
            'total_count': self.get_template_count(),
            'severity_distribution': self.get_severity_stats(),
            'author_distribution': self.get_author_stats()
        } 