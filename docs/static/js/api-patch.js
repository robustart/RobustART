/**
 * API 补丁 - 拦截并替换 API 调用为静态数据加载
 * 在 data-loader.js 之后加载
 */

(function() {
    'use strict';
    
    // 确保在 DOM 和 jQuery 都加载后再执行
    function initApiPatch() {
        // 检查依赖
        if (typeof $ === 'undefined') {
            console.error('jQuery is not loaded!');
            return;
        }
        
        if (typeof DataLoader === 'undefined') {
            console.error('DataLoader is not defined! Make sure data-loader.js is loaded before api-patch.js');
            // 延迟重试
            setTimeout(initApiPatch, 100);
            return;
        }
        
        console.log('Initializing API patch...');
        
        // 保存原始的 jQuery ajax 方法
        const originalAjax = $.ajax;
        
        // 重写 $.ajax 以拦截 API 调用
        $.ajax = function(options) {
            console.log('$.ajax called with URL:', options.url, 'Type:', options.type, 'Options:', options);
            // 如果是 API 调用，使用 DataLoader
            if (options.url) {
            // 匹配 /api/data 路径（可能带查询参数，如 /api/data?_=timestamp）
            const urlPath = options.url ? options.url.split('?')[0] : '';
            if (urlPath === '/api/data') {
                // DataTables 数据请求
                console.log('Intercepting /api/data request');
                
                // 创建一个 jQuery Deferred 对象以符合 jQuery.ajax 的接口
                const deferred = $.Deferred();
                
                // 异步加载数据
                DataLoader.getDataTableData(options.data || {}).then(function(result) {
                    console.log('Data loaded for DataTables:', result);
                    try {
                        // 确保结果格式正确
                        if (!result || typeof result !== 'object') {
                            throw new Error('Invalid data format returned');
                        }
                        // 调用 success 回调 - DataTables 期望的格式
                        if (options.success) {
                            // DataTables 的 success 回调只接收一个参数（数据）
                            options.success(result);
                        }
                        // 解析 Promise
                        deferred.resolve(result, 'success', {
                            status: 200,
                            statusText: 'OK'
                        });
                    } catch(e) {
                        console.error('Error in success callback:', e);
                        console.error('Stack:', e.stack);
                        // 调用 error 回调
                        if (options.error) {
                            options.error(null, 'parsererror', e.message);
                        }
                        deferred.reject(null, 'parsererror', e.message);
                    }
                }).catch(function(error) {
                    console.error('Error loading table data:', error);
                    console.error('Stack:', error.stack);
                    try {
                        if (options.error) {
                            // DataTables error 回调格式: function(xhr, error, thrown)
                            options.error(null, 'error', error.message || 'Failed to load data');
                        }
                        deferred.reject(null, 'error', error.message || 'Failed to load data');
                    } catch(e) {
                        console.error('Error in error callback:', e);
                        // 如果 error 回调也失败，至少返回空数据以避免一直 loading
                        if (options.success) {
                            try {
                                const emptyResult = {data: [], recordsTotal: 0, recordsFiltered: 0, draw: 1};
                                options.success(emptyResult);
                                deferred.resolve(emptyResult, 'success', {status: 200});
                            } catch(e2) {
                                console.error('Failed to call success with empty data:', e2);
                            }
                        }
                    }
                });
                
                // 返回 Promise 对象（jQuery Deferred 也是 Promise）
                return deferred.promise();
            } else if (urlPath === '/api/select_data') {
                // 筛选数据请求
                let filters = {};
                if (options.data) {
                    try {
                        filters = typeof options.data === 'string' 
                            ? JSON.parse(options.data) 
                            : options.data;
                    } catch(e) {
                        console.error('Failed to parse filter data:', e);
                    }
                }
                console.log('Filtering data with:', filters);
                // 创建 jQuery Deferred 对象
                const deferred = $.Deferred();
                
                DataLoader.getFilteredData(filters).then(function(result) {
                    console.log('Filtered data result:', result);
                    try {
                        if (options.success) {
                            options.success(result, 'success', null);
                        }
                        deferred.resolve(result, 'success', null);
                    } catch(e) {
                        console.error('Error in success callback:', e);
                        console.error('Stack:', e.stack);
                        if (options.error) {
                            options.error(null, 'error', e.message);
                        }
                        deferred.reject(null, 'error', e.message);
                    }
                }).catch(function(error) {
                    console.error('Error loading filtered data:', error);
                    console.error('Stack:', error.stack);
                    try {
                        if (options.error) {
                            options.error(null, 'error', error.message || 'Failed to load filtered data');
                        }
                        deferred.reject(null, 'error', error.message || 'Failed to load filtered data');
                    } catch(e) {
                        console.error('Error in error callback:', e);
                        // 返回空数据以避免表格一直 loading
                        if (options.success) {
                            try {
                                const defaultKeys = ['Architecture', 'Weight', 'Params', 'Conv_Params', 'Flops', 'Clean_Acc'];
                                const emptyRow = {};
                                defaultKeys.forEach(key => emptyRow[key] = null);
                                const emptyResult = {data: [emptyRow], recordsTotal: 0, recordsFiltered: 0, draw: 1};
                                options.success(emptyResult);
                                deferred.resolve(emptyResult);
                            } catch(e2) {
                                console.error('Failed to return empty data:', e2);
                            }
                        }
                    }
                });
                
                return deferred.promise();
            } else if (options.url === '/api/sendmail') {
                // 发送邮件 - 使用 mailto 链接
                let mailData = {};
                if (options.data) {
                    try {
                        mailData = typeof options.data === 'string' 
                            ? JSON.parse(options.data) 
                            : options.data;
                    } catch(e) {
                        console.error('Failed to parse mail data:', e);
                    }
                }
                const subject = encodeURIComponent(mailData.subject || '');
                const body = encodeURIComponent(
                    `From: ${mailData.sender || ''}\n\n${mailData.message || ''}`
                );
                window.location.href = `mailto:robustart.contact@gmail.com?subject=${subject}&body=${body}`;
                
                // 返回成功响应
                const deferred = $.Deferred();
                setTimeout(function() {
                    if (options.success) {
                        options.success({info: 'Email client opened. Please send the email manually.'});
                    }
                    deferred.resolve({info: 'Email client opened'});
                }, 100);
                return deferred.promise();
            } else if (options.url === '/api/getinfo/') {
                // 获取信息 - 返回静态数据
                const deferred = $.Deferred();
                const info = options.data && JSON.parse(options.data);
                if (info && info.querry === 'NAME') {
                    deferred.resolve({NAME: "Jiakai Wang"});
                } else if (info && info.querry === 'TIME') {
                    deferred.resolve({TIME: "0831"});
                } else {
                    deferred.reject({error: 'Invalid query'});
                }
                if (options.success) {
                    deferred.done(options.success);
                }
                return deferred.promise();
            }
        }
        
            // 其他请求使用原始 ajax 方法
            return originalAjax.apply(this, arguments);
        };
        
        console.log('API patch initialized - API calls will be intercepted');
    }
    
    // 等待脚本加载完成后再初始化
    // 使用 setTimeout 确保 data-loader.js 已经执行
    setTimeout(function() {
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', initApiPatch);
        } else {
            // DOM 已经加载完成，立即初始化
            initApiPatch();
        }
    }, 0);
})();

