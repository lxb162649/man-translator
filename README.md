# man-translator

## 安装

如果没有 uv 首先安装 uv
```shell
curl -LsSf https://astral.sh/uv/install.sh | sh
```

安装 man-translator
```shell
uv tool install git+https://github.com/lxb162649/man-translator.git
```

## 使用

工具使用硅基流动的 API，调用 Qwen/Qwen2.5-72B-Instruct 模型。

注册链接：https://cloud.siliconflow.cn/i/IMkgD12o

登录后获取密钥：https://cloud.siliconflow.cn/account/ak

将 API 密钥导入到环境变量
```shell
export API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

查看帮助信息
```shell
man-translator -h
```
