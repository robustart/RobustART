# 调试指南

如果下拉框和表格一直显示 loading，请按以下步骤排查：

## 1. 检查浏览器控制台

1. 打开浏览器开发者工具（F12）
2. 切换到 Console 标签
3. 刷新页面
4. 查看是否有以下日志：
   - "API patch loaded - API calls will be intercepted"
   - "Trying to load data from: /data.json"
   - "Data loaded successfully, records: XXX"

## 2. 检查网络请求

1. 在开发者工具中切换到 Network 标签
2. 刷新页面
3. 查找 `data.json` 的请求
4. 检查状态码：
   - 200: 成功
   - 404: 文件不存在
   - 其他: 网络错误

## 3. 检查脚本加载

在 Console 中运行：
```javascript
// 检查 DataLoader 是否加载
console.log('DataLoader:', typeof DataLoader);

// 检查 jQuery 是否加载
console.log('jQuery:', typeof $);

// 检查数据是否加载
DataLoader.loadData().then(data => {
    console.log('Data loaded:', data.length, 'records');
});
```

## 4. 手动测试 API 拦截

在 Console 中运行：
```javascript
$.ajax({
    url: '/api/select_data',
    type: 'POST',
    contentType: 'application/json',
    data: JSON.stringify({arch: null, weight: null, noise: ['FGSM']}),
    success: function(data) {
        console.log('Success:', data);
    },
    error: function(xhr, status, error) {
        console.error('Error:', status, error);
    }
});
```

## 5. 常见问题

### 问题 1: data.json 404 错误
**解决**: 确保 `docs/data.json` 文件存在
```bash
ls -la docs/data.json
```

### 问题 2: DataLoader 未定义
**解决**: 检查脚本加载顺序，确保 `data-loader.js` 在 `api-patch.js` 之前加载

### 问题 3: CORS 错误
**解决**: 使用本地服务器测试，不要直接用浏览器打开文件

### 问题 4: Promise 未处理
**解决**: 检查浏览器是否支持 async/await，或使用较新的浏览器

## 6. 快速修复

如果以上都不行，尝试：

1. 清除浏览器缓存
2. 硬刷新页面（Ctrl+Shift+R 或 Cmd+Shift+R）
3. 检查浏览器控制台的具体错误信息
4. 尝试不同的浏览器

