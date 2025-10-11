/**
 * CO2技术可视化系统 - 前端应用
 * 支持技术列表展示、统计图表、溯源功能
 */

// 全局变量
let currentTechnologies = [];
let currentTechDetail = null;
let categoryChart = null;
let trlChart = null;
let sourceChart = null;

// API配置
const API_BASE = 'http://localhost:8088/api';

// 颜色映射
const categoryColors = {
    'CO2化学转化': '#1890ff',
    '电催化还原': '#52c41a',
    '催化加氢': '#faad14',
    '光催化转化': '#722ed1',
    '生物转化': '#13c2c2',
    '热催化转化': '#fa541c',
    '化学链': '#eb2f96',
    '矿化固定': '#2f54eb',
    '化学吸收': '#87d068',
    '等离子体转化': '#f50'
};

/**
 * 页面初始化
 */
document.addEventListener('DOMContentLoaded', function() {
    console.log('CO2技术可视化系统启动...');

    // 初始化图表
    initCharts();

    // 加载数据
    loadStatistics();
    loadTechnologies();
    loadCategories();

    // 绑定搜索事件
    document.getElementById('searchInput')?.addEventListener('keyup', function(e) {
        if (e.key === 'Enter') {
            searchTechnologies();
        }
    });
});

/**
 * 初始化图表
 */
function initCharts() {
    // 分类分布图
    const categoryChartDom = document.getElementById('categoryChart');
    if (categoryChartDom) {
        categoryChart = echarts.init(categoryChartDom);
    }

    // TRL分布图
    const trlChartDom = document.getElementById('trlChart');
    if (trlChartDom) {
        trlChart = echarts.init(trlChartDom);
    }

    // 源文件分布图
    const sourceChartDom = document.getElementById('sourceChart');
    if (sourceChartDom) {
        sourceChart = echarts.init(sourceChartDom);
    }

    // 响应式调整
    window.addEventListener('resize', function() {
        categoryChart?.resize();
        trlChart?.resize();
        sourceChart?.resize();
    });
}

/**
 * 加载统计数据
 */
async function loadStatistics() {
    try {
        const response = await axios.get(`${API_BASE}/statistics`);
        const stats = response.data;

        // 更新统计卡片
        updateStatCards(stats);

        // 更新图表
        updateCategoryChart(stats.category_distribution);
        updateTrlChart(stats.trl_distribution);
        updateSourceChart(stats.source_distribution);

    } catch (error) {
        console.error('加载统计数据失败:', error);
        showAlert('danger', '加载统计数据失败');
    }
}

/**
 * 更新统计卡片
 */
function updateStatCards(stats) {
    const totalElem = document.getElementById('stat-total');
    const sourcesElem = document.getElementById('stat-sources');
    const categoriesElem = document.getElementById('stat-categories');

    if (totalElem) totalElem.textContent = stats.total_technologies;
    if (sourcesElem) sourcesElem.textContent = stats.total_sources;
    if (categoriesElem) categoriesElem.textContent = stats.total_categories;
}

/**
 * 更新分类分布图
 */
function updateCategoryChart(distribution) {
    if (!categoryChart) return;

    const data = Object.entries(distribution).map(([name, value]) => ({
        name,
        value,
        itemStyle: {
            color: categoryColors[name] || '#999'
        }
    }));

    const option = {
        tooltip: {
            trigger: 'item',
            formatter: '{a} <br/>{b}: {c} ({d}%)'
        },
        legend: {
            type: 'scroll',
            orient: 'vertical',
            right: 10,
            top: 20,
            bottom: 20
        },
        series: [{
            name: '技术分类',
            type: 'pie',
            radius: ['40%', '70%'],
            avoidLabelOverlap: false,
            itemStyle: {
                borderRadius: 10,
                borderColor: '#fff',
                borderWidth: 2
            },
            label: {
                show: false,
                position: 'center'
            },
            emphasis: {
                label: {
                    show: true,
                    fontSize: 20,
                    fontWeight: 'bold'
                }
            },
            labelLine: {
                show: false
            },
            data: data
        }]
    };

    categoryChart.setOption(option);
}

/**
 * 更新TRL分布图
 */
