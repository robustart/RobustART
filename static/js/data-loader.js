/**
 * 静态数据加载器 - 用于 GitHub Pages
 * 替代原来的 API 调用
 */

// 全局数据缓存
let cachedData = null;

/**
 * 获取 base URL（自动检测）
 */
function getBaseUrl() {
    const pathname = window.location.pathname;
    // 如果路径是 /Robust-ART/xxx.html，base URL 是 /Robust-ART
    // 如果路径是 /xxx.html，base URL 是 ''
    if (pathname.startsWith('/Robust-ART')) {
        return '/Robust-ART';
    }
    return '';
}

/**
 * 加载数据文件
 */
async function loadData() {
    if (cachedData) {
        return cachedData;
    }
    
    try {
        const baseUrl = getBaseUrl();
        // 尝试多个可能的路径
        const possiblePaths = [
            `${baseUrl}/data.json`,
            '/data.json',
            './data.json',
            '../data.json'
        ];
        let lastError = null;
        
        for (const path of possiblePaths) {
            try {
                console.log('Trying to load data from:', path);
                const response = await fetch(path);
                if (response.ok) {
                    cachedData = await response.json();
                    console.log('Data loaded successfully, records:', cachedData.length);
                    return cachedData;
                } else {
                    console.warn('Failed to load from', path, 'Status:', response.status);
                }
            } catch (e) {
                console.warn('Error loading from', path, ':', e);
                lastError = e;
            }
        }
        
        throw lastError || new Error('Failed to load data from any path');
    } catch (error) {
        console.error('Error loading data:', error);
        return [];
    }
}

/**
 * 模拟 DataTables 的 AJAX 数据源
 * 返回格式: { data: [...], recordsTotal: number, recordsFiltered: number, draw: number }
 */
async function getDataTableData(params) {
    console.log('getDataTableData called with params:', params);
    const allData = await loadData();
    
    if (!allData || allData.length === 0) {
        console.warn('No data available for DataTables');
        return {
            data: [],
            recordsTotal: 0,
            recordsFiltered: 0,
            draw: 1
        };
    }
    
    // 解析 DataTables 参数
    const search = params.search?.value || '';
    const start = parseInt(params.start) || 0;
    // 如果 length 是 -1，表示显示所有数据
    const requestedLength = parseInt(params.length);
    const length = (requestedLength === -1) ? allData.length : (requestedLength || 10);
    const draw = parseInt(params.draw) || 1;
    
    // 默认显示的字段（匹配初始表格配置）
    const defaultKeys = ['Architecture', 'Weight', 'Params', 'Conv_Params', 'Flops', 'Clean_Acc'];
    
    // 根据当前页面路径判断需要返回哪些列
    // results.html (results) -> FGSM 列
    // results1.html (results1) -> ImageNet A/O/P/C 列
    // results2.html (results2) -> ImageNet S 列
    let initialKeys = [];
    const currentPath = window.location.pathname;
    
    if (currentPath.includes('results1') || currentPath.endsWith('/results1')) {
        // Natural noises 页面
        initialKeys = ['ImageNet_A_acu', 'ImageNet_O_aupr', 'ImageNet_P_nmfp', 'ImageNet_C_mce'];
    } else if (currentPath.includes('results2') || currentPath.endsWith('/results2')) {
        // System noises 页面
        initialKeys = ['ImageNet_S_nstd'];
    } else {
        // 默认：Adversarial noises 页面 (results.html)
        initialKeys = ['FGSM_8', 'FGSM_2', 'FGSM_0_5'];
    }
    
    const commonKeys = initialKeys;
    
    // 过滤数据
    let filtered = allData;
    
    // 搜索过滤
    if (search) {
        filtered = filtered.filter(item => {
            const arch = (item.Architecture || '').toString().toLowerCase();
            const weight = (item.Weight || '').toString().toLowerCase();
            return arch.includes(search.toLowerCase()) || weight.includes(search.toLowerCase());
        });
    }
    
    // 排序（简化版，只支持单列排序）
    if (params.order && params.order.length > 0) {
        const order = params.order[0];
        const colIndex = order.column;
        const colName = params.columns[colIndex]?.data || 'Architecture';
        const dir = order.dir === 'desc' ? -1 : 1;
        
        filtered.sort((a, b) => {
            const aVal = a[colName] || '';
            const bVal = b[colName] || '';
            if (typeof aVal === 'number' && typeof bVal === 'number') {
                return (aVal - bVal) * dir;
            }
            return String(aVal).localeCompare(String(bVal)) * dir;
        });
    }
    
    const recordsFiltered = filtered.length;
    const recordsTotal = allData.length;
    
    // 分页
    const paginated = filtered.slice(start, start + length);
    
    // 格式化数据（只返回需要的字段）
    const formattedData = paginated.map(item => {
        const result = {};
        const keys = defaultKeys.concat(commonKeys);
        keys.forEach(key => {
            let value = item[key];
            if (typeof value === 'number') {
                value = Math.round(value * 1000) / 1000; // 保留3位小数
            }
            result[key] = value;
        });
        return result;
    });
    
    return {
        data: formattedData,
        recordsTotal: recordsTotal,
        recordsFiltered: recordsFiltered,
        draw: draw
    };
}

