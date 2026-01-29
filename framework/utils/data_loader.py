"""数据加载工具 - 支持 CSV 和 YAML"""

import csv
import yaml
import json
from pathlib import Path
from typing import List, Dict, Any, Union

from framework.utils.logger import get_logger

logger = get_logger(__name__)


class DataLoader:
    """通用数据加载器"""

    @staticmethod
    def load_yaml(file_path: Union[str, Path]) -> Any:
        """
        安全加载 YAML 文件
        
        Args:
            file_path: data 目录下的相对路径 或 绝对路径
        """
        path = DataLoader._resolve_path(file_path)
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
                logger.debug(f"已加载 YAML 数据: {path}")
                return data
        except Exception as e:
            logger.error(f"加载 YAML 失败 [{path}]: {e}")
            raise e

    @staticmethod
    def load_csv(file_path: Union[str, Path]) -> List[Dict[str, str]]:
        """
        加载 CSV 文件为字典列表
        
        Args:
            file_path: data 目录下的相对路径 或 绝对路径
        """
        path = DataLoader._resolve_path(file_path)
        try:
            with open(path, "r", encoding="utf-8", newline="") as f:
                reader = csv.DictReader(f)
                data = [row for row in reader]
                logger.debug(f"已加载 CSV 数据: {path} (共 {len(data)} 条)")
                return data
        except Exception as e:
            logger.error(f"加载 CSV 失败 [{path}]: {e}")
            raise e

    @staticmethod
    def _resolve_path(file_path: Union[str, Path]) -> Path:
        """解析文件路径"""
        # 如果是绝对路径，直接返回
        path_obj = Path(file_path)
        if path_obj.is_absolute():
            return path_obj
        
        # 否则假设在 data/ 目录下
        # 获取项目根目录 (假设 utils 在 framework/utils)
        root_dir = Path(__file__).parent.parent.parent
        full_path = root_dir / "data" / file_path
        
        if not full_path.exists():
             raise FileNotFoundError(f"数据文件不存在: {full_path}")
             
        return full_path
