#!/usr/bin/env python3
"""
TestSpec K6 脚本生成器：根据 perf-spec.md 生成 K6 压测脚本

用法：
    python generate_k6.py --spec-file specs/perf-spec.md --output artifacts/perf-scripts/k6_test.js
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
    
    # 提取压力曲线信息
    stages = []
    stage_pattern = r'并发用户：(\d+).*?持续.*?(\d+).*?分钟'
    stage_matches = re.findall(stage_pattern, content)
    
    if not stage_matches:
        # 默认压力曲线
        stages = [
            {'duration': '3m', 'target': 50},
            {'duration': '7m', 'target': 50},
            {'duration': '15m', 'target': total_tps},
            {'duration': '5m', 'target': total_tps},
            {'duration': '3m', 'target': 50}
        ]
    
    return {
        'interfaces': interfaces,
        'total_tps': total_tps,
        'stages': stages
    }


def generate_k6_script(spec_data: dict) -> str:
    """生成 K6 脚本"""
    
    script = '''// 性能测试脚本 - 基于 TestSpec 自动生成
// 使用 K6 进行压力测试
//
// 运行方式：
//   k6 run k6_test.js
//   k6 run --vus 100 --duration 300s k6_test.js

import http from 'k6/http';
import { check, sleep } from 'k6';
import { Rate, Trend } from 'k6/metrics';

// 自定义指标
const errorRate = new Rate('errors');
const loginTrend = new Trend('login_duration');
const statusTrend = new Trend('status_duration');
const logoutTrend = new Trend('logout_duration');

// 压测配置
export const options = {
'''
    
    # 添加压力曲线配置
    script += f'''  stages: [
'''
    for stage in spec_data['stages']:
        script += f'''    {{ duration: '{stage['duration']}', target: {stage['target']} }},
'''
    
    script += f'''  ],
  
  thresholds: {{
'''
    
    # 为每个接口添加阈值
    for interface in spec_data['interfaces']:
        response_time = interface['response_time']
        script += f'''    // {interface['name']}阈值
    'http_req_duration{{name:"{interface['name']}"}}': ['p(95)<{response_time}'],
'''
    
    script += f'''    // 全局阈值
    'http_req_duration': ['p(95)<500'],
    'http_req_failed': ['rate<0.001'], // 错误率 < 0.1%
    'errors': ['rate<0.001'],
  }},
}};

// 测试数据
const users = [];
for (let i = 1; i <= 1000; i++) {{
  users.push({{
    username: `testuser_${{i.toString().padStart(3, '0')}}`,
    password: 'Test@123'
  }});
}}

// 全局变量
let authToken = '';

export default function () {{
  const baseUrl = __ENV.BASE_URL || 'http://localhost:8080';
  const user = users[Math.floor(Math.random() * users.length)];
  
  // 根据权重随机选择要执行的操作
  const rand = Math.random() * 100;
  
'''
    
    # 生成基于权重的条件判断
    cumulative_weight = 0
    for i, interface in enumerate(spec_data['interfaces']):
        cumulative_weight += interface['weight']
        condition = f"rand < {cumulative_weight}" if i == 0 else f"rand >= {cumulative_weight - interface['weight']} && rand < {cumulative_weight}"
        
        method = 'POST' if 'POST' in interface['path'] else 'GET'
        path = interface['path']
        
        if '登录' in interface['name']:
            script += f'''  if ({condition}) {{
    // {interface['name']} ({interface['weight']}%)
    const loginPayload = JSON.stringify({{
      username: user.username,
      password: user.password
    }});
    
    const loginParams = {{
      headers: {{
        'Content-Type': 'application/json',
      }},
      tags: {{ name: '{interface['name']}' }},
    }};
    
    const loginResponse = http.{method.lower()}(`${{baseUrl}}{path}`, loginPayload, loginParams);
    
    const loginSuccess = check(loginResponse, {{
      '{interface['name']} - 状态码为 200': (r) => r.status === 200,
      '{interface['name']} - 响应时间 < {interface['response_time']}ms': (r) => r.timings.duration < {interface['response_time']},
      '{interface['name']} - 包含 token': (r) => r.json('token') !== undefined,
    }});
    
    if (!loginSuccess) {{
      errorRate.add(1);
    }} else {{
      // 保存 token
      const responseData = loginResponse.json();
      if (responseData && responseData.token) {{
        authToken = responseData.token;
      }}
    }}
    
    loginTrend.add(loginResponse.timings.duration);
  }}
'''
        elif '状态检查' in interface['name']:
            script += f'''  else if ({condition}) {{
    // {interface['name']} ({interface['weight']}%)
    const statusParams = {{
      headers: {{
        'Authorization': `Bearer ${{authToken}}`,
        'Content-Type': 'application/json',
      }},
      tags: {{ name: '{interface['name']}' }},
    }};
    
    const statusResponse = http.{method.lower()}(`${{baseUrl}}{path}`, null, statusParams);
    
    const statusSuccess = check(statusResponse, {{
      '{interface['name']} - 状态码为 200': (r) => r.status === 200,
      '{interface['name']} - 响应时间 < {interface['response_time']}ms': (r) => r.timings.duration < {interface['response_time']},
    }});
    
    if (!statusSuccess) {{
      errorRate.add(1);
    }}
    
    statusTrend.add(statusResponse.timings.duration);
  }}
'''
        elif '登出' in interface['name']:
            script += f'''  else if ({condition}) {{
    // {interface['name']} ({interface['weight']}%)
    const logoutParams = {{
      headers: {{
        'Authorization': `Bearer ${{authToken}}`,
        'Content-Type': 'application/json',
      }},
      tags: {{ name: '{interface['name']}' }},
    }};
    
    const logoutResponse = http.{method.lower()}(`${{baseUrl}}{path}`, null, logoutParams);
    
    const logoutSuccess = check(logoutResponse, {{
      '{interface['name']} - 状态码为 200': (r) => r.status === 200,
      '{interface['name']} - 响应时间 < {interface['response_time']}ms': (r) => r.timings.duration < {interface['response_time']},
    }});
    
    if (!logoutSuccess) {{
      errorRate.add(1);
    }} else {{
      // 清除 token
      authToken = '';
    }}
    
    logoutTrend.add(logoutResponse.timings.duration);
  }}
'''
        else:
            # 通用接口
            script += f'''  else if ({condition}) {{
    // {interface['name']} ({interface['weight']}%)
    const params = {{
      headers: {{
        'Authorization': authToken ? `Bearer ${{authToken}}` : '',
        'Content-Type': 'application/json',
      }},
      tags: {{ name: '{interface['name']}' }},
    }};
    
    const response = http.{method.lower()}(`${{baseUrl}}{path}`, null, params);
    
    const success = check(response, {{
      '{interface['name']} - 状态码为 200': (r) => r.status === 200,
      '{interface['name']} - 响应时间 < {interface['response_time']}ms': (r) => r.timings.duration < {interface['response_time']},
    }});
    
    if (!success) {{
      errorRate.add(1);
    }}
  }}
'''
    
    script += f'''
  // 用户思考时间
  sleep(Math.random() * 2 + 1); // 1-3秒随机等待
}}

// 测试结束后的清理工作
export function teardown(data) {{
  console.log('测试完成，清理资源...');
}}

/*
压测配置建议:
目标 TPS: {spec_data['total_tps']}/s
建议并发用户数: {spec_data['total_tps'] // 2} - {spec_data['total_tps']}

运行命令示例:
k6 run k6_test.js
k6 run --vus {spec_data['total_tps']} --duration 300s k6_test.js
k6 run --env BASE_URL=http://your-api.com k6_test.js

环境变量:
BASE_URL: API 基础地址 (默认: http://localhost:8080)
*/'''
    
    return script


def main():
    parser = argparse.ArgumentParser(description="Generate K6 script from perf-spec.md")
    parser.add_argument("--spec-file", required=True, help="Path to perf-spec.md")
    parser.add_argument("--output", required=True, help="Output K6 script path")
    args = parser.parse_args()
    
    # 解析规格文件
    spec_data = parse_perf_spec(args.spec_file)
    
    if not spec_data['interfaces']:
        print("警告：未找到接口信息，请检查 perf-spec.md 格式")
        return 1
    
    # 生成脚本
    script_content = generate_k6_script(spec_data)
    
    # 创建输出目录
    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    
    # 写入文件
    with open(args.output, 'w', encoding='utf-8') as f:
        f.write(script_content)
    
    print(f"已生成 K6 脚本：{args.output}")
    print(f"接口数量：{len(spec_data['interfaces'])}")
    print(f"目标 TPS：{spec_data['total_tps']}/s")
    print(f"压力阶段：{len(spec_data['stages'])} 个")
    
    return 0


if __name__ == "__main__":
    exit(main())