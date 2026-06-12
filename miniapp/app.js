App({
  globalData: {
    // API 基础地址（本地开发用 127.0.0.1，局域网手机测试用 10.253.182.32）
    API_BASE: 'http://127.0.0.1:8080',
    
    // 用户位置信息
    userInfo: null,
    
    // 识别历史记录
    history: []
  },

  onLaunch() {
    console.log('小程序启动');
    
    // 检查更新
    this.checkUpdate();
    
    // 从本地存储加载历史记录
    const history = wx.getStorageSync('detection_history') || [];
    this.globalData.history = history;
  },

  // 检查小程序更新
  checkUpdate() {
    if (wx.canIUse('getUpdateManager')) {
      const updateManager = wx.getUpdateManager();
      updateManager.onCheckForUpdate((res) => {
        if (res.hasUpdate) {
          updateManager.onUpdateReady(() => {
            wx.showModal({
              title: '更新提示',
              content: '新版本已准备好，是否重启应用？',
              success: (res) => {
                if (res.confirm) {
                  updateManager.applyUpdate();
                }
              }
            });
          });
        }
      });
    }
  },

  // 添加历史记录
  addHistory(record) {
    const history = this.globalData.history;
    history.unshift({
      ...record,
      id: Date.now(),
      time: new Date().toLocaleString()
    });
    // 只保留最近20条
    if (history.length > 20) {
      history.pop();
    }
    this.globalData.history = history;
    wx.setStorageSync('detection_history', history);
  }
});
