# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter
import csv
import os
from collections import deque


class ZhilianPipeline:
    def __init__(self):
        self.file = None
        self.writer = None
        self.file_path = 'out_put.csv'
        self.is_first_item = True
        # 批量写入缓冲区，提高IO效率
        self.buffer = deque(maxlen=50)  # 每50条数据批量写入一次

    def open_spider(self, spider):
        """爬虫开始时打开文件"""
        self.file = open(self.file_path, 'w', newline='', encoding='utf-8-sig', buffering=8192)
        # 使用更大的缓冲区

    def process_item(self, item, spider):
        """处理每个item"""
        adapter = ItemAdapter(item)
        
        # 如果是第一个item，创建CSV writer并写入表头
        if self.is_first_item:
            fieldnames = ['job_name', 'company_name', 'company_address', 
                         'job_requirements', 'salary', 'job_category', 'job_url', 'job_description']
            self.writer = csv.DictWriter(self.file, fieldnames=fieldnames)
            self.writer.writeheader()
            self.is_first_item = False
        
        # 添加到缓冲区
        self.buffer.append(dict(adapter))
        
        # 当缓冲区满了或者爬虫结束，批量写入
        if len(self.buffer) >= self.buffer.maxlen:
            self._flush_buffer()
        
        return item
    
    def _flush_buffer(self):
        """批量写入缓冲区数据"""
        if self.buffer and self.writer:
            for row in self.buffer:
                self.writer.writerow(row)
            self.buffer.clear()
            self.file.flush()  # 确保数据写入磁盘

    def close_spider(self, spider):
        """爬虫结束时关闭文件"""
        # 写入剩余数据
        self._flush_buffer()
        if self.file:
            self.file.close()
            spider.logger.info(f'数据已保存到 {self.file_path}')