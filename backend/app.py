import os
import json
from datetime import datetime, timedelta
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 创建Flask应用
app = Flask(__name__)
CORS(app)  # 启用跨域支持

# 开发配置
app.config['DEBUG'] = True

# 简单的内存数据库（生产环境应该用真实数据库）
assignments_db = []
questions_db = []
materials_db = []


@app.route('/')
def home():
    """首页路由"""
    return jsonify({
        'message': '学习小助手后端服务',
        'status': '运行中',
        'timestamp': datetime.now().isoformat(),
        'endpoints': {
            '获取作业': 'GET /api/assignments',
            '发布作业': 'POST /api/assignments',
            'AI问答': 'POST /api/ask',
            '上传文件': 'POST /api/upload'
        }
    })


@app.route('/api/assignments', methods=['GET'])
def get_assignments():
    """获取所有作业"""
    return jsonify({
        'success': True,
        'data': assignments_db,
        'count': len(assignments_db)
    })


@app.route('/api/assignments', methods=['POST'])
def create_assignment():
    """创建新作业"""
    try:
        data = request.json

        # 验证必要字段
        if not data.get('title') or not data.get('deadline'):
            return jsonify({
                'success': False,
                'error': '作业标题和截止时间不能为空'
            }), 400

        new_assignment = {
            'id': len(assignments_db) + 1,
            'title': data.get('title'),
            'description': data.get('description', ''),
            'deadline': data.get('deadline'),
            'course': data.get('course', '其他'),
            'created_at': datetime.now().isoformat(),
            'completed': False
        }

        assignments_db.append(new_assignment)

        return jsonify({
            'success': True,
            'message': '作业发布成功',
            'data': new_assignment
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500


@app.route('/api/ask', methods=['POST'])
def ai_ask():
    """AI问答接口"""
    try:
        data = request.json
        question = data.get('question', '').strip()

        if not question:
            return jsonify({
                'success': False,
                'error': '问题不能为空'
            }), 400

        # 记录问题
        question_record = {
            'id': len(questions_db) + 1,
            'question': question,
            'timestamp': datetime.now().isoformat()
        }
        questions_db.append(question_record)

        # 智能回答逻辑
        answer = generate_ai_answer(question)

        return jsonify({
            'success': True,
            'question': question,
            'answer': answer,
            'timestamp': datetime.now().isoformat()
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'AI服务暂时不可用: {str(e)}'
        }), 500


def generate_ai_answer(question):
    """生成AI回答（模拟版本）"""
    question_lower = question.lower()

    # 知识库回答
    knowledge_base = {
        '机器学习': {
            'answer': '机器学习是人工智能的一个分支，它使计算机能够在没有明确编程的情况下学习和改进。主要分为监督学习、无监督学习和强化学习三大类。',
            'details': '监督学习使用标记数据训练模型，无监督学习发现数据中的模式，强化学习通过试错学习最优策略。'
        },
        '深度学习': {
            'answer': '深度学习是机器学习的一个子领域，使用多层神经网络（深度神经网络）来学习和表示数据。',
            'details': '深度学习在图像识别、自然语言处理、语音识别等领域表现出色，常用的框架有TensorFlow和PyTorch。'
        },
        'python': {
            'answer': 'Python是一种高级编程语言，以简洁易读的语法著称。在人工智能、数据科学、Web开发等领域广泛应用。',
            'details': 'Python拥有丰富的库生态系统，如NumPy、Pandas用于数据处理，TensorFlow、PyTorch用于深度学习。'
        },
        '神经网络': {
            'answer': '神经网络是受人脑启发的计算模型，由相互连接的神经元组成，能够从数据中学习复杂的模式和关系。',
            'details': '神经网络包括输入层、隐藏层和输出层，通过前向传播和反向传播算法进行训练。'
        },
        '人工智能': {
            'answer': '人工智能是计算机科学的一个分支，致力于创建能够执行通常需要人类智能的任务的机器和系统。',
            'details': 'AI包括机器学习、自然语言处理、计算机视觉、机器人技术等多个子领域。'
        }
    }

    # 查找匹配的主题
    for topic, info in knowledge_base.items():
        if topic.lower() in question_lower:
            return f"{info['answer']}\n\n补充信息：{info['details']}"

    # 学习建议回答
    learning_keywords = ['学习', '怎么学', '如何学习', '学习方法']
    if any(keyword in question_lower for keyword in learning_keywords):
        return """我建议的学习方法：

1. **制定学习计划**：设定明确的目标和时间表
2. **理论与实践结合**：不仅要理解概念，还要动手实践
3. **循序渐进**：从基础开始，逐步深入复杂主题
4. **主动学习**：多提问、多讨论、多总结
5. **定期复习**：巩固已学知识，避免遗忘

记住：持续学习比短期突击更重要！"""

    # 作业相关回答
    if '作业' in question_lower or 'assignment' in question_lower:
        return """关于作业管理的建议：

• 尽早开始，避免最后时刻匆忙完成
• 将大作业分解为小任务，逐个完成
• 遇到困难时及时向老师或同学求助
• 提交前仔细检查，确保符合要求
• 利用学习小助手的提醒功能，不错过截止日期"""

    # 默认回答
    return f"""关于"{question}"，这是一个很好的问题！

虽然我现在还不能提供特别详细的专业回答，但我可以建议您：

1. 查阅相关教材和学术资料
2. 在学术数据库（如知网、Google Scholar）搜索相关论文
3. 向专业老师或同学请教
4. 参加相关的在线课程或讲座

随着学习小助手的不断完善，我将能够为您提供更精准、专业的解答。"""


@app.route('/api/upload', methods=['POST'])
def upload_file():
    """文件上传接口（模拟）"""
    try:
        data = request.json
        filename = data.get('filename', '未知文件')
        file_type = data.get('type', 'document')

        new_material = {
            'id': len(materials_db) + 1,
            'filename': filename,
            'type': file_type,
            'uploaded_at': datetime.now().isoformat(),
            'size': '1.2MB',  # 模拟文件大小
            'url': f'/materials/{len(materials_db) + 1}'
        }

        materials_db.append(new_material)

        return jsonify({
            'success': True,
            'message': '文件上传成功',
            'data': new_material
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'文件上传失败: {str(e)}'
        }), 500


@app.route('/api/materials', methods=['GET'])
def get_materials():
    """获取学习资料列表"""
    return jsonify({
        'success': True,
        'data': materials_db,
        'count': len(materials_db)
    })


@app.route('/api/reminders', methods=['GET'])
def get_reminders():
    """获取作业提醒"""
    now = datetime.now()
    upcoming_assignments = []

    for assignment in assignments_db:
        deadline = datetime.fromisoformat(assignment['deadline'])
        time_left = deadline - now

        if time_left < timedelta(days=7) and not assignment['completed']:
            upcoming_assignments.append({
                **assignment,
                'days_left': time_left.days,
                'hours_left': int(time_left.seconds / 3600),
                'urgent': time_left < timedelta(days=1)
            })

    return jsonify({
        'success': True,
        'data': upcoming_assignments,
        'count': len(upcoming_assignments)
    })


if __name__ == '__main__':
    print('=' * 50)
    print('学习小助手后端服务启动中...')
    print('服务地址: http://localhost:5000')
    print('API文档: http://localhost:5000/')
    print('=' * 50)

    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )
