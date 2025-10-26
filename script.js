// 前端JavaScript代码 - 学习小助手（完全修复版）
class StudyAssistant {
    constructor() {
        this.API_BASE_URL = 'http://localhost:5000/api';
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.loadAssignments();
        this.loadMaterials();
        this.loadReminders();
        this.setupFileUpload();
    }

    setupEventListeners() {
        // 作业表单提交
        const assignmentForm = document.getElementById('assignment-form');
        if (assignmentForm) {
            assignmentForm.addEventListener('submit', (e) => this.handleAssignmentSubmit(e));
        }

        // AI问答
        const askBtn = document.getElementById('ask-btn');
        if (askBtn) {
            askBtn.addEventListener('click', () => this.handleAIQuestion());
        }

        // 回车键提问
        const questionInput = document.getElementById('question-input');
        if (questionInput) {
            questionInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    this.handleAIQuestion();
                }
            });
        }
    }

    setupFileUpload() {
        const fileUpload = document.getElementById('file-upload');
        const fileInput = document.createElement('input');
        fileInput.type = 'file';
        fileInput.style.display = 'none';
        fileInput.multiple = true;
        document.body.appendChild(fileInput);

        if (fileUpload) {
            fileUpload.addEventListener('click', () => {
                fileInput.click();
            });

            fileUpload.addEventListener('dragover', (e) => {
                e.preventDefault();
                fileUpload.classList.add('active');
            });

            fileUpload.addEventListener('dragleave', (e) => {
                e.preventDefault();
                fileUpload.classList.remove('active');
            });

            fileUpload.addEventListener('drop', (e) => {
                e.preventDefault();
                fileUpload.classList.remove('active');
                const files = e.dataTransfer.files;
                this.handleFileUpload(files);
            });
        }

        fileInput.addEventListener('change', (e) => {
            const files = e.target.files;
            this.handleFileUpload(files);
            fileInput.value = ''; // 重置input
        });
    }

    // 处理文件上传
    async handleFileUpload(files) {
        if (files.length === 0) return;

        for (let i = 0; i < files.length; i++) {
            const file = files[i];

            // 显示上传进度
            this.showMessage(`正在上传: ${file.name}`, 'info');

            // 模拟上传过程
            await new Promise(resolve => setTimeout(resolve, 1000));

            // 创建模拟的文件数据
            const newMaterial = {
                id: Date.now() + i,
                name: file.name,
                type: this.getFileType(file.name),
                size: this.formatFileSize(file.size),
                upload_date: new Date().toLocaleDateString()
            };

            // 添加到材料列表
            this.addMaterialToList(newMaterial);
        }

        this.showMessage(`成功上传 ${files.length} 个文件`, 'success');
    }

    // 获取文件类型
    getFileType(filename) {
        const ext = filename.split('.').pop().toLowerCase();
        if (['pdf'].includes(ext)) return 'pdf';
        if (['doc', 'docx'].includes(ext)) return 'word';
        if (['ppt', 'pptx'].includes(ext)) return 'powerpoint';
        if (['xls', 'xlsx'].includes(ext)) return 'excel';
        if (['jpg', 'jpeg', 'png', 'gif'].includes(ext)) return 'image';
        if (['zip', 'rar', '7z'].includes(ext)) return 'archive';
        if (['py', 'java', 'cpp', 'js', 'html', 'css'].includes(ext)) return 'code';
        return 'file';
    }

    // 格式化文件大小
    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    // 添加材料到列表
    addMaterialToList(material) {
        const container = document.getElementById('files-list');
        if (!container) return;

        // 移除空状态
        const emptyState = container.querySelector('.empty-state');
        if (emptyState) {
            emptyState.remove();
        }

        // 创建新的文件项
        const fileItem = document.createElement('div');
        fileItem.className = 'file-item';
        fileItem.innerHTML = `
            <div class="file-info">
                <i class="fas fa-file-${material.type}"></i>
                <div class="file-details">
                    <div class="file-name">${material.name}</div>
                    <div class="file-meta">${material.size} • ${material.upload_date}</div>
                </div>
            </div>
            <div class="file-actions">
                <button class="download-btn" onclick="studyAssistant.downloadFile(${material.id})">
                    <i class="fas fa-download"></i>
                </button>
                <button class="delete-btn" onclick="studyAssistant.deleteFile(${material.id}, this)">
                    <i class="fas fa-trash"></i>
                </button>
            </div>
        `;

        container.appendChild(fileItem);
    }

    // 删除文件
    deleteFile(fileId, button) {
        const fileItem = button.closest('.file-item');
        fileItem.style.opacity = '0.5';

        setTimeout(() => {
            fileItem.remove();
            this.showMessage('文件已删除', 'success');

            // 如果没有文件了，显示空状态
            const container = document.getElementById('files-list');
            if (container && container.children.length === 0) {
                container.innerHTML = `
                    <div class="empty-state">
                        <i class="fas fa-file"></i>
                        <p>暂无学习资料</p>
                    </div>
                `;
            }
        }, 300);
    }

    // 下载文件（模拟）
    downloadFile(fileId) {
        this.showMessage('文件下载功能将在后续版本中实现', 'info');
    }

    // 处理作业提交
    async handleAssignmentSubmit(event) {
        event.preventDefault();

        const formData = {
            title: document.getElementById('assignment-title').value,
            description: document.getElementById('assignment-desc').value,
            deadline: document.getElementById('assignment-deadline').value,
            course: document.getElementById('assignment-course').value
        };

        // 简单验证
        if (!formData.title || !formData.deadline) {
            this.showMessage('请填写作业标题和截止时间', 'error');
            return;
        }

        try {
            const button = document.getElementById('publish-btn');
            const originalText = button.innerHTML;
            button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> 发布中...';
            button.disabled = true;

            // 调用真实API
            const result = await this.callAPI('/assignments', 'POST', formData);

            this.showMessage(result.message || '作业发布成功！', 'success');
            document.getElementById('assignment-form').reset();
            this.loadAssignments();
            this.loadReminders(); // 刷新提醒列表

        } catch (error) {
            this.showMessage('发布失败: ' + error.message, 'error');
        } finally {
            const button = document.getElementById('publish-btn');
            button.innerHTML = '<i class="fas fa-paper-plane"></i> 发布作业';
            button.disabled = false;
        }
    }

    // 处理AI问答
    async handleAIQuestion() {
        const questionInput = document.getElementById('question-input');
        const answerArea = document.getElementById('answer-area');
        const question = questionInput.value.trim();

        if (!question) {
            this.showMessage('请输入问题', 'error');
            return;
        }

        try {
            // 显示加载状态
            answerArea.innerHTML = `
                <div class="loading">
                    <i class="fas fa-spinner fa-spin"></i>
                    <p>AI正在思考中...</p>
                </div>
            `;

            // 调用真实API
            const result = await this.callAPI('/ask', 'POST', { question: question });

            answerArea.innerHTML = `
                <div class="answer-message">
                    <div class="question">
                        <strong>你的问题:</strong> ${result.question}
                    </div>
                    <div class="answer">
                        <strong>AI回答:</strong> ${result.answer}
                    </div>
                </div>
            `;

            questionInput.value = ''; // 清空输入框

        } catch (error) {
            answerArea.innerHTML = `
                <div class="error-message">
                    <i class="fas fa-exclamation-triangle"></i>
                    <p>获取回答失败: ${error.message}</p>
                </div>
            `;
        }
    }

    // 加载作业列表
    async loadAssignments() {
        try {
            const result = await this.callAPI('/assignments', 'GET');
            this.displayAssignments(result.data || []);
        } catch (error) {
            console.error('加载作业失败:', error);
            this.displayAssignments([]);
        }
    }

    // 显示作业列表 - 修复版
    displayAssignments(assignments) {
        const container = document.getElementById('assignments-list');
        if (!container) return;

        if (assignments.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-clipboard-list"></i>
                    <p>暂无作业，发布第一个作业吧！</p>
                </div>
            `;
            return;
        }

        container.innerHTML = assignments.map(assignment => `
            <div class="assignment-item ${assignment.completed ? 'completed' : ''}">
                <div class="assignment-header">
                    <h4>${assignment.title}</h4>
                    <span class="course-tag">${assignment.course}</span>
                </div>
                <p class="assignment-desc">${assignment.description || '无描述'}</p>
                <div class="assignment-footer">
                    <small>截止: ${new Date(assignment.deadline).toLocaleString()}</small>
                    <button class="complete-btn" data-id="${assignment.id}" ${assignment.completed ? 'disabled' : ''}>
                        ${assignment.completed ? '<i class="fas fa-check"></i> 已完成' : '标记完成'}
                    </button>
                </div>
            </div>
        `).join('');

        // 添加完成按钮事件 - 修复版
        container.querySelectorAll('.complete-btn:not([disabled])').forEach(btn => {
            btn.addEventListener('click', async (e) => {
                const assignmentId = parseInt(e.target.getAttribute('data-id'));
                console.log('点击标记完成，作业ID:', assignmentId);
                await this.markAssignmentComplete(assignmentId, e.target);
            });
        });
    }

    // 标记作业完成 - 完全修复版
    async markAssignmentComplete(assignmentId, button) {
        try {
            console.log('开始标记作业完成，ID:', assignmentId);

            const result = await this.callAPI('/assignments/complete', 'POST', {
                assignment_id: assignmentId,
                completed: true
            });

            console.log('标记完成API响应:', result);

            if (result.success) {
                // 更新按钮状态
                button.innerHTML = '<i class="fas fa-check"></i> 已完成';
                button.disabled = true;
                button.style.background = '#28a745';

                // 更新作业项样式
                const assignmentItem = button.closest('.assignment-item');
                if (assignmentItem) {
                    assignmentItem.classList.add('completed');
                }

                this.showMessage('作业标记为已完成', 'success');

                // 重新加载数据确保同步
                setTimeout(() => {
                    this.loadAssignments();
                    this.loadReminders();
                }, 500);

            } else {
                this.showMessage('标记完成失败: ' + (result.error || '未知错误'), 'error');
                // 恢复按钮状态
                button.innerHTML = '标记完成';
                button.disabled = false;
                button.style.background = '';
            }

        } catch (error) {
            console.error('标记完成错误:', error);
            this.showMessage('标记完成失败: ' + error.message, 'error');
            // 恢复按钮状态
            button.innerHTML = '标记完成';
            button.disabled = false;
            button.style.background = '';
        }
    }

    // 加载学习资料
    async loadMaterials() {
        try {
            const result = await this.callAPI('/materials', 'GET');
            this.displayMaterials(result.data || []);
        } catch (error) {
            console.error('加载学习资料失败:', error);
            this.displayMaterials([]);
        }
    }

    // 显示学习资料
    displayMaterials(materials) {
        const container = document.getElementById('files-list');
        if (!container) return;

        if (materials.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-file"></i>
                    <p>暂无学习资料</p>
                </div>
            `;
            return;
        }

        container.innerHTML = materials.map(material => `
            <div class="file-item">
                <div class="file-info">
                    <i class="fas fa-file-${material.type === 'pdf' ? 'pdf' : material.type === 'code' ? 'code' : 'powerpoint'}"></i>
                    <div class="file-details">
                        <div class="file-name">${material.name}</div>
                        <div class="file-meta">${material.size} • ${material.upload_date}</div>
                    </div>
                </div>
                <div class="file-actions">
                    <button class="download-btn" onclick="studyAssistant.downloadFile(${material.id})">
                        <i class="fas fa-download"></i>
                    </button>
                </div>
            </div>
        `).join('');
    }

    // 加载作业提醒
    async loadReminders() {
        try {
            const result = await this.callAPI('/reminders', 'GET');
            this.displayReminders(result.data || []);
        } catch (error) {
            console.error('加载提醒失败:', error);
            this.displayReminders([]);
        }
    }

    // 显示作业提醒 - 修复版
    displayReminders(reminders) {
        const container = document.getElementById('reminders-list');
        if (!container) return;

        if (reminders.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-check-circle"></i>
                    <p>暂无即将到期的作业</p>
                </div>
            `;
            return;
        }

        container.innerHTML = reminders.map(reminder => `
            <div class="reminder-item ${reminder.urgent ? 'urgent' : ''}">
                <div class="reminder-info">
                    <h4>${reminder.title}</h4>
                    <p>${reminder.description || '无描述'}</p>
                    <small>
                        <i class="fas fa-clock"></i>
                        剩余时间: ${reminder.days_left}天
                        ${reminder.urgent ? '• <strong style="color: #dc3545;">紧急!</strong>' : ''}
                    </small>
                </div>
                <div class="reminder-actions">
                    <button class="complete-btn" data-id="${reminder.id}">
                        <i class="fas fa-check"></i>
                    </button>
                </div>
            </div>
        `).join('');

        // 为提醒中的完成按钮添加事件 - 完全修复版
        container.querySelectorAll('.complete-btn').forEach(btn => {
            btn.addEventListener('click', async (e) => {
                const button = e.target.closest('.complete-btn');
                const assignmentId = parseInt(button.getAttribute('data-id'));
                console.log('提醒区域点击标记完成，作业ID:', assignmentId);
                await this.markAssignmentComplete(assignmentId, button);
            });
        });
    }

    // 真实API调用方法
    async callAPI(endpoint, method = 'GET', data = null) {
        try {
            const options = {
                method: method,
                headers: {
                    'Content-Type': 'application/json',
                },
            };

            if (data && (method === 'POST' || method === 'PUT' || method === 'PATCH')) {
                options.body = JSON.stringify(data);
            }

            console.log(`调用API: ${method} ${this.API_BASE_URL}${endpoint}`, data);
            const response = await fetch(`${this.API_BASE_URL}${endpoint}`, options);

            if (!response.ok) {
                throw new Error(`HTTP错误! 状态: ${response.status}`);
            }

            return await response.json();
        } catch (error) {
            console.error('API调用失败:', error);

            // 如果后端连接失败，提供友好的错误信息
            if (error.message.includes('Failed to fetch')) {
                throw new Error('无法连接到后端服务器，请确保后端正在运行在 http://localhost:5000');
            }
            throw error;
        }
    }

    // 显示消息
    showMessage(message, type = 'info') {
        const styles = {
            success: { background: '#d4edda', color: '#155724', border: '1px solid #c3e6cb' },
            error: { background: '#f8d7da', color: '#721c24', border: '1px solid #f5c6cb' },
            info: { background: '#d1ecf1', color: '#0c5460', border: '1px solid #bee5eb' }
        };

        const messageDiv = document.createElement('div');
        messageDiv.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 15px 20px;
            border-radius: 8px;
            z-index: 1000;
            font-weight: 500;
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            ${Object.entries(styles[type]).map(([key, value]) => `${key}: ${value};`).join('')}
        `;
        messageDiv.textContent = message;

        document.body.appendChild(messageDiv);

        // 3秒后自动消失
        setTimeout(() => {
            if (messageDiv.parentNode) {
                messageDiv.remove();
            }
        }, 3000);
    }
}

// 初始化应用
let studyAssistant;
document.addEventListener('DOMContentLoaded', () => {
    studyAssistant = new StudyAssistant();
    console.log('完全修复版学习小助手前端已启动！');
});