/**
 * 根据筛选条件获取数据
 */
async function getFilteredData(filters) {
    console.log('getFilteredData called with filters:', filters);
    const allData = await loadData();
    console.log('Loaded data, count:', allData.length);
    
    if (!allData || allData.length === 0) {
        console.warn('No data loaded!');
        return {
            data: [],
            recordsTotal: 0,
            recordsFiltered: 0,
            draw: 1
        };
    }
    
    let filtered = allData;
    
    // 架构筛选
    if (filters.arch && filters.arch.length > 0) {
        filtered = filtered.filter(item => {
            return filters.arch.includes(item.Architecture);
        });
    }
    
    // 训练技术筛选
    if (filters.weight && filters.weight.length > 0) {
        filtered = filtered.filter(item => {
            const weight = item.Weight || '';
            return filters.weight.some(w => weight.includes(w));
        });
    }
    
    // 确定显示的列
    const defaultKeys = ['Architecture', 'Weight', 'Params', 'Conv_Params', 'Flops', 'Clean_Acc'];
    let showingKeys = [...defaultKeys];
    
    if (filters.noise && filters.noise.length > 0) {
        // 根据 noise 筛选添加对应的列
        // 从所有数据中收集所有可能的字段，而不仅仅是第一条
        const allPossibleKeys = new Set();
        allData.forEach(item => {
            Object.keys(item).forEach(key => {
                filters.noise.forEach(noise => {
                    if (key.startsWith(noise)) {
                        allPossibleKeys.add(key);
                    }
                });
            });
        });
        // 将收集到的键添加到 showingKeys
        allPossibleKeys.forEach(key => {
            if (!showingKeys.includes(key)) {
                showingKeys.push(key);
            }
        });
    } else {
        // 默认显示常用列
        showingKeys = showingKeys.concat(['FGSM_8', 'ImageNet_A_acu', 'ImageNet_O_aupr', 'ImageNet_P_nmfp', 'ImageNet_C_mce', 'ImageNet_S_nstd']);
    }
    
    // 格式化数据
    const formattedData = filtered.map(item => {
        const result = {};
        showingKeys.forEach(key => {
            let value = item[key];
            // 如果值为 undefined，设置为 null（DataTables 更喜欢 null）
            if (value === undefined) {
                value = null;
            } else if (typeof value === 'number') {
                value = Math.round(value * 1000) / 1000; // 保留3位小数
            }
            result[key] = value;
        });
        return result;
    });
    
    // 如果数据为空，至少返回一个包含所有列的空对象，避免前端访问 data[0] 时报错
    if (formattedData.length === 0 && showingKeys.length > 0) {
        const emptyRow = {};
        showingKeys.forEach(key => {
            emptyRow[key] = null;
        });
        formattedData.push(emptyRow);
    }
    
    // 确保返回的数据格式正确
    return {
        data: formattedData,
        recordsTotal: allData.length,
        recordsFiltered: filtered.length,
        draw: 1  // DataTables 可能需要 draw 参数
    };
}

// 导出函数供全局使用
window.DataLoader = {
    loadData,
    getDataTableData,
    getFilteredData
};

