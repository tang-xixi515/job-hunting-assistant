"""
存储服务统一接口定义
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import List, Optional


class StorageInterface(ABC):
    """存储统一接口"""
    
    @abstractmethod
    def save_file(self, path: str, content: str, encoding: str = 'utf-8') -> bool:
        """
        保存文件
        
        Args:
            path: 文件路径（相对路径）
            content: 文件内容
            encoding: 编码格式
            
        Returns:
            是否成功
        """
        pass
    
    @abstractmethod
    def load_file(self, path: str, encoding: str = 'utf-8') -> str:
        """
        加载文件
        
        Args:
            path: 文件路径
            encoding: 编码格式
            
        Returns:
            文件内容
        """
        pass
    
    @abstractmethod
    def file_exists(self, path: str) -> bool:
        """检查文件是否存在"""
        pass
    
    @abstractmethod
    def list_files(self, directory: str, pattern: str = '*') -> List[str]:
        """
        列出文件
        
        Args:
            directory: 目录路径
            pattern: 文件匹配模式（如 *.md）
            
        Returns:
            文件路径列表
        """
        pass
    
    @abstractmethod
    def delete_file(self, path: str) -> bool:
        """删除文件"""
        pass
    
    @abstractmethod
    def create_directory(self, path: str) -> bool:
        """创建目录"""
        pass


class LocalFileStorage(StorageInterface):
    """本地文件存储实现"""
    
    def __init__(self, base_path: str = "./data"):
        """
        初始化
        
        Args:
            base_path: 基础路径
        """
        self.base_path = Path(base_path).resolve()
        self.base_path.mkdir(parents=True, exist_ok=True)
    
    def _get_full_path(self, path: str) -> Path:
        """获取完整路径"""
        full_path = self.base_path / path
        # 安全检查：防止路径遍历攻击
        try:
            full_path.resolve().relative_to(self.base_path.resolve())
        except ValueError:
            raise ValueError(f"非法路径: {path}")
        return full_path
    
    def save_file(self, path: str, content: str, encoding: str = 'utf-8') -> bool:
        try:
            full_path = self._get_full_path(path)
            full_path.parent.mkdir(parents=True, exist_ok=True)
            full_path.write_text(content, encoding=encoding)
            return True
        except Exception as e:
            print(f"保存文件失败: {e}")
            return False
    
    def load_file(self, path: str, encoding: str = 'utf-8') -> str:
        try:
            full_path = self._get_full_path(path)
            return full_path.read_text(encoding=encoding)
        except FileNotFoundError:
            raise FileNotFoundError(f"文件不存在: {path}")
        except Exception as e:
            raise Exception(f"读取文件失败: {e}")
    
    def file_exists(self, path: str) -> bool:
        full_path = self._get_full_path(path)
        return full_path.exists()
    
    def list_files(self, directory: str, pattern: str = '*') -> List[str]:
        full_path = self._get_full_path(directory)
        if not full_path.exists():
            return []
        return [str(f.relative_to(self.base_path)) for f in full_path.glob(pattern)]
    
    def delete_file(self, path: str) -> bool:
        try:
            full_path = self._get_full_path(path)
            full_path.unlink()
            return True
        except Exception as e:
            print(f"删除文件失败: {e}")
            return False
    
    def create_directory(self, path: str) -> bool:
        try:
            full_path = self._get_full_path(path)
            full_path.mkdir(parents=True, exist_ok=True)
            return True
        except Exception as e:
            print(f"创建目录失败: {e}")
            return False
