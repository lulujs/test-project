#!/usr/bin/env python3
"""
TestSpec K6 结果分析器：解析 K6 JSON 结果并生成性能分析报告

用法：
    python analyze_k6_results.py --spec-file specs/perf-spec.md --results-file artifacts/k6-results.json --output perf-report.md
"""
import argparse
import json
import re
import statistics
from datetime import datetime
from pathlib import Path


def parse_perf_spec(spec_file: str) -> dict:
    """解析性能测试规格文件，提取 SLA 指标"""
    with open(spec_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取接口信息和目标指标
    interfaces = []
    table_pattern = r'\| ([^|]+) \| ([^|]+) \| (\d+)% \| (\d+) \| < (\d+)ms \|'
    matches = re.findall(table_pattern, content)
    
    for match in matches:
        if '接口名称' not in match[0]:
            interfaces.append({
                'name': match[0].strip(),
                'path': match[1].strip(),
                'weight': int(match[2]),
                'target_tps': int(match[3]),
                'target_p95': int(match[4])
            })
    
    # 提取总目标 TPS
    total_tps_match = re.search(r'总目标 TPS：\*\* (\d+)/s', content)
    total_tps = int(total_tps_match.group(1)) if total_tps_match else 500
    
    # 提取错误率阈值
    error_rate_match = re.search(r'错误率.*?< ([\d.]+)%', content)
    max_error_rate = float(error_rate_match.group(1)) if error_rate_match else 0.1
    
    return {
        'interfaces': interfaces,
        'total_tps': total_tps,
        'max_error_rate': max_error_rate / 100  # 转换为小数
    }


def analyze_k6_results(results_file: str) -> dict:
    """分析 K6 JSON 结果文件"""
    with open(results_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # K6 JSON 输出是每行一个 JSON 对象
    metrics = {}
    http_reqs = []
    
    for line in lines:
        try:
            data = json.loads(line.strip())
            
            if data['type'] == 'Point':
                metric_name = data['metric']
                tags = data.get('data', {}).get('tags', {})
                value = data.get('data', {}).get('value', 0)
                
                # 收集 HTTP 请求数据
                if metric_name == 'http_req_duration':
                    http_reqs.append({
                        'name': tags.get('name', 'unknown'),
                        'method': tags.get('method', 'GET'),
                        'status': tags.get('status', '200'),
                        'duration': value,
                        'timestamp': data.get('data', {}).get('time', '')
                    })
                
                # 收集其他指标
                if metric_name not in metrics:
                    metrics[metric_name] = []
                metrics[metric_name].append(value)
                
        except json.JSONDecodeError:
            continue
    
    # 计算统计指标
    analysis = {
        'total_requests': len(http_reqs),
        'http_reqs': http_reqs,
        'metrics': {}
    }
    
    # 按接口分组分析
    interface_stats = {}
    for req in http_reqs:
        name = req['name']
        if name not in interface_stats:
            interface_stats[name] = {
                'durations': [],
                'total_count': 0,
                'error_count': 0
            }
        
        interface_stats[name]['durations'].append(req['duration'])
        interface_stats[name]['total_count'] += 1
        
        # 统计错误（非 2xx 状态码）
        if not req['status'].startswith('2'):
            interface_stats[name]['error_count'] += 1
    
    # 计算每个接口的统计数据
    for name, stats in interface_stats.items():
        durations = stats['durations']
        if durations:
            analysis['metrics'][name] = {
                'count': stats['total_count'],
                'error_count': stats['error_count'],
                'error_rate': stats['error_count'] / stats['total_count'],
                'avg_duration': statistics.mean(durations),
                'p50_duration': statistics.median(durations),
                'p95_duration': statistics.quantiles(durations, n=20)[18] if len(durations) > 20 else max(durations),
                'p99_duration': statistics.quantiles(durations, n=100)[98] if len(durations) > 100 else max(durations),
                'max_duration': max(durations),
                'min_duration': min(durations)
            }
    
    return analysis


def compare_with_sla(spec: dict, analysis: dict) -> dict:
    """将分析结果与 SLA 规格进行对比"""
    comparison = {
        'overall_status': 'PASS',
        'interface_results': [],
        'failed_metrics': [],
        'p0_passed': True,
        'p1_passed': True,
        'p2_passed': True
    }
    
    # 检查每个接口的指标
    for interface in spec['interfaces']:
        name = interface['name']
        if name in analysis['metrics']:
            actual = analysis['metrics'][name]
            
            # 响应时间检查
            p95_pass = actual['p95_duration'] <= interface['target_p95']
            error_rate_pass = actual['error_rate'] <= spec['max_error_rate']
            
            result = {
                'name': name,
                'target_p95': interface['target_p95'],
                'actual_p95': round(actual['p95_duration'], 2),
                'p95_pass': p95_pass,
                'target_error_rate': spec['max_error_rate'],
                'actual_error_rate': round(actual['error_rate'], 4),
                'error_rate_pass': error_rate_pass,
                'overall_pass': p95_pass and error_rate_pass
            }
            
            comparison['interface_results'].append(result)
            
            # 记录失败的指标
            if not p95_pass:
                comparison['failed_metrics'].append({
                    'interface': name,
                    'metric': 'p95_response_time',
                    'expected': interface['target_p95'],
                    'actual': actual['p95_duration'],
                    'priority': 'P0'
                })
                comparison['p0_passed'] = False
            
            if not error_rate_pass:
                comparison['failed_metrics'].append({
                    'interface': name,
                    'metric': 'error_rate',
                    'expected': spec['max_error_rate'],
                    'actual': actual['error_rate'],
                    'priority': 'P0'
                })
                comparison['p0_passed'] = False
    
    # 确定整体状态
    if not comparison['p0_passed']:
        comparison['overall_status'] = 'FAIL'
    elif not comparison['p1_passed']:
        comparison['overall_status'] = 'WARNING'
    
    return comparison


def generate_report(spec: dict, analysis: dict, comparison: dict) -> str:
    """生成性能分析报告"""
    
    report = f"""# 性能测试分析报告

## 执行概要
- 执行时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- 压测工具：K6
- 总请求数：{analysis['total_requests']:,}
- 测试接口数：{len(analysis['metrics'])}

## 质量门禁结果

### 整体判定：{get_status_emoji(comparison['overall_status'])} {comparison['overall_status']}
- P0 指标：{'✅ 全部通过' if comparison['p0_passed'] else '❌ 存在不通过'}
- P1 指标：{'✅ 全部通过' if comparison['p1_passed'] else '❌ 存在不通过'}
- P2 指标：{'✅ 全部通过' if comparison['p2_passed'] else '❌ 存在不通过'}

## 性能指标对比

### 响应时间分析
| 接口名称 | 目标 P95 | 实际 P95 | 目标 P99 | 实际 P99 | 状态 |
|---------|---------|---------|---------|---------|------|"""
    
    for result in comparison['interface_results']:
        name = result['name']
        if name in analysis['metrics']:
            actual = analysis['metrics'][name]
            status = '✅ PASS' if result['p95_pass'] else '❌ FAIL'
            report += f"""
| {name} | < {result['target_p95']}ms | {result['actual_p95']:.1f}ms | - | {actual['p99_duration']:.1f}ms | {status} |"""
    
    report += f"""

### 错误率分析
| 接口名称 | 目标错误率 | 实际错误率 | 错误请求数 | 状态 |
|---------|-----------|-----------|-----------|------|"""
    
    for result in comparison['interface_results']:
        name = result['name']
        if name in analysis['metrics']:
            actual = analysis['metrics'][name]
            status = '✅ PASS' if result['error_rate_pass'] else '❌ FAIL'
            report += f"""
| {name} | < {result['target_error_rate']:.3%} | {result['actual_error_rate']:.3%} | {actual['error_count']} | {status} |"""
    
    # 不达标项分析
    if comparison['failed_metrics']:
        report += f"""

## 不达标项分析

"""
        for i, metric in enumerate(comparison['failed_metrics'], 1):
            report += f"""### {i}. {metric['interface']} - {metric['metric']}
- 目标值：{metric['expected']}
- 实际值：{metric['actual']}
- 优先级：{metric['priority']}
- 建议：需要优化该接口的性能

"""
    
    report += f"""
## 详细统计数据

### 按接口统计
"""
    
    for name, stats in analysis['metrics'].items():
        report += f"""
#### {name}
- 总请求数：{stats['count']:,}
- 平均响应时间：{stats['avg_duration']:.1f}ms
- P50 响应时间：{stats['p50_duration']:.1f}ms
- P95 响应时间：{stats['p95_duration']:.1f}ms
- P99 响应时间：{stats['p99_duration']:.1f}ms
- 最大响应时间：{stats['max_duration']:.1f}ms
- 错误率：{stats['error_rate']:.3%}
"""
    
    report += f"""
## 优化建议

### 立即优化（P0）
"""
    
    p0_issues = [m for m in comparison['failed_metrics'] if m['priority'] == 'P0']
    if p0_issues:
        for issue in p0_issues:
            report += f"- 优化 {issue['interface']} 接口的 {issue['metric']}\n"
    else:
        report += "无\n"
    
    report += f"""
### 建议优化（P1）
- 监控系统资源使用情况
- 建立性能基线数据
- 定期进行性能回归测试

### 长期优化（P2）
- 实施性能监控告警
- 优化数据库查询性能
- 考虑缓存策略优化

---
*报告生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
    
    return report


def get_status_emoji(status: str) -> str:
    """获取状态对应的 emoji"""
    emoji_map = {
        'PASS': '✅',
        'WARNING': '⚠️',
        'FAIL': '❌'
    }
    return emoji_map.get(status, '❓')


def main():
    parser = argparse.ArgumentParser(description="Analyze K6 performance test results")
    parser.add_argument("--spec-file", required=True, help="Path to perf-spec.md")
    parser.add_argument("--results-file", required=True, help="Path to K6 results JSON file")
    parser.add_argument("--output", required=True, help="Output report file path")
    args = parser.parse_args()
    
    try:
        # 解析性能规格
        spec = parse_perf_spec(args.spec_file)
        print(f"已解析性能规格：{len(spec['interfaces'])} 个接口")
        
        # 分析 K6 结果
        analysis = analyze_k6_results(args.results_file)
        print(f"已分析 K6 结果：{analysis['total_requests']} 个请求")
        
        # SLA 对比
        comparison = compare_with_sla(spec, analysis)
        print(f"SLA 对比完成：{comparison['overall_status']}")
        
        # 生成报告
        report = generate_report(spec, analysis, comparison)
        
        # 写入报告文件
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(report)
        
        # 生成结构化数据（用于 CI/CD）
        analysis_json = {
            'overall_status': comparison['overall_status'],
            'p0_passed': comparison['p0_passed'],
            'p1_passed': comparison['p1_passed'],
            'p2_passed': comparison['p2_passed'],
            'failed_metrics': comparison['failed_metrics'],
            'total_requests': analysis['total_requests'],
            'interface_count': len(analysis['metrics'])
        }
        
        json_output = args.output.replace('.md', '.json')
        with open(json_output, 'w', encoding='utf-8') as f:
            json.dump(analysis_json, f, indent=2, ensure_ascii=False)
        
        print(f"✅ 性能分析报告已生成：{args.output}")
        print(f"✅ 结构化数据已生成：{json_output}")
        print(f"📊 整体状态：{comparison['overall_status']}")
        
        # 返回状态码（用于 CI/CD）
        if comparison['overall_status'] == 'FAIL':
            return 1
        elif comparison['overall_status'] == 'WARNING':
            return 2
        else:
            return 0
            
    except Exception as e:
        print(f"❌ 分析失败：{str(e)}")
        return 1


if __name__ == "__main__":
    exit(main())