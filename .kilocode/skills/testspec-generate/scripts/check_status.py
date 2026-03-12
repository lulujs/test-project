#!/usr/bin/env python3
"""
TestSpec 状态检查脚本：检查变更目录的状态并提供恢复建议

用法：
    python check_status.py --change-dir testspec/changes/user-login
"""
import argparse
import json
from pathlib import Path
from datetime import datetime


def load_status(status_file: Path) -> dict:
    """加载状态文件"""
    if status_file.exists():
        with open(status_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None


def detect_artifacts(change_dir: Path) -> dict:
    """检测已存在的产物"""
    artifacts = {}
    
    files_to_check = {
        "proposal": "proposal.md",
        "requirements_analysis": "requirements-analysis.md",
        "testpoints": "specs/testpoints.md",
        "report": "report.md"
    }
    
    for artifact, file_path in files_to_check.items():
        full_path = change_dir / file_path
        artifacts[artifact] = {
            "exists": full_path.exists(),
            "path": str(full_path),
            "size": full_path.stat().st_size if full_path.exists() else 0,
            "modified": datetime.fromtimestamp(full_path.stat().st_mtime).isoformat() if full_path.exists() else None
        }
    
    # 检查测试用例文件
    artifacts_dir = change_dir / "artifacts"
    testcase_files = []
    if artifacts_dir.exists():
        testcase_files = list(artifacts_dir.glob("*.xlsx")) + list(artifacts_dir.glob("*.xmind"))
    
    artifacts["testcases"] = {
        "exists": len(testcase_files) > 0,
        "files": [str(f.name) for f in testcase_files],
        "count": len(testcase_files)
    }
    
    return artifacts


def get_next_step(artifacts: dict) -> tuple:
    """根据产物状态推断下一步"""
    if not artifacts["proposal"]["exists"]:
        return 1, "新建测试工作", "创建 proposal.md"
    elif not artifacts["requirements_analysis"]["exists"]:
        return 2, "需求分析", "创建 requirements-analysis.md"
    elif not artifacts["testpoints"]["exists"]:
        return 3, "编写测试点", "创建 specs/testpoints.md"
    elif not artifacts["testcases"]["exists"]:
        return 4, "生成测试用例", "生成 Excel 或 XMind 文件"
    elif not artifacts["report"]["exists"]:
        return 5, "生成测试报告", "创建 report.md"
    else:
        return 6, "归档测试工作", "移动到 archive/"


def print_status_summary(change_name: str, status: dict, artifacts: dict):
    """打印状态摘要"""
    print("=" * 60)
    print(f"TestSpec 状态检查：{change_name}")
    print("=" * 60)
    print()
    
    if status:
        print("📊 状态文件信息：")
        print(f"  创建时间：{status.get('created_at', 'N/A')}")
        print(f"  最后更新：{status.get('last_updated', 'N/A')}")
        print(f"  当前步骤：{status.get('current_step', 0)}")
        print(f"  已完成步骤：{status.get('completed_steps', [])}")
        print()
    
    print("📁 产物检查：")
    print()
    
    step_names = {
        "proposal": "步骤 1: 测试提案",
        "requirements_analysis": "步骤 2: 需求分析",
        "testpoints": "步骤 3: 测试点",
        "testcases": "步骤 4: 测试用例",
        "report": "步骤 5: 测试报告"
    }
    
    for artifact, name in step_names.items():
        if artifact == "testcases":
            exists = artifacts[artifact]["exists"]
            status_icon = "✅" if exists else "❌"
            print(f"  {status_icon} {name}")
            if exists:
                print(f"     文件：{', '.join(artifacts[artifact]['files'])}")
        else:
            exists = artifacts[artifact]["exists"]
            status_icon = "✅" if exists else "❌"
            print(f"  {status_icon} {name}")
            if exists:
                size_kb = artifacts[artifact]["size"] / 1024
                modified = artifacts[artifact]["modified"]
                print(f"     大小：{size_kb:.1f} KB")
                print(f"     修改时间：{modified}")
    
    print()
    
    # 推断下一步
    next_step, next_name, next_action = get_next_step(artifacts)
    
    if next_step <= 5:
        print("🎯 建议的下一步：")
        print(f"  步骤 {next_step}: {next_name}")
        print(f"  操作：{next_action}")
        print()
        print("💡 执行命令：")
        
        commands = {
            1: f"/testspec:new {change_name}",
            2: f"/testspec:analysis {change_name}",
            3: f"/testspec:points {change_name}",
            4: f"/testspec:generate {change_name} excel",
            5: f"/testspec:report {change_name}"
        }
        
        print(f"  {commands.get(next_step, '')}")
    else:
        print("✨ 所有步骤已完成！")
        print()
        print("💡 可以执行：")
        print(f"  /testspec:archive {change_name}  # 归档测试工作")
        print(f"  /testspec:report {change_name}   # 重新生成报告")
    
    print()
    
    # 元数据
    if status and "metadata" in status:
        metadata = status["metadata"]
        print("📈 统计信息：")
        print(f"  测试点数量：{metadata.get('total_testpoints', 0)}")
        print(f"  测试用例数量：{metadata.get('total_testcases', 0)}")
        print(f"  测试执行状态：{metadata.get('test_execution_status', 'not_started')}")
        print()


def main():
    parser = argparse.ArgumentParser(description="Check TestSpec status")
    parser.add_argument("--change-dir", required=True, help="Path to change directory")
    args = parser.parse_args()
    
    change_dir = Path(args.change_dir)
    if not change_dir.exists():
        print(f"❌ 错误：变更目录不存在：{change_dir}")
        return 1
    
    change_name = change_dir.name
    status_file = change_dir / ".testspec-status.json"
    
    # 加载状态文件
    status = load_status(status_file)
    
    # 检测产物
    artifacts = detect_artifacts(change_dir)
    
    # 打印摘要
    print_status_summary(change_name, status, artifacts)
    
    return 0


if __name__ == "__main__":
    exit(main())