function updateTrlChart(distribution) {
    if (!trlChart) return;

    // 按TRL等级分组
    const groupedData = {
        '基础研究 (1-3)': 0,
        '技术开发 (4-6)': 0,
        '示范应用 (7-9)': 0
    };

    Object.entries(distribution).forEach(([trl, count]) => {
        const level = parseInt(trl);
        if (level >= 1 && level <= 3) {
            groupedData['基础研究 (1-3)'] += count;
        } else if (level >= 4 && level <= 6) {
            groupedData['技术开发 (4-6)'] += count;
        } else if (level >= 7 && level <= 9) {
            groupedData['示范应用 (7-9)'] += count;
        }
    });

    const option = {
        tooltip: {
            trigger: 'axis',
            axisPointer: {
                type: 'shadow'
            }
        },
        grid: {
            left: '3%',
            right: '4%',
            bottom: '3%',
            containLabel: true
        },
        xAxis: {
            type: 'category',
            data: Object.keys(groupedData),
            axisLabel: {
                interval: 0,
                rotate: 30
            }
        },
        yAxis: {
            type: 'value',
            name: '技术数量'
        },
        series: [{
            name: 'TRL分布',
            type: 'bar',
            data: Object.values(groupedData),
            itemStyle: {
                color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                    { offset: 0, color: '#83bff6' },
                    { offset: 0.5, color: '#188df0' },
                    { offset: 1, color: '#188df0' }
                ])
            },
            emphasis: {
                itemStyle: {
                    color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                        { offset: 0, color: '#2378f7' },
                        { offset: 0.7, color: '#2378f7' },
                        { offset: 1, color: '#83bff6' }
                    ])
                }
            }
        }]
    };

    trlChart.setOption(option);
}

/**
 * 更新源文件分布图
 */
function updateSourceChart(distribution) {
    if (!sourceChart) return;

    const data = Object.entries(distribution).slice(0, 5).reverse();

    const option = {
        tooltip: {
            trigger: 'axis',
            axisPointer: {
                type: 'shadow'
            }
        },
        grid: {
            left: '3%',
            right: '4%',
            bottom: '3%',
            containLabel: true
        },
        xAxis: {
            type: 'value',
            name: '技术数'
        },
        yAxis: {
            type: 'category',
            data: data.map(([name]) => name.replace('.pdf', '')),
            axisLabel: {
                width: 80,
                overflow: 'truncate'
            }
        },
        series: [{
            name: '贡献度',
            type: 'bar',
            data: data.map(([, value]) => value),
            itemStyle: {
                color: '#52c41a'
            }
        }]
    };

    sourceChart.setOption(option);
}

/**
 * 加载技术列表
 */
async function loadTechnologies(params = {}) {
    try {
        const response = await axios.get(`${API_BASE}/technologies`, { params });
        currentTechnologies = response.data;

        renderTechTable(currentTechnologies);

    } catch (error) {
        console.error('加载技术列表失败:', error);
        showAlert('danger', '加载技术列表失败');
    }
}

/**
 * 渲染技术表格
 */
function renderTechTable(technologies) {
    const tbody = document.getElementById('techTableBody');
    if (!tbody) return;

    tbody.innerHTML = '';

    if (technologies.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="5" class="text-center text-muted">暂无数据</td>
            </tr>
        `;
        return;
    }

    technologies.forEach((tech, index) => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${tech.id}</td>
            <td>
                <div class="text-truncate" style="max-width: 200px;" title="${tech.name}">
                    ${tech.name}
                </div>
            </td>
            <td>
                <span class="badge" style="background-color: ${categoryColors[tech.category] || '#999'}">
                    ${tech.category}
                </span>
            </td>
            <td>
                ${tech.trl ? `<span class="badge bg-info">TRL ${tech.trl}</span>` : '-'}
            </td>
            <td>
                <button class="btn btn-sm btn-outline-primary" onclick="showTechDetail(${tech.id})">
                    <i class="bi bi-eye"></i> 详情
                </button>
            </td>
        `;
        tbody.appendChild(row);
    });
}

/**
 * 加载分类列表
 */
async function loadCategories() {
    try {
        const response = await axios.get(`${API_BASE}/categories`);
        const categories = response.data;

        const select = document.getElementById('categoryFilter');
        if (select) {
            select.innerHTML = '<option value="">所有分类</option>';
            categories.forEach(cat => {
                const option = document.createElement('option');
                option.value = cat.name;
                option.textContent = `${cat.name} (${cat.count})`;
                select.appendChild(option);
            });
        }

    } catch (error) {
        console.error('加载分类列表失败:', error);
    }
}

/**
 * 搜索技术
 */
function searchTechnologies() {
    const searchInput = document.getElementById('searchInput');
    const categoryFilter = document.getElementById('categoryFilter');
    const trlFilter = document.getElementById('trlFilter');

    const params = {};

    if (searchInput?.value) {
        params.search = searchInput.value;
    }

    if (categoryFilter?.value) {
        params.category = categoryFilter.value;
    }

    if (trlFilter?.value) {
        params.trl = parseInt(trlFilter.value);
    }

    loadTechnologies(params);
}

/**
 * 显示技术详情
 */
async function showTechDetail(techId) {
    try {
        const response = await axios.get(`${API_BASE}/technologies/${techId}`);
        currentTechDetail = response.data;

        // 填充详情模态框
        populateTechDetailModal(currentTechDetail);

        // 显示模态框
        const modal = new bootstrap.Modal(document.getElementById('techDetailModal'));
        modal.show();

    } catch (error) {
        console.error('加载技术详情失败:', error);
        showAlert('danger', '加载技术详情失败');
    }
}

/**
 * 填充技术详情模态框
 */
