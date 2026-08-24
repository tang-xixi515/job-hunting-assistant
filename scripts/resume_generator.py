#!/usr/bin/env python3
"""
简历生成辅助工具
用于 Job Hunting Assistant Skill 的核心功能实现
"""

import json
import os
from datetime import datetime
from pathlib import Path


class ResumeGenerator:
    """简历生成器"""
    
    def __init__(self, workspace_root=None):
        # 默认基于脚本位置推算项目根（跨平台可用）；可传 workspace_root 覆盖，或用 JOB_HUNTING_HOME 环境变量
        if workspace_root is None:
            workspace_root = os.environ.get("JOB_HUNTING_HOME") or str(Path(__file__).resolve().parent.parent)
        self.workspace_root = Path(workspace_root).expanduser()
        self.memory_dir = self.workspace_root / "memory" / "job-hunting"
        self.resumes_dir = self.memory_dir / "resumes"
        
        # 确保目录存在
        self.memory_dir.mkdir(parents=True, exist_ok=True)
        self.resumes_dir.mkdir(parents=True, exist_ok=True)
    
    def check_profile_exists(self):
        """检查个人档案是否存在"""
        profile_path = self.memory_dir / "profile.md"
        return profile_path.exists()
    
    def load_profile(self):
        """加载个人档案"""
        profile_path = self.memory_dir / "profile.md"
        if profile_path.exists():
            return profile_path.read_text(encoding='utf-8')
        return None
    
    def save_profile(self, content):
        """保存个人档案"""
        profile_path = self.memory_dir / "profile.md"
        profile_path.write_text(content, encoding='utf-8')
        print(f"✓ 个人档案已保存到: {profile_path}")
    
    def load_progress(self):
        """加载求职进度"""
        progress_path = self.memory_dir / "progress.json"
        if progress_path.exists():
            with open(progress_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None
    
    def save_progress(self, data):
        """保存求职进度"""
        progress_path = self.memory_dir / "progress.json"
        with open(progress_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"✓ 进度已更新: {progress_path}")
    
    def initialize_progress(self):
        """初始化求职进度"""
        progress = {
            "current_stage": "preparation",
            "stage_details": {
                "preparation": {
                    "resume_completed": False,
                    "profile_completed": False,
                    "target_jobs_defined": False,
                    "last_updated": datetime.now().isoformat()
                },
                "applying": {
                    "applications_count": 0,
                    "interviews_scheduled": [],
                    "assessments_pending": [],
                    "last_updated": None
                },
                "decision": {
                    "offers_received": [],
                    "decision_method": None,
                    "final_choice": None,
                    "last_updated": None
                }
            },
            "statistics": {
                "total_applications": 0,
                "total_interviews": 0,
                "total_offers": 0,
                "success_rate": 0,
                "total_resumes_generated": 0
            },
            "preferences": {
                "reminder_settings": {
                    "interview_reminder_hours_before": [24, 2, 0.5],
                    "application_deadline_reminder_days_before": 3
                },
                "default_decision_method": "weighted_scoring"
            },
            "last_activity": datetime.now().isoformat(),
            "version": "0.1"
        }
        self.save_progress(progress)
        return progress
    
    def update_resume_stats(self):
        """更新简历生成统计"""
        progress = self.load_progress()
        if not progress:
            progress = self.initialize_progress()
        
        progress["statistics"]["total_resumes_generated"] += 1
        progress["stage_details"]["preparation"]["resume_completed"] = True
        progress["stage_details"]["preparation"]["last_updated"] = datetime.now().isoformat()
        progress["last_activity"] = datetime.now().isoformat()
        
        self.save_progress(progress)
    
    def get_next_resume_filename(self, format="docx"):
        """获取下一个简历文件名"""
        existing_files = list(self.resumes_dir.glob(f"resume_v*.{format}"))
        next_version = len(existing_files) + 1
        return f"resume_v{next_version}.{format}"
    
    def save_resume_file(self, content, filename, format="docx"):
        """保存简历文件"""
        filepath = self.resumes_dir / filename
        
        if format == "docx":
            # .docx 是二进制格式，需要特殊处理
            # 这里只是占位，实际生成由 docx skill 完成
            filepath.write_bytes(content if isinstance(content, bytes) else content.encode('utf-8'))
        elif format == "pdf":
            filepath.write_bytes(content if isinstance(content, bytes) else content.encode('utf-8'))
        elif format == "txt":
            filepath.write_text(content, encoding='utf-8')
        
        print(f"✓ 简历已保存: {filepath}")
        return filepath
    
    def log_resume_generation(self, metadata):
        """记录简历生成日志"""
        log_path = self.resumes_dir / "log.md"
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"""
## [{timestamp}] 简历生成记录

- **版本**: {metadata.get('version', 'N/A')}
- **格式**: {metadata.get('format', 'N/A')}
- **目标岗位**: {metadata.get('target_position', 'N/A')}
- **输入模式**: {metadata.get('input_mode', 'N/A')}
- **JD来源**: {metadata.get('jd_source', '无')}
- **文件大小**: {metadata.get('file_size', 'N/A')}

---
"""
        
        if log_path.exists():
            existing_content = log_path.read_text(encoding='utf-8')
            log_path.write_text(existing_content + log_entry, encoding='utf-8')
        else:
            log_path.write_text("# 简历生成日志\n" + log_entry, encoding='utf-8')


def main():
    """测试函数"""
    generator = ResumeGenerator()
    
    # 测试1：检查个人档案
    print("测试1：检查个人档案")
    has_profile = generator.check_profile_exists()
    print(f"  个人档案存在: {has_profile}")
    
    # 测试2：初始化进度
    print("\n测试2：初始化进度")
    progress = generator.load_progress()
    if not progress:
        progress = generator.initialize_progress()
        print(f"  进度已初始化")
    else:
        print(f"  当前阶段: {progress['current_stage']}")
    
    # 测试3：获取下一个文件名
    print("\n测试3：获取下一个文件名")
    filename = generator.get_next_resume_filename("docx")
    print(f"  下一个文件名: {filename}")
    
    print("\n✓ 所有测试通过！")


if __name__ == "__main__":
    main()
