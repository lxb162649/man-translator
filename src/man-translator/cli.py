from openai import OpenAI
from argparse import ArgumentParser, RawTextHelpFormatter

import time
import os

try:
    API_KEY = os.environ["API_KEY"]  # 尝试从环境变量中获取API密钥
except:
    raise SystemExit("You must provide API_KEY. export API_KEY=<sk-xxxxxxx>")

client = OpenAI(
    base_url='https://api.siliconflow.cn/v1',  # 指定API基础地址（这里使用siliconflow的接口）
    api_key=API_KEY
)

split_string = "\n\n"  # 定义文本分割符（两个换行），用于将大文本拆分成小块处理

META_PROMPT = """  # 定义AI的系统提示词（指导AI如何翻译）
You are a translation tool. You receive a string written in English, and solely return the same string in Chinese without losing any of the original formatting. Your translations should be accurate, aiming not to deviate from original structure, content, writing style and tone. The original format is roff or md.

# Notes: Standardize the translation

"SYNOPSIS" - 概述
"SEE ALSO" - 参见
"""  # 提示词内容：要求AI作为翻译工具，将英文准确译为中文，保持原格式（roff或md），并标准化特定术语的翻译


def ai_translate(input_filename, output_filename):
    print(f"Translating {input_filename}")
    with open(input_filename, "r") as f:
        original_content = f.read()
    
    split_text = original_content.split(split_string)  # 用split_string分割原文本，得到多个子文本（避免单次请求文本过长）
    results = []  # 初始化结果列表，用于存储每个子文本的翻译结果
    system_prompt = META_PROMPT  # 将系统提示词赋值给变量
    counter = 0  # 初始化计数器，用于跟踪已完成的子文本数量
    for text in split_text:
        messages = [
            { "role": "system", "content": system_prompt },  # 系统角色消息（提示词）
            { "role": "user", "content": text}  # 用户角色消息（当前要翻译的子文本）
        ]
        model_parameters = {  # 定义模型调用参数
            "model": "Qwen/Qwen2.5-72B-Instruct",  # 指定使用的模型（阿里云通义千问的72B版本）
            "messages": messages,  # 传入对话消息
            "temperature": 1.0,  # 温度参数（控制输出随机性，1.0表示中等随机性）
        }
        
        max_attempts = 5  # 最大重试次数
        retry_gap = 3.0  # 初始重试间隔（秒）
        completion = None  # 初始化API返回结果变量
        for attempt in range(max_attempts):  # 循环重试
            try:
                completion = client.chat.completions.create(** model_parameters)  # 调用AI聊天接口，传入模型参数

                results.append(completion.choices[0].message.content)  # 将翻译结果（第一个选项的内容）加入结果列表
                counter += 1  # 计数器加1
                print(f"Completed: {counter}/{len(split_text)}")  # 打印进度（已完成/总数量）
                break
            except Exception as e:  # 捕获所有异常（如网络错误、API限制等）
                print(f"Request failed on attempt {attempt + 1}. Error: {str(e)}")  # 打印错误信息和当前重试次数
                if attempt < max_attempts - 1:  # 如果不是最后一次尝试
                    retry_gap *= 1.5  # 重试间隔乘以1.5（指数退避策略）
                    time.sleep(retry_gap)  # 等待重试间隔
                else:  # 如果达到最大重试次数仍失败
                    exit(1)
        
    with open(output_filename, "w") as f:
        f.write(split_string.join(results))  # 将所有子文本的翻译结果用split_string拼接后写入文件

    print(f"{input_filename} has been translated. saved in {output_filename}")  # 打印翻译完成信息


def main():
    parser = ArgumentParser(formatter_class=RawTextHelpFormatter)  # 创建命令行参数解析器，指定帮助文本格式
    parser.add_argument("filename", help="input filename.")  # 添加必选参数：输入文件名（位置参数）
    group = parser.add_mutually_exclusive_group()  # 创建互斥参数组（两个参数不能同时使用）
    group.add_argument("-o", "--output", help="specify output filename.")  # 添加可选参数：指定输出文件名
    group.add_argument("--overwrite", action="store_true", help="overwrite input filename.")  # 添加可选参数：覆盖输入文件

    opts = parser.parse_args()  # 解析命令行参数，得到参数对象

    input_filename = opts.filename  # 从参数中获取输入文件名
    if opts.overwrite:  # 如果指定了--overwrite
        output_filename = opts.filename  # 输出文件名设为输入文件名（覆盖）
    elif opts.output:  # 如果指定了-o/--output
        output_filename = opts.output  # 输出文件名设为指定值
    else:  # 都未指定
        output_filename = f"{input_filename}.zh"  # 输出文件名默认为"输入文件名.zh"
    
    ai_translate(input_filename, output_filename)  # 调用翻译函数，传入输入和输出文件名


if __name__ == '__main__':
    main()