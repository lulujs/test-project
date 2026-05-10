#!/usr/bin/env python3
"""
TestSpec Locust 脚本生成器：根据 perf-spec.md 生成 Locust 压测脚本

用法：
    python generate_locust.py --spec-file specs/perf-spec.md --output artifacts/perf-scripts/locust_test.py
"""
import argparse
import os
import re
from pathlib import Path


def parse_perf_spec(spec_file: str) -> dict:
    """解析性能测试规格文件"""
    with open(spec_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取接口信息（简单的正则匹配）
    interfaces = []
    
    # 查找接口负载分布表格
    table_pattern = r'\| ([^|]+) \| ([^|]+) \| (\d+)% \| (\d+) \| < (\d+)ms \|'
    matches = re.findall(table_pattern, content)
    
    for match in matches:
        if '接口名称' not in match[0]:  # 跳过表头
            interfaces.append({
                'name': match[0].strip(),
                'path': match[1].strip(),
                'weight': int(match[2]),
                'target_tps': int(match[3]),
                'response_time': int(match[4])
            })
    
    # 提取目标 TPS
    total_tps_match = re.search(r'总目标 TPS：\*\* (\d+)/s', content)
    total_tps = int(total_tps_match.group(1)) if total_tps_match else 500
    
    return {
        'interfaces': interfaces,
        'total_tps': total_tps
    }


def generate_locust_script(spec_data: dict) -> str:
    """生成 Locust 脚本"""
    
    script = '''#!/usr/bin/env python3
"""
性能测试脚本 - 基于 TestSpec 自动生成
使用 Locust 进行压力测试

运行方式：
    locust -f locust_test.py --host=http://localhost:8080
"""
from locust import HttpUser, task, between
import random


class TestUser(HttpUser):
    """测试用户类"""
    
    wait_time = between(1, 3)  # 用户操作间隔时间
    
    def on_start(self):
        """用户开始时的初始化操作"""
        self.user_id = f"testuser_{random.randint(1, 1000):03d}"
        self.password = "Test@123"
    
'''
    
    # 为每个接口生成任务方法
    for interface in spec_data['interfaces']:
        method = 'POST' if 'POST' in interface['path'] else 'GET'
        task_name = interface['name'].replace(' ', '_').lower()
        path = interface['path']
        weight = interface['weight']
        
        if '登录' in interface['name']:
            script += f'''    @task({weight})
    def {task_name}(self):
        """测试{interface['name']}"""
        response = self.client.{method.lower()}(
            "{path}",
            json={{
                "username": self.user_id,
                "password": self.password
            }},
            name="{interface['name']}"
        )
        
        if response.status_code == 200:
            # 登录成功，保存 token
            data = response.json()
            if 'token' in data:
                self.token = data['token']
    
'''
        elif '状态检查' in interface['name']:
            script += f'''    @task({weight})
    def {task_name}(self):
        """测试{interface['name']}"""
        headers = {{}}
        if hasattr(self, 'token'):
            headers['Authorization'] = f'Bearer {{self.token}}'
        
        self.client.{method.lower()}(
            "{path}",
            headers=headers,
            name="{interface['name']}"
        )
    
'''
        elif '登出' in interface['name']:
            script += f'''    @task({weight})
    def {task_name}(self):
        """测试{interface['name']}"""
        headers = {{}}
        if hasattr(self, 'token'):
            headers['Authorization'] = f'Bearer {{self.token}}'
        
        self.client.{method.lower()}(
            "{path}",
            headers=headers,
            name="{interface['name']}"
        )
        
        # 登出后清除 token
        if hasattr(self, 'token'):
            delattr(self, 'token')
    
'''
        else:
            # 通用接口
            script += f'''    @task({weight})
    def {task_name}(self):
        """测试{interface['name']}"""
        self.client.{method.lower()}(
            "{path}",
            name="{interface['name']}"
        )
    
'''
    
    script += f'''

# 压测配置建议
# 目标 TPS: {spec_data['total_tps']}/s
# 建议并发用户数: {spec_data['total_tps'] // 2} - {spec_data['total_tps']}
# 
# 运行命令示例:
# locust -f locust_test.py --host=http://localhost:8080 -u {spec_data['total_tps']} -r 10 -t 300s
'''
    
    return script


def main():
    parser = argparse.ArgumentParser(description="Generate Locust script from perf-spec.md")
    parser.add_argument("--spec-file", required=True, help="Path to perf-spec.md")
    parser.add_argument("--output", required=True, help="Output Locust script path")
    args = parser.parse_args()
    
    # 解析规格文件
    spec_data = parse_perf_spec(args.spec_file)
    
    if not spec_data['interfaces']:
        print("警告：未找到接口信息，请检查 perf-spec.md 格式")
        return 1
    
    # 生成脚本
    script_content = generate_locust_script(spec_data)
    
    # 创建输出目录
    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    
    # 写入文件
    with open(args.output, 'w', encoding='utf-8') as f:
        f.write(script_content)
    
    print(f"已生成 Locust 脚本：{args.output}")
    print(f"接口数量：{len(spec_data['interfaces'])}")
    print(f"目标 TPS：{spec_data['total_tps']}/s")
    
    return 0


if __name__ == "__main__":
    exit(main())