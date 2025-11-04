# 智联招聘数据分析师职位爬虫项目

## 项目概述

这是一个基于Scrapy框架开发的网络爬虫项目，专门用于爬取智联招聘网站上数据分析师相关的职位信息。项目不仅包含数据爬取功能，还提供了数据分析和可视化的完整流程。

## 项目结构

```
spider/
├── README.md                          # 项目说明文档
├── requirements.txt                   # Python依赖包列表
├── scrapy.cfg                        # Scrapy配置文件
├── data_alay.ipynb                   # 数据分析Jupyter Notebook
├── out_put.csv                       # 爬取的原始数据
├── 词频统计.csv                       # 职位描述词频统计结果
├── 职位描述词云图.html                # 词云图可视化结果
├── debug_response.html               # 调试用响应页面
└── zhilian/                          # Scrapy项目目录
    ├── __init__.py
    ├── items.py                      # 数据项定义
    ├── middlewares.py                # 中间件配置
    ├── pipelines.py                  # 数据处理管道
    ├── settings.py                   # 项目设置
    └── spiders/                      # 爬虫目录
        ├── __init__.py
        └── zhilian_spider.py         # 主爬虫文件
```

## 功能特性

### 1. 数据爬取
- **目标网站**: 智联招聘 (zhaopin.com)
- **爬取内容**: 数据分析师相关职位信息
- **数据字段**:
  - 职位名称 (job_name)
  - 公司名称 (company_name)
  - 公司地址 (company_address)
  - 薪资待遇 (salary)
  - 招聘要求 (job_requirements)
  - 职位类别 (job_category)
  - 职位详情链接 (job_url)
  - 职位描述 (job_description)

### 2. 数据分析
- **词频统计**: 对职位描述进行中文分词和词频分析
- **数据清洗**: 过滤停用词，提取关键技能要求
- **可视化**: 生成词云图展示高频技能关键词

### 3. 技术特点
- **智能选择器**: 支持多种CSS/XPath选择器，提高爬取成功率
- **分页处理**: 自动处理分页，可配置最大爬取页数
- **错误处理**: 完善的异常处理和日志记录
- **性能优化**: 减少不必要的日志输出，提高爬取效率

## 环境要求

### Python版本
- Python 3.7+

### 依赖包
```bash
scrapy>=2.11.0
itemadapter>=0.7.0
pyecharts>=2.0.0
pandas>=1.5.0
numpy>=1.23.0
jieba>=0.42.1
```

## 安装和使用

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 运行爬虫
```bash
cd spider
scrapy crawl zhilian_spider -o out_put.csv
```

### 3. 数据分析
运行Jupyter Notebook进行数据分析：
```bash
jupyter notebook data_alay.ipynb
```

或者直接运行Python脚本：
```bash
python -c "exec(open('data_alay.ipynb').read())"
```

## 配置说明

### 爬虫配置
- **最大页数**: 默认30页，可在`zhilian_spider.py`中修改`max_pages`参数
- **起始URL**: 针对数据分析师职位的搜索页面
- **请求间隔**: 可在`settings.py`中配置下载延迟

### 数据分析配置
- **停用词**: 可自定义停用词列表
- **词云样式**: 可调整字体大小、颜色等参数
- **输出格式**: 支持CSV和HTML格式输出

## 输出文件说明

### 1. out_put.csv
原始爬取数据，包含所有职位信息的完整字段。

### 2. 词频统计.csv
职位描述中高频词组的统计结果，包含词组和出现频次。

### 3. 职位描述词云图.html
交互式词云图，直观展示数据分析师职位的关键技能要求。

## 数据分析结果

通过词频分析可以发现数据分析师职位的关键技能要求，包括：
- 数据处理工具：Python、SQL、Excel
- 分析方法：统计分析、机器学习、数据挖掘
- 业务理解：业务分析、需求分析、数据驱动
- 软技能：沟通能力、团队合作、问题解决

## 注意事项

1. **遵守robots.txt**: 请确保爬取行为符合目标网站的robots.txt规定
2. **请求频率**: 建议设置合理的下载延迟，避免对目标网站造成过大压力
3. **数据使用**: 爬取的数据仅用于学习和研究目的
4. **法律合规**: 请遵守相关法律法规和网站的使用条款

## 扩展开发

### 添加新的数据字段
在`items.py`中定义新的字段，在爬虫中提取相应数据。

### 支持其他招聘网站
可参考现有代码结构，开发针对其他招聘网站的爬虫。

### 增强数据分析
可添加更多分析维度，如薪资分布、地域分布、技能需求趋势等。

## 技术支持

如有问题或建议，请参考Scrapy官方文档或提交Issue。

## 许可证

本项目仅用于学习和研究目的。
