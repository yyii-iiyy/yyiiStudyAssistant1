import json
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse

# 全局变量存储数据
assignments_db = []
questions_db = []
materials_db = []


class SimpleHandler(BaseHTTPRequestHandler):
    def _set_cors_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS, PUT, PATCH, DELETE')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')

    def do_OPTIONS(self):
        self.send_response(200)
        self._set_cors_headers()
        self.end_headers()

    def do_GET(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path

        if path == '/api/assignments':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self._set_cors_headers()
            self.end_headers()

            response = {
                'success': True,
                'data': assignments_db
            }
            self.wfile.write(json.dumps(response).encode())

        elif path == '/api/materials':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self._set_cors_headers()
            self.end_headers()

            # 模拟学习资料数据
            if not materials_db:
                materials_db.extend([
                    {
                        'id': 1,
                        'name': '机器学习基础笔记.pdf',
                        'type': 'pdf',
                        'size': '2.3MB',
                        'upload_date': '2024-01-15'
                    },
                    {
                        'id': 2,
                        'name': 'Python编程实践.py',
                        'type': 'code',
                        'size': '156KB',
                        'upload_date': '2024-01-10'
                    },
                    {
                        'id': 3,
                        'name': '深度学习讲义.pptx',
                        'type': 'ppt',
                        'size': '5.7MB',
                        'upload_date': '2024-01-08'
                    }
                ])

            response = {
                'success': True,
                'data': materials_db
            }
            self.wfile.write(json.dumps(response).encode())

        elif path == '/api/reminders':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self._set_cors_headers()
            self.end_headers()

            now = datetime.now()
            upcoming_assignments = []

            for assignment in assignments_db:
                if not assignment.get('completed', False):
                    try:
                        # 处理日期格式
                        deadline_str = assignment['deadline']
                        if 'T' in deadline_str:
                            deadline = datetime.fromisoformat(deadline_str.replace('Z', '+00:00'))
                        else:
                            deadline = datetime.fromisoformat(deadline_str)

                        days_left = (deadline - now).days

                        if days_left <= 7:  # 一周内的作业
                            upcoming_assignments.append({
                                **assignment,
                                'days_left': max(0, days_left),
                                'urgent': days_left <= 2
                            })
                    except Exception as e:
                        print(f"日期解析错误: {e}")
                        continue

            response = {
                'success': True,
                'data': upcoming_assignments
            }
            self.wfile.write(json.dumps(response).encode())

        elif path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self._set_cors_headers()
            self.end_headers()

            response = {
                'message': '完全修复版学习小助手后端',
                'status': '运行中',
                '作业数量': len(assignments_db),
                '问答数量': len(questions_db),
                '资料数量': len(materials_db),
                'endpoints': {
                    '获取作业': 'GET /api/assignments',
                    '发布作业': 'POST /api/assignments',
                    '标记完成': 'POST /api/assignments/complete',
                    'AI问答': 'POST /api/ask',
                    '学习资料': 'GET /api/materials',
                    '作业提醒': 'GET /api/reminders'
                }
            }
            self.wfile.write(json.dumps(response).encode())
        else:
            self.send_response(404)
            self.send_header('Content-type', 'application/json')
            self._set_cors_headers()
            self.end_headers()
            response = {'success': False, 'error': '接口不存在'}
            self.wfile.write(json.dumps(response).encode())

    def do_POST(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path

        if path == '/api/assignments':
            try:
                content_length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(content_length)
                data = json.loads(post_data.decode())

                # 保存作业到内存
                new_assignment = {
                    'id': len(assignments_db) + 1,
                    'title': data.get('title', ''),
                    'description': data.get('description', ''),
                    'deadline': data.get('deadline', ''),
                    'course': data.get('course', '其他'),
                    'created_at': datetime.now().isoformat(),
                    'completed': False
                }
                assignments_db.append(new_assignment)

                print(f"新作业发布: {new_assignment}")

                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self._set_cors_headers()
                self.end_headers()

                response = {
                    'success': True,
                    'message': '作业发布成功！',
                    'data': new_assignment
                }
                self.wfile.write(json.dumps(response).encode())

            except Exception as e:
                print(f"发布作业错误: {str(e)}")
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self._set_cors_headers()
                self.end_headers()
                response = {
                    'success': False,
                    'error': f'发布作业失败: {str(e)}'
                }
                self.wfile.write(json.dumps(response).encode())

        elif path == '/api/assignments/complete':
            try:
                content_length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(content_length)
                data = json.loads(post_data.decode())

                assignment_id = data.get('assignment_id')
                completed = data.get('completed', True)

                print(f"收到标记完成请求: assignment_id={assignment_id}, completed={completed}")
                print(f"当前作业数据库: {[a['id'] for a in assignments_db]}")

                # 找到对应的作业并更新状态
                assignment_found = False
                for assignment in assignments_db:
                    if assignment['id'] == assignment_id:
                        assignment['completed'] = completed
                        assignment_found = True
                        print(f"成功更新作业状态: ID={assignment_id}, 新状态={completed}")
                        break

                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self._set_cors_headers()
                self.end_headers()

                if assignment_found:
                    response = {
                        'success': True,
                        'message': '作业状态更新成功'
                    }
                else:
                    response = {
                        'success': False,
                        'error': f'未找到ID为 {assignment_id} 的作业'
                    }
                    print(f"错误: 未找到ID为 {assignment_id} 的作业")

                self.wfile.write(json.dumps(response).encode())

            except Exception as e:
                print(f"标记完成处理错误: {str(e)}")
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self._set_cors_headers()
                self.end_headers()
                response = {
                    'success': False,
                    'error': f'服务器错误: {str(e)}'
                }
                self.wfile.write(json.dumps(response).encode())

        elif path == '/api/ask':
            try:
                content_length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(content_length)
                data = json.loads(post_data.decode())
                question = data.get('question', '')

                # 保存问题记录
                questions_db.append({
                    'question': question,
                    'timestamp': datetime.now().isoformat()
                })

                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self._set_cors_headers()
                self.end_headers()

                # 智能回答逻辑
                answer = self.generate_smart_answer(question)

                response = {
                    'success': True,
                    'question': question,
                    'answer': answer,
                    'timestamp': datetime.now().isoformat()
                }
                self.wfile.write(json.dumps(response).encode())

            except Exception as e:
                print(f"AI问答处理错误: {str(e)}")
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self._set_cors_headers()
                self.end_headers()
                response = {
                    'success': False,
                    'error': f'AI服务暂时不可用: {str(e)}'
                }
                self.wfile.write(json.dumps(response).encode())
        else:
            self.send_response(404)
            self.send_header('Content-type', 'application/json')
            self._set_cors_headers()
            self.end_headers()
            response = {'success': False, 'error': '接口不存在'}
            self.wfile.write(json.dumps(response).encode())

    def generate_smart_answer(self, question):
        """生成智能回答"""
        question_lower = question.lower()

        # 扩展知识库
        knowledge_base = {
            '数据结构基础': '''数据结构是计算机存储、组织数据的方式。常见的数据结构包括：

• 数组：连续的内存空间
• 链表：通过指针连接的节点
• 栈：后进先出(LIFO)
• 队列：先进先出(FIFO)
• 树：层次结构，如二叉树、二叉搜索树
• 图：节点和边的集合

学习数据结构有助于提高算法效率和程序性能。''',

            '概率论与数理统计': '''概率论与数理统计是研究随机现象统计规律性的数学学科。

主要内容：
• 概率论：随机事件、概率计算、随机变量
• 数理统计：参数估计、假设检验、回归分析
• 应用：风险评估、数据分析、机器学习

这是人工智能和数据分析的重要数学基础。''',

            '人工智能导论': '''人工智能是研究、开发用于模拟、延伸和扩展人的智能的理论、方法、技术及应用系统的一门新的技术科学。

主要分支：
• 机器学习
• 自然语言处理
• 计算机视觉
• 专家系统
• 机器人技术

AI正在改变我们的生活和工作方式。''',

            '电路与电子技术基础': '''电路与电子技术基础是电子工程和计算机科学的重要基础课程。

主要内容：
• 电路分析：基尔霍夫定律、戴维南定理
• 半导体器件：二极管、晶体管
• 数字电路：逻辑门、组合逻辑、时序逻辑
• 模拟电路：放大器、滤波器

这是理解计算机硬件的基础。''',

            '大学英语': '''大学英语是培养学生英语综合应用能力的重要课程。

学习重点：
• 听力理解：听懂日常对话和学术讲座
• 口语表达：流利进行日常交流和学术讨论
• 阅读理解：理解各类英文材料和学术文献
• 写作能力：撰写英文邮件、报告和论文

英语是国际学术交流的重要工具。''',

            '马克思主义基本原理': '''马克思主义基本原理是理解社会历史发展规律的科学理论。

核心内容：
• 辩证唯物主义：物质与意识的关系
• 历史唯物主义：社会发展的基本规律
• 政治经济学：剩余价值理论
• 科学社会主义：社会主义和共产主义理论

这是理解现代社会的重要理论工具。''',

            '机器学习': '''机器学习是人工智能的一个分支，它使计算机能够在没有明确编程的情况下学习和改进。

主要类型：
• 监督学习：使用标记数据训练模型
• 无监督学习：发现数据中的隐藏模式
• 强化学习：通过试错学习最优策略

常见算法：线性回归、决策树、神经网络、K均值聚类等。''',

            '深度学习': '''深度学习是机器学习的一个子领域，使用多层神经网络来学习数据表示。

核心概念：
• 神经网络：模仿人脑的神经元连接
• 反向传播：训练神经网络的关键算法
• 卷积神经网络(CNN)：专门处理图像数据
• 循环神经网络(RNN)：适合序列数据

应用领域：图像识别、语音识别、自然语言处理等。''',

            'python': '''Python是一种高级编程语言，以简洁易读的语法著称。

特点：
• 简单易学，适合初学者
• 丰富的第三方库生态系统
• 跨平台兼容性
• 在AI、数据科学、Web开发中广泛应用

学习资源：
• 官方文档
• 在线教程和课程
• 实践项目''',

            '神经网络': '''神经网络是受人脑启发的计算模型。

基本结构：
• 输入层：接收数据
• 隐藏层：处理和学习特征
• 输出层：产生预测结果

训练过程：前向传播计算输出，反向传播调整权重。''',

            '数据科学': '''数据科学是从数据中提取知识和见解的跨学科领域。

主要步骤：
1. 数据收集和清洗
2. 探索性数据分析
3. 特征工程
4. 模型构建和训练
5. 结果评估和部署

常用工具：Python(Pandas, NumPy), R, SQL等。''',

            '人工智能': '''人工智能是计算机科学的一个分支，致力于创建能够执行通常需要人类智能的任务的机器和系统。

主要分支：
• 机器学习
• 自然语言处理
• 计算机视觉
• 机器人技术

应用：智能助手、自动驾驶、医疗诊断等。'''
        }

        # 查找匹配的回答
        for topic, answer in knowledge_base.items():
            if topic.lower() in question_lower:
                return answer

        # 学习建议
        if any(keyword in question_lower for keyword in ['学习', '怎么学', '如何学习', '学习方法']):
            return """我建议的学习方法：

1. **制定计划**：设定明确的学习目标和时间表
2. **理论与实践结合**：不仅要理解概念，还要动手编码实践
3. **循序渐进**：从基础开始，逐步深入复杂主题
4. **主动学习**：多提问、多讨论、多总结
5. **项目驱动**：通过实际项目巩固所学知识

记住：持续学习比短期突击更重要！"""

        # 作业相关
        if any(keyword in question_lower for keyword in ['作业', 'assignment', 'deadline']):
            return """关于作业管理的建议：

• 尽早开始，避免最后时刻匆忙完成
• 将大作业分解为小任务，逐个完成
• 遇到困难时及时向老师或同学求助
• 提交前仔细检查，确保符合要求
• 利用学习小助手跟踪所有作业的截止日期"""

        # 编程相关
        if any(keyword in question_lower for keyword in ['代码', '编程', '程序', 'bug', '错误']):
            return """编程学习建议：

1. **多写代码**：编程是实践技能，需要大量练习
2. **阅读优秀代码**：学习别人的编程风格和技巧
3. **调试技巧**：学会使用调试工具，理解错误信息
4. **版本控制**：使用Git管理代码版本
5. **文档和注释**：写好文档和注释，方便自己和他人理解"""

        # 时间管理
        if any(keyword in question_lower for keyword in ['时间', '管理', '计划', '安排']):
            return """时间管理建议：

• 使用日历或计划表记录所有截止日期
• 为每个任务分配优先级
• 使用番茄工作法提高专注力
• 定期回顾和调整计划
• 留出休息和放松的时间"""

        # 默认回答
        return f"""关于"{question}"，这是一个很好的问题！

虽然我现在还不能提供特别详细的专业回答，但我可以为您提供一些学习建议：

1. 查阅相关教材和学术资料
2. 在学术数据库搜索相关论文
3. 向专业老师或同学请教
4. 参加相关的在线课程或学习社区

随着学习小助手的不断完善，我将能够为您提供更精准、专业的解答。"""


if __name__ == '__main__':
    server = HTTPServer(('localhost', 5000), SimpleHandler)
    print('=' * 60)
    print('完全修复版学习小助手后端服务器运行中...')
    print('服务地址: http://localhost:5000')
    print('功能列表:')
    print('  • 作业管理 (发布、查看、标记完成)')
    print('  • AI智能问答')
    print('  • 学习资料管理')
    print('  • 作业提醒系统')
    print('=' * 60)
    server.serve_forever()