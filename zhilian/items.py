# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class ZhilianItem(scrapy.Item):
    # 职位名
    job_name = scrapy.Field()
    # 招聘公司名
    company_name = scrapy.Field()
    # 公司地址
    company_address = scrapy.Field()
    # 招聘要求（工作经验、学历等）
    job_requirements = scrapy.Field()
    # 薪资待遇
    salary = scrapy.Field()
    # 职位类别
    job_category = scrapy.Field()
    # 职位详情链接
    job_url = scrapy.Field()
    # 职位描述
    job_description = scrapy.Field()

