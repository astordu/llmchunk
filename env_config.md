# 环境变量配置

## DeepSeek API 配置

请创建 `.env` 文件并添加以下配置：

```bash
# DeepSeek API 密钥（必需）
DEEPSEEK_API_KEY=your_deepseek_api_key_here

# 可选：指定模型（默认为 deepseek-chat）
# DEEPSEEK_MODEL=deepseek-chat
```

## 获取 DeepSeek API 密钥

1. 访问 [DeepSeek 官网](https://www.deepseek.com/)
2. 注册账号并登录
3. 在控制台中创建 API 密钥
4. 将密钥添加到 `.env` 文件中

## 注意事项

- 请勿将 `.env` 文件提交到版本控制系统
- 确保 API 密钥的安全性
- 如果遇到 API 调用问题，请检查密钥是否正确设置
