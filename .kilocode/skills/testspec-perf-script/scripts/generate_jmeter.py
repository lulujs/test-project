#!/usr/bin/env python3
"""
TestSpec JMeter 脚本生成器：根据 perf-spec.md 生成 JMeter JMX 配置文件

用法：
    python generate_jmeter.py --spec-file specs/perf-spec.md --output artifacts/perf-scripts/jmeter_test.jmx
"""
import argparse
import os
import re
import xml.etree.ElementTree as ET
from xml.dom import minidom
from pathlib import Path


def parse_perf_spec(spec_file: str) -> dict:
    """解析性能测试规格文件"""
    with open(spec_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取接口信息
    interfaces = []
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


def create_jmeter_xml(spec_data: dict) -> str:
    """生成 JMeter JMX 配置文件"""
    
    # 创建根元素
    jmeterTestPlan = ET.Element('jmeterTestPlan', {
        'version': '1.2',
        'properties': '5.0',
        'jmeter': '5.4.1'
    })
    
    # 添加 hashTree
    hashTree = ET.SubElement(jmeterTestPlan, 'hashTree')
    
    # 创建 TestPlan
    testPlan = ET.SubElement(hashTree, 'TestPlan', {
        'guiclass': 'TestPlanGui',
        'testclass': 'TestPlan',
        'testname': 'TestSpec 性能测试计划',
        'enabled': 'true'
    })
    
    # TestPlan 属性
    ET.SubElement(testPlan, 'stringProp', {'name': 'TestPlan.comments'}).text = '基于 TestSpec 自动生成的性能测试计划'
    ET.SubElement(testPlan, 'boolProp', {'name': 'TestPlan.functional_mode'}).text = 'false'
    ET.SubElement(testPlan, 'boolProp', {'name': 'TestPlan.tearDown_on_shutdown'}).text = 'true'
    ET.SubElement(testPlan, 'boolProp', {'name': 'TestPlan.serialize_threadgroups'}).text = 'false'
    
    # Arguments
    arguments = ET.SubElement(testPlan, 'elementProp', {
        'name': 'TestPlan.arguments',
        'elementType': 'Arguments',
        'guiclass': 'ArgumentsPanel',
        'testclass': 'Arguments',
        'testname': '用户定义的变量',
        'enabled': 'true'
    })
    
    collectionProp = ET.SubElement(arguments, 'collectionProp', {'name': 'Arguments.arguments'})
    
    # 添加变量
    variables = [
        ('BASE_URL', 'http://localhost:8080', '服务器地址'),
        ('USERS', str(spec_data['total_tps']), '并发用户数'),
        ('RAMP_TIME', '300', '启动时间(秒)'),
        ('DURATION', '600', '测试持续时间(秒)')
    ]
    
    for var_name, var_value, var_comment in variables:
        elementProp = ET.SubElement(collectionProp, 'elementProp', {
            'name': var_name,
            'elementType': 'Argument'
        })
        ET.SubElement(elementProp, 'stringProp', {'name': 'Argument.name'}).text = var_name
        ET.SubElement(elementProp, 'stringProp', {'name': 'Argument.value'}).text = var_value
        ET.SubElement(elementProp, 'stringProp', {'name': 'Argument.metadata'}).text = '='
        ET.SubElement(elementProp, 'stringProp', {'name': 'Argument.desc'}).text = var_comment
    
    # TestPlan hashTree
    testPlanHashTree = ET.SubElement(hashTree, 'hashTree')
    
    # 添加 HTTP Request Defaults
    httpDefaults = ET.SubElement(testPlanHashTree, 'ConfigTestElement', {
        'guiclass': 'HttpDefaultsGui',
        'testclass': 'ConfigTestElement',
        'testname': 'HTTP请求默认值',
        'enabled': 'true'
    })
    
    ET.SubElement(httpDefaults, 'elementProp', {
        'name': 'HTTPsampler.Arguments',
        'elementType': 'Arguments',
        'guiclass': 'HTTPArgumentsPanel',
        'testclass': 'Arguments',
        'testname': '用户定义的变量',
        'enabled': 'true'
    }).append(ET.Element('collectionProp', {'name': 'Arguments.arguments'}))
    
    ET.SubElement(httpDefaults, 'stringProp', {'name': 'HTTPSampler.domain'}).text = '${__P(BASE_URL,localhost)}'
    ET.SubElement(httpDefaults, 'stringProp', {'name': 'HTTPSampler.port'}).text = '8080'
    ET.SubElement(httpDefaults, 'stringProp', {'name': 'HTTPSampler.protocol'}).text = 'http'
    ET.SubElement(httpDefaults, 'stringProp', {'name': 'HTTPSampler.contentEncoding'}).text = 'UTF-8'
    ET.SubElement(httpDefaults, 'stringProp', {'name': 'HTTPSampler.path'}).text = ''
    ET.SubElement(httpDefaults, 'stringProp', {'name': 'HTTPSampler.implementation'}).text = 'HttpClient4'
    ET.SubElement(httpDefaults, 'stringProp', {'name': 'HTTPSampler.connect_timeout'}).text = '10000'
    ET.SubElement(httpDefaults, 'stringProp', {'name': 'HTTPSampler.response_timeout'}).text = '30000'
    
    # HTTP Defaults hashTree
    ET.SubElement(testPlanHashTree, 'hashTree')
    
    # 添加 Header Manager
    headerManager = ET.SubElement(testPlanHashTree, 'HeaderManager', {
        'guiclass': 'HeaderPanel',
        'testclass': 'HeaderManager',
        'testname': 'HTTP信息头管理器',
        'enabled': 'true'
    })
    
    headers = ET.SubElement(headerManager, 'collectionProp', {'name': 'HeaderManager.headers'})
    
    # 添加 Content-Type header
    header = ET.SubElement(headers, 'elementProp', {
        'name': '',
        'elementType': 'Header'
    })
    ET.SubElement(header, 'stringProp', {'name': 'Header.name'}).text = 'Content-Type'
    ET.SubElement(header, 'stringProp', {'name': 'Header.value'}).text = 'application/json'
    
    # Header Manager hashTree
    ET.SubElement(testPlanHashTree, 'hashTree')
    
    # 创建 Thread Group
    threadGroup = ET.SubElement(testPlanHashTree, 'ThreadGroup', {
        'guiclass': 'ThreadGroupGui',
        'testclass': 'ThreadGroup',
        'testname': '性能测试线程组',
        'enabled': 'true'
    })
    
    ET.SubElement(threadGroup, 'stringProp', {'name': 'ThreadGroup.on_sample_error'}).text = 'continue'
    
    # Thread Group 属性
    elementProp = ET.SubElement(threadGroup, 'elementProp', {
        'name': 'ThreadGroup.main_controller',
        'elementType': 'LoopController',
        'guiclass': 'LoopControlPanel',
        'testclass': 'LoopController',
        'testname': '循环控制器',
        'enabled': 'true'
    })
    
    ET.SubElement(elementProp, 'boolProp', {'name': 'LoopController.continue_forever'}).text = 'false'
    ET.SubElement(elementProp, 'intProp', {'name': 'LoopController.loops'}).text = '-1'
    
    ET.SubElement(threadGroup, 'stringProp', {'name': 'ThreadGroup.num_threads'}).text = '${__P(USERS,' + str(spec_data['total_tps']) + ')}'
    ET.SubElement(threadGroup, 'stringProp', {'name': 'ThreadGroup.ramp_time'}).text = '${__P(RAMP_TIME,300)}'
    ET.SubElement(threadGroup, 'boolProp', {'name': 'ThreadGroup.scheduler'}).text = 'true'
    ET.SubElement(threadGroup, 'stringProp', {'name': 'ThreadGroup.duration'}).text = '${__P(DURATION,600)}'
    ET.SubElement(threadGroup, 'stringProp', {'name': 'ThreadGroup.delay'}).text = '0'
    ET.SubElement(threadGroup, 'boolProp', {'name': 'ThreadGroup.same_user_on_next_iteration'}).text = 'true'
    
    # Thread Group hashTree
    threadGroupHashTree = ET.SubElement(testPlanHashTree, 'hashTree')
    
    # 添加 CSV Data Set Config (用户数据)
    csvDataSet = ET.SubElement(threadGroupHashTree, 'CSVDataSet', {
        'guiclass': 'TestBeanGUI',
        'testclass': 'CSVDataSet',
        'testname': '用户数据配置',
        'enabled': 'true'
    })
    
    ET.SubElement(csvDataSet, 'stringProp', {'name': 'delimiter'}).text = ','
    ET.SubElement(csvDataSet, 'stringProp', {'name': 'fileEncoding'}).text = 'UTF-8'
    ET.SubElement(csvDataSet, 'stringProp', {'name': 'filename'}).text = 'users.csv'
    ET.SubElement(csvDataSet, 'boolProp', {'name': 'ignoreFirstLine'}).text = 'true'
    ET.SubElement(csvDataSet, 'boolProp', {'name': 'quotedData'}).text = 'false'
    ET.SubElement(csvDataSet, 'boolProp', {'name': 'recycle'}).text = 'true'
    ET.SubElement(csvDataSet, 'stringProp', {'name': 'shareMode'}).text = 'shareMode.all'
    ET.SubElement(csvDataSet, 'boolProp', {'name': 'stopThread'}).text = 'false'
    ET.SubElement(csvDataSet, 'stringProp', {'name': 'variableNames'}).text = 'username,password'
    
    # CSV hashTree
    ET.SubElement(threadGroupHashTree, 'hashTree')
    
    # 添加 Weighted Switch Controller
    switchController = ET.SubElement(threadGroupHashTree, 'ModuleController', {
        'guiclass': 'ModuleControllerGui',
        'testclass': 'ModuleController',
        'testname': '加权切换控制器',
        'enabled': 'true'
    })
    
    # 为每个接口创建 HTTP Request
    for interface in spec_data['interfaces']:
        method = 'POST' if 'POST' in interface['path'] else 'GET'
        
        # 创建 Throughput Controller (用于控制权重)
        throughputController = ET.SubElement(threadGroupHashTree, 'ThroughputController', {
            'guiclass': 'ThroughputControllerGui',
            'testclass': 'ThroughputController',
            'testname': f'{interface["name"]} 控制器',
            'enabled': 'true'
        })
        
        ET.SubElement(throughputController, 'intProp', {'name': 'ThroughputController.style'}).text = '1'
        ET.SubElement(throughputController, 'floatProp', {'name': 'ThroughputController.percentThroughput'}).text = str(interface['weight'])
        ET.SubElement(throughputController, 'boolProp', {'name': 'ThroughputController.perThread'}).text = 'false'
        
        # Throughput Controller hashTree
        throughputHashTree = ET.SubElement(threadGroupHashTree, 'hashTree')
        
        # HTTP Request
        httpRequest = ET.SubElement(throughputHashTree, 'HTTPSamplerProxy', {
            'guiclass': 'HttpTestSampleGui',
            'testclass': 'HTTPSamplerProxy',
            'testname': interface['name'],
            'enabled': 'true'
        })
        
        # HTTP Request 属性
        arguments = ET.SubElement(httpRequest, 'elementProp', {
            'name': 'HTTPsampler.Arguments',
            'elementType': 'Arguments',
            'guiclass': 'HTTPArgumentsPanel',
            'testclass': 'Arguments',
            'testname': '用户定义的变量',
            'enabled': 'true'
        })
        
        ET.SubElement(arguments, 'collectionProp', {'name': 'Arguments.arguments'})
        
        ET.SubElement(httpRequest, 'stringProp', {'name': 'HTTPSampler.domain'}).text = ''
        ET.SubElement(httpRequest, 'stringProp', {'name': 'HTTPSampler.port'}).text = ''
        ET.SubElement(httpRequest, 'stringProp', {'name': 'HTTPSampler.protocol'}).text = ''
        ET.SubElement(httpRequest, 'stringProp', {'name': 'HTTPSampler.contentEncoding'}).text = ''
        ET.SubElement(httpRequest, 'stringProp', {'name': 'HTTPSampler.path'}).text = interface['path']
        ET.SubElement(httpRequest, 'stringProp', {'name': 'HTTPSampler.method'}).text = method
        ET.SubElement(httpRequest, 'boolProp', {'name': 'HTTPSampler.follow_redirects'}).text = 'true'
        ET.SubElement(httpRequest, 'boolProp', {'name': 'HTTPSampler.auto_redirects'}).text = 'false'
        ET.SubElement(httpRequest, 'boolProp', {'name': 'HTTPSampler.use_keepalive'}).text = 'true'
        ET.SubElement(httpRequest, 'boolProp', {'name': 'HTTPSampler.DO_MULTIPART_POST'}).text = 'false'
        
        # 如果是 POST 请求，添加请求体
        if method == 'POST' and '登录' in interface['name']:
            ET.SubElement(httpRequest, 'stringProp', {'name': 'HTTPSampler.postBodyRaw'}).text = 'true'
            
            # 添加 JSON 请求体
            bodyData = ET.SubElement(httpRequest, 'elementProp', {
                'name': 'HTTPsampler.Arguments',
                'elementType': 'Arguments'
            })
            
            bodyArgs = ET.SubElement(bodyData, 'collectionProp', {'name': 'Arguments.arguments'})
            
            bodyArg = ET.SubElement(bodyArgs, 'elementProp', {
                'name': '',
                'elementType': 'HTTPArgument'
            })
            
            ET.SubElement(bodyArg, 'boolProp', {'name': 'HTTPArgument.always_encode'}).text = 'false'
            ET.SubElement(bodyArg, 'stringProp', {'name': 'Argument.value'}).text = '{"username":"${username}","password":"${password}"}'
            ET.SubElement(bodyArg, 'stringProp', {'name': 'Argument.metadata'}).text = '='
        
        # HTTP Request hashTree
        httpRequestHashTree = ET.SubElement(throughputHashTree, 'hashTree')
        
        # 添加响应断言
        responseAssertion = ET.SubElement(httpRequestHashTree, 'ResponseAssertion', {
            'guiclass': 'AssertionGui',
            'testclass': 'ResponseAssertion',
            'testname': f'{interface["name"]} 响应断言',
            'enabled': 'true'
        })
        
        ET.SubElement(responseAssertion, 'collectionProp', {'name': 'Asserion.test_strings'}).append(
            ET.Element('stringProp', {'name': '49586'}, text='200')
        )
        ET.SubElement(responseAssertion, 'stringProp', {'name': 'Assertion.custom_message'}).text = ''
        ET.SubElement(responseAssertion, 'stringProp', {'name': 'Assertion.test_field'}).text = 'Assertion.response_code'
        ET.SubElement(responseAssertion, 'boolProp', {'name': 'Assertion.assume_success'}).text = 'false'
        ET.SubElement(responseAssertion, 'intProp', {'name': 'Assertion.test_type'}).text = '1'
        
        # Response Assertion hashTree
        ET.SubElement(httpRequestHashTree, 'hashTree')
        
        # 添加响应时间断言
        durationAssertion = ET.SubElement(httpRequestHashTree, 'DurationAssertion', {
            'guiclass': 'DurationAssertionGui',
            'testclass': 'DurationAssertion',
            'testname': f'{interface["name"]} 响应时间断言',
            'enabled': 'true'
        })
        
        ET.SubElement(durationAssertion, 'stringProp', {'name': 'DurationAssertion.duration'}).text = str(interface['response_time'])
        
        # Duration Assertion hashTree
        ET.SubElement(httpRequestHashTree, 'hashTree')
    
    # 添加监听器
    # View Results Tree
    viewResults = ET.SubElement(threadGroupHashTree, 'ResultCollector', {
        'guiclass': 'ViewResultsFullVisualizer',
        'testclass': 'ResultCollector',
        'testname': '察看结果树',
        'enabled': 'true'
    })
    
    ET.SubElement(viewResults, 'boolProp', {'name': 'ResultCollector.error_logging'}).text = 'false'
    ET.SubElement(viewResults, 'objProp')
    ET.SubElement(viewResults, 'stringProp', {'name': 'filename'}).text = ''
    
    # View Results hashTree
    ET.SubElement(threadGroupHashTree, 'hashTree')
    
    # Summary Report
    summaryReport = ET.SubElement(threadGroupHashTree, 'ResultCollector', {
        'guiclass': 'SummaryReport',
        'testclass': 'ResultCollector',
        'testname': '汇总报告',
        'enabled': 'true'
    })
    
    ET.SubElement(summaryReport, 'boolProp', {'name': 'ResultCollector.error_logging'}).text = 'false'
    ET.SubElement(summaryReport, 'objProp')
    ET.SubElement(summaryReport, 'stringProp', {'name': 'filename'}).text = 'summary_report.jtl'
    
    # Summary Report hashTree
    ET.SubElement(threadGroupHashTree, 'hashTree')
    
    # 格式化 XML
    rough_string = ET.tostring(jmeterTestPlan, 'utf-8')
    reparsed = minidom.parseString(rough_string)
    return reparsed.toprettyxml(indent="  ", encoding='utf-8').decode('utf-8')


def main():
    parser = argparse.ArgumentParser(description="Generate JMeter JMX from perf-spec.md")
    parser.add_argument("--spec-file", required=True, help="Path to perf-spec.md")
    parser.add_argument("--output", required=True, help="Output JMX file path")
    args = parser.parse_args()
    
    # 解析规格文件
    spec_data = parse_perf_spec(args.spec_file)
    
    if not spec_data['interfaces']:
        print("警告：未找到接口信息，请检查 perf-spec.md 格式")
        return 1
    
    # 生成 JMX 配置
    jmx_content = create_jmeter_xml(spec_data)
    
    # 创建输出目录
    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    
    # 写入文件
    with open(args.output, 'w', encoding='utf-8') as f:
        f.write(jmx_content)
    
    # 生成用户数据文件
    users_csv_path = os.path.join(os.path.dirname(args.output), 'users.csv')
    with open(users_csv_path, 'w', encoding='utf-8') as f:
        f.write('username,password\n')
        for i in range(1, 1001):
            f.write(f'testuser_{i:03d},Test@123\n')
    
    print(f"已生成 JMeter JMX 文件：{args.output}")
    print(f"已生成用户数据文件：{users_csv_path}")
    print(f"接口数量：{len(spec_data['interfaces'])}")
    print(f"目标 TPS：{spec_data['total_tps']}/s")
    print("\n运行方式：")
    print(f"jmeter -n -t {os.path.basename(args.output)} -l results.jtl")
    print(f"jmeter -n -t {os.path.basename(args.output)} -l results.jtl -JUSERS=500 -JDURATION=600")
    
    return 0


if __name__ == "__main__":
    exit(main())