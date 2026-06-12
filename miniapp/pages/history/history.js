const app = getApp();

Page({
  data: {
    historyList: []
  },

  onShow() {
    this.loadHistory();
  },

  loadHistory() {
    this.setData({
      historyList: app.globalData.history
    });
  },

  viewDetail(e) {
    const item = e.currentTarget.dataset.item;
    wx.showModal({
      title: '识别详情',
      content: item.summary,
      showCancel: false
    });
  },

  clearHistory() {
    wx.showModal({
      title: '确认清除',
      content: '确定要清除全部识别记录吗？',
      success: (res) => {
        if (res.confirm) {
          app.globalData.history = [];
          wx.removeStorageSync('detection_history');
          this.setData({
            historyList: []
          });
          wx.showToast({
            title: '已清除',
            icon: 'success'
          });
        }
      }
    });
  }
});
