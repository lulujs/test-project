#!/usr/bin/env python3
"""
TestSpec 状态更新脚本：更新变更目录的状态文件

用法：
    python update_status.py --change-dir testspec/changes/user-login --step 3 --status completed
"""
import argparse
import json
import os
from datetime import datetime
from pathlib import Path


def load_status(status_file: Path) -> dict:
    """加载状态文件"""
    if status_file.exists():
        with open(status_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    return create_initial_status()


def create_initial_status() -> dict:
    """创建初始状态"""
    return {
        "change_name": "",
        "created_at": datetime.now().isoformat(),
        "last_updated": datetime.now().isoformat(),
        "current_step": 0,
        "completed_steps": [],
        "artifacts": {
            "proposal": "not_started",
            "requirements_analysis": "not_started",
            "testpoints": "not_started",
            "testcases": "not_started",
            "report": "not_started"
        },
        "metadata": {
            "total_testpoints": 0,
            "total_testcases": 0,
            "test_execution_status": "not_started"
        }
    }


def update_status(status: dict, step: int, artifact_status: str = "completed") -> dict:
    """更新状态"""
    status["last_updated"] = datetime.now().isoformat()
    status["current_step"] = step
    
    if step not in status["completed_steps"]:
        status["completed_steps"].append(step)
        status["completed_steps"].sort()
    
    # 更新对应的产物状态
    artifact_map = {
        1: "proposal",
        2: "requirements_analysis",
        3: "testpoints",
        4: "testcases",
        5: "report"
    }
    
    if step in artifact_map:
        status["artifacts"][artifact_map[step]] = artifact_status
    
    return status


def detect_artifacts(change_dir: Path) -> dict:
    """检测已存在的产物"""
    artifacts = {
        "proposal": "not_started",
        "requirements_analysis": "not_started",
        "testpoints": "not_started",
        "testcases": "not_started",
        "report": "not_started"
    }
    
    # 检查各个文件是否存在
    if (change_dir / "proposal.md").exists():
        artifacts["proposal"] = "completed"
    
    if (change_dir / "requirements-analysis.md").exists():
        artifacts["requirements_analysis"] = "completed"
    
    if (change_dir / "specs" / "testpoints.md").exists():
        artifacts["testpoints"] = "completed"
    
    # 检查 artifacts 目录下的测试用例文件
    artifacts_dir = change_dir / "artifacts"
    if artifacts_dir.exists():
        has_excel = any(artifacts_dir.glob("*.xlsx"))
        has_xmind = any(artifacts_dir.glob("*.xmind"))
        if has_excel or has_xmind:
            artifacts["testcases"] = "completed"
    
    if (change_dir / "report.md").exists():
        artifacts["report"] = "completed"
    
    return artifacts


def get_current_step(artifacts: dict) -> int:
    """根据产物状态推断当前步骤"""
    if artifacts["report"] == "completed":
        return 5
    elif artifacts["testcases"] == "completed":
        return 4
    elif artifacts["testpoints"] == "completed":
        return 3
    elif artifacts["requirements_analysis"] == "completed":
        return 2
    elif artifacts["proposal"] == "completed":
        return 1
    else:
        return 0


def count_testpoints(change_dir: Path) -> int:
    """统计测试点数量"""
    testpoints_file = change_dir / "specs" / "testpoints.md"
    if not testpoints_file.exists():
        return 0
    
    count = 0
    with open(testpoints_file, 'r', encoding='utf-8') as f:
        for line in f:
            # 简单统计：以 "- " 开头的行
            if line.strip().startswith("- "):
                count += 1
    
    return count


def count_testcases(change_dir: Path) -> int:
    """统计测试用例数量"""
    testcases_file = change_dir / "testcases.json"
    if not testcases_file.exists():
        return 0
    
    try:
        with open(testcases_file, 'r', encoding='utf-8') as f:
            testcases = json.load(f)
            return len(testcases) if isinstance(testcases, list) else 0
    except:
        return 0


def main():
    parser = argparse.ArgumentParser(description="Update TestSpec status")
    parser.add_argument("--change-dir", required=True, help="Path to change directory")
    parser.add_argument("--step", type=int, help="Current step number (1-6)")
    parser.add_argument("--status", default="completed", help="Artifact status")
    parser.add_argument("--auto-detect", action="store_true", help="Auto-detect artifacts")
    args = parser.parse_args()
    
    change_dir = Path(args.change_dir)
    if not change_dir.exists():
        print(f"错误：变更目录不存在：{change_dir}")
        return 1
    
    status_file = change_dir / ".testspec-status.json"
    
    # 加载或创建状态
    status = load_status(status_file)
    
    # 设置变更名称
    if not status["change_name"]:
        status["change_name"] = change_dir.name
    
    # 自动检测模式
    if args.auto_detect:
        artifacts = detect_artifacts(change_dir)
        status["artifacts"] = artifacts
        status["current_step"] = get_current_step(artifacts)
        status["completed_steps"] = [i for i in range(1, status["current_step"] + 1)]
        status["last_updated"] = datetime.now().isoformat()
    
    # 手动更新模式
    elif args.step:
        status = update_status(status, args.step, args.status)
    
    # 更新元数据
    status["metadata"]["total_testpoints"] = count_testpoints(change_dir)
    status["metadata"]["total_testcases"] = count_testcases(change_dir)
    
    # 保存状态
    with open(status_file, 'w', encoding='utf-8') as f:
        json.dump(status, f, ensure_ascii=False, indent=2)
    
    print(f"状态已更新：{status_file}")
    print(f"当前步骤：{status['current_step']}")
    print(f"已完成步骤：{status['completed_steps']}")
    print(f"产物状态：")
    for artifact, artifact_status in status["artifacts"].items():
        print(f"  - {artifact}: {artifact_status}")
    
    return 0


if __name__ == "__main__":
    exit(main())
