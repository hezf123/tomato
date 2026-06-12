const app = getApp();

Page({
  data: {
    imagePath: '',
    isDetecting: false,
    result: null
  },

  // 选择图片
  chooseImage() {
    wx.showActionSheet({
      itemList: ['拍照', '从相册选择'],
      success: (res) => {
        const sourceType = res.tapIndex === 0 ? ['camera'] : ['album'];
        wx.chooseImage({
          count: 1,
          sizeType: ['compressed'],
          sourceType: sourceType,
          success: (res) => {
            this.setData({
              imagePath: res.tempFilePaths[0],
              result: null
            });
          }
        });
      }
    });
  },

  // 重新拍摄
  retakePhoto() {
    this.setData({
      imagePath: '',
      result: null
    });
  },

  // 开始识别
  startDetect() {
    const { imagePath } = this.data;
    if (!imagePath) {
      wx.showToast({
        title: '请先选择图片',
        icon: 'none'
      });
      return;
    }

    this.setData({ isDetecting: true });

    wx.uploadFile({
      url: `${app.globalData.API_BASE}/predict`,
      filePath: imagePath,
      name: 'image',
      success: (res) => {
        const data = JSON.parse(res.data);
        if (data.success) {
          // 预处理置信度，在 JS 中计算好
          const detections = data.detections.map(d => ({
            ...d,
            confidenceStr: (d.confidence * 100).toFixed(1) + '%'
          }));
          
          this.setData({
            result: {
              ...data,
              detections: detections,
              time: new Date().toLocaleString()
            }
          });

          // 保存到历史记录
          app.addHistory({
            image: imagePath,
            summary: data.summary,
            detections: data.detections
          });
        } else {
          wx.showToast({
            title: data.error || '识别失败',
            icon: 'none'
          });
        }
      },
      fail: (err) => {
        console.error('识别失败:', err);
        wx.showToast({
          title: '网络错误，请重试',
          icon: 'none'
        });
      },
      complete: () => {
        this.setData({ isDetecting: false });
      }
    });
  },

  // 跳转到咨询页面
  goToChat() {
    const { result } = this.data;
    // 将识别结果存储到全局，供聊天页面使用
    app.globalData.lastDetection = result;
    wx.switchTab({
      url: '/pages/chat/chat'
    });
  }
});
