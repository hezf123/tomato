const app = getApp();

Page({
  data: {
    diseases: [
      { id: 1, name: '叶霉病', desc: '叶片出现黄色斑点', icon: '🍂' },
      { id: 2, name: '靶斑病', desc: '圆形或椭圆形病斑', icon: '🎯' },
      { id: 3, name: '早疫病', desc: '同心轮纹状病斑', icon: '🌑' },
      { id: 4, name: '晚疫病', desc: '水渍状病斑，危害严重', icon: '💧' }
    ]
  },

  onLoad() {
    console.log('首页加载');
  },

  // 跳转到识别页面
  goToDetect() {
    wx.switchTab({
      url: '/pages/detect/detect'
    });
  },

  // 跳转到助手页面
  goToChat() {
    wx.switchTab({
      url: '/pages/chat/chat'
    });
  },

  // 跳转到记录页面
  goToHistory() {
    wx.switchTab({
      url: '/pages/history/history'
    });
  },

  // 查看全部病虫害
  viewAllDiseases() {
    wx.showModal({
      title: '支持的病虫害',
      content: '1. 叶霉病\n2. 靶斑病\n3. 早疫病\n4. 晚疫病\n\n以及健康叶片识别',
      showCancel: false
    });
  }
});
