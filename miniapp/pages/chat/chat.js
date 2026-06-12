const app = getApp();

Page({
  data: {
    messages: [],
    inputText: '',
    isLoading: false,
    scrollToId: '',
    tempImage: '' // 临时选择的图片路径
  },

  onLoad() {
    // 检查是否有从识别页面传来的结果
    const lastDetection = app.globalData.lastDetection;
    if (lastDetection && lastDetection.detections && lastDetection.detections.length > 0) {
      // 自动发送一个关于识别结果的问题
      const disease = lastDetection.detections[0];
      const autoQuestion = `这是${disease.class_name_cn}，该怎么治疗？`;
      this.setData({
        messages: [
          {
            id: Date.now(),
            text: autoQuestion,
            isUser: true
          }
        ],
        inputText: autoQuestion
      });
      // 延迟发送，让用户看到
      setTimeout(() => {
        this.sendMessage();
      }, 500);
    }
  },

  onUnload() {
    // 清除全局识别结果
    app.globalData.lastDetection = null;
  },

  onInput(e) {
    this.setData({
      inputText: e.detail.value
    });
  },

  // 选择图片（拍照）
  chooseImage() {
    wx.chooseImage({
      count: 1,
      sizeType: ['compressed'],
      sourceType: ['camera'],
      success: (res) => {
        this.setData({
          tempImage: res.tempFilePaths[0]
        });
      }
    });
  },

  // 从相册选择
  chooseFromAlbum() {
    wx.chooseImage({
      count: 1,
      sizeType: ['compressed'],
      sourceType: ['album'],
      success: (res) => {
        this.setData({
          tempImage: res.tempFilePaths[0]
        });
      }
    });
  },

  // 移除已选图片
  removeImage() {
    this.setData({
      tempImage: ''
    });
  },

  // 发送消息（文字或图片）
  sendMessage() {
    const { inputText, tempImage, messages } = this.data;
    
    // 检查是否有内容可发送
    if ((!inputText.trim() && !tempImage) || this.data.isLoading) {
      return;
    }

    const messageId = Date.now();
    
    // 构建用户消息
    const userMessage = {
      id: messageId,
      text: inputText.trim(),
      image: tempImage,
      isUser: true
    };

    this.setData({
      messages: [...messages, userMessage],
      inputText: '',
      isLoading: true,
      scrollToId: `msg-${messageId}`
    });

    // 如果有图片，先进行识别
    if (tempImage) {
      this.uploadAndDetect(tempImage, messageId);
    } else {
      // 纯文字消息
      this.sendChatMessage(inputText.trim(), null);
    }
  },

  // 上传图片并识别
  uploadAndDetect(imagePath, messageId) {
    wx.uploadFile({
      url: `${app.globalData.API_BASE}/predict`,
      filePath: imagePath,
      name: 'image',
      success: (res) => {
        const data = JSON.parse(res.data);
        if (data.success) {
          // 预处理置信度
          const detections = data.detections.map(d => ({
            ...d,
            confidenceStr: (d.confidence * 100).toFixed(1) + '%'
          }));

          const detectionResult = {
            ...data,
            detections: detections
          };

          // 保存到历史记录
          app.addHistory({
            image: imagePath,
            summary: data.summary,
            detections: data.detections
          });

          // 清除临时图片
          this.setData({
            tempImage: ''
          });

          // 发送识别结果到 AI 进行解读
          this.sendChatMessage(
            this.data.inputText || '请帮我分析这个识别结果',
            detectionResult,
            messageId
          );
        } else {
          wx.showToast({
            title: data.error || '识别失败',
            icon: 'none'
          });
          this.setData({ isLoading: false });
        }
      },
      fail: (err) => {
        console.error('上传失败:', err);
        wx.showToast({
          title: '上传失败，请重试',
          icon: 'none'
        });
        this.setData({ isLoading: false });
      }
    });
  },

  // 发送聊天消息
  sendChatMessage(text, detectionResult, originalMessageId) {
    // 准备请求数据
    const requestData = {
      message: text
    };

    // 如果有识别结果，一起传过去
    if (detectionResult && detectionResult.detections) {
      requestData.detections = detectionResult.detections;
    }

    wx.request({
      url: `${app.globalData.API_BASE}/chat`,
      method: 'POST',
      data: requestData,
      success: (res) => {
        if (res.data.success) {
          const aiMessage = {
            id: Date.now() + 1,
            text: res.data.reply,
            detectionResult: detectionResult,
            isUser: false
          };
          this.setData({
            messages: [...this.data.messages, aiMessage],
            scrollToId: `msg-${aiMessage.id}`
          });
        } else {
          wx.showToast({
            title: res.data.error || '请求失败',
            icon: 'none'
          });
        }
      },
      fail: (err) => {
        console.error('聊天失败:', err);
        wx.showToast({
          title: '网络错误，请重试',
          icon: 'none'
        });
      },
      complete: () => {
        this.setData({
          isLoading: false
        });
      }
    });
  }
});