function populateTechDetailModal(tech) {
    // 设置标题
    const modalTitle = document.getElementById('modalTitle');
    if (modalTitle) modalTitle.textContent = tech.name || '技术详情';

    // 基本信息
    setElementText('detail-name', tech.name);
    setElementText('detail-category', tech.category);
    setElementText('detail-equation', tech.chemical_equation);
    setElementText('detail-description', tech.description);

    // 技术参数
    setElementText('detail-trl', tech.trl ? `TRL ${tech.trl}` : '未知');
    setElementText('detail-temperature', tech.reaction_temperature || '未知');
    setElementText('detail-catalyst', tech.catalyst || '未知');

    // 应用信息
    setElementText('detail-scenario', tech.application_scenario || '未知');
    setElementText('detail-status', tech.research_status || '未知');
    setElementText('detail-challenges', tech.technical_challenges || '未知');

    // 溯源信息
    setElementText('detail-source', tech.source_file || '未知');
    setElementText('detail-extraction-date', formatDate(tech.extraction_date));

    // PDF链接
    const pdfLink = document.getElementById('pdf-link');
    if (pdfLink && tech.source_file) {
        pdfLink.href = `/api/papers/${tech.source_file}`;
        pdfLink.style.display = 'inline';
    } else if (pdfLink) {
        pdfLink.style.display = 'none';
    }

    // 置信度
    const confidenceBar = document.getElementById('confidence-bar');
    if (confidenceBar) {
        const confidence = tech.confidence_score || 0.95;
        const percentage = Math.round(confidence * 100);
        confidenceBar.style.width = `${percentage}%`;
        confidenceBar.textContent = `${percentage}%`;
    }
}

/**
 * 显示字段溯源
 */
async function showFieldSource(fieldName) {
    if (!currentTechDetail) return;

    try {
        const response = await axios.get(
            `${API_BASE}/traceability/${currentTechDetail.id}/field/${fieldName}`
        );
        const traceability = response.data;

        // 填充溯源模态框
        populateFieldSourceModal(fieldName, traceability);

        // 关闭详情模态框
        bootstrap.Modal.getInstance(document.getElementById('techDetailModal'))?.hide();

        // 显示溯源模态框
        const modal = new bootstrap.Modal(document.getElementById('fieldSourceModal'));
        modal.show();

    } catch (error) {
        console.error('加载字段溯源失败:', error);
        showAlert('danger', '加载字段溯源失败');
    }
}

/**
 * 填充字段溯源模态框
 */
function populateFieldSourceModal(fieldName, traceability) {
    // 字段名称映射
    const fieldNameMap = {
        'name': '技术名称',
        'category': '技术分类',
        'chemical_equation': '化学方程式',
        'trl': 'TRL等级',
        'application_scenario': '应用场景'
    };

    setElementText('source-field-name', fieldNameMap[fieldName] || fieldName);
    setElementText('source-field-value', traceability.value || '未知');
    setElementText('source-file', traceability.source?.file || '未知');
    setElementText('source-extraction-time', formatDate(traceability.source?.extracted_at));

    // 置信度
    const confidenceBar = document.getElementById('source-confidence');
    if (confidenceBar) {
        const confidence = traceability.source?.confidence || 0.95;
        const percentage = Math.round(confidence * 100);
        confidenceBar.style.width = `${percentage}%`;
        confidenceBar.textContent = `${percentage}%`;
    }
}

/**
 * 导出数据
 */
async function exportData() {
    try {
        const response = await axios.get(`${API_BASE}/export`, {
            params: { format: 'json' },
            responseType: 'blob'
        });

        // 创建下载链接
        const url = window.URL.createObjectURL(new Blob([JSON.stringify(response.data, null, 2)]));
        const link = document.createElement('a');
        link.href = url;
        link.setAttribute('download', `co2_technologies_${new Date().getTime()}.json`);
        document.body.appendChild(link);
        link.click();
        link.remove();

        showAlert('success', '数据导出成功');

    } catch (error) {
        console.error('导出数据失败:', error);
        showAlert('danger', '导出数据失败');
    }
}

/**
 * 工具函数：设置元素文本
 */
function setElementText(id, text) {
    const element = document.getElementById(id);
    if (element) {
        element.textContent = text || '-';
    }
}

/**
 * 工具函数：格式化日期
 */
function formatDate(dateString) {
    if (!dateString) return '未知';

    const date = new Date(dateString);
    if (isNaN(date.getTime())) return dateString;

    return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
    });
}

/**
 * 显示提示信息
 */
function showAlert(type, message) {
    // 创建提示框
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed top-0 start-50 translate-middle-x mt-3`;
    alertDiv.style.zIndex = '9999';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;

    document.body.appendChild(alertDiv);

    // 自动关闭
    setTimeout(() => {
        alertDiv.remove();
    }, 3000);
}

// 导出全局函数
window.showTechDetail = showTechDetail;
window.showFieldSource = showFieldSource;
window.searchTechnologies = searchTechnologies;
window.exportData = exportData;