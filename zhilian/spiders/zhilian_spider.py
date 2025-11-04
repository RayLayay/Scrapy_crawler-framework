import scrapy
import re
from zhilian.items import ZhilianItem


class ZhilianSpider(scrapy.Spider):
    name = 'zhilian_spider'
    allowed_domains = ['zhaopin.com']
    start_urls = ['https://www.zhaopin.com/sou/jl765/kwCLO66RII0PJP0/p1']
    
    # 限制最大页数，避免无限爬取
    max_pages = 30
    current_page = 1

    def parse(self, response):
        """
        解析职位列表页面
        """
        # 减少日志输出频率以提高性能
        if self.current_page <= 5 or self.current_page % 5 == 0:
            self.logger.info(f'正在解析第 {self.current_page} 页: {response.url}')
        
        # 保存响应内容用于调试（第一次运行时）- 生产环境可以注释掉以提高性能
        # if self.current_page == 1:
        #     with open('debug_response.html', 'w', encoding='utf-8') as f:
        #         f.write(response.text)
        #     self.logger.info('已保存响应内容到 debug_response.html')
        
        # 根据智联招聘的实际结构，尝试多种选择器
        # 智联招聘的职位列表可能在多个容器中
        job_items = None
        
        # 方法1：尝试常见的列表容器（优先使用joblist-box__item，这是智联招聘的标准结构）
        selectors_to_try = [
            '.joblist-box__item',
            '.contentpile__content__wrapper__item',
            '.job-primary',
            '.job__list__item',
            '[class*="job-item"]',
            '[class*="position-item"]',
            'div[class*="job"]'
        ]
        
        # 优化：优先使用最可能的选择器，减少尝试次数
        for selector in selectors_to_try:
            try:
                if selector.startswith('['):
                    job_items = response.xpath(f'//{selector}')
                else:
                    job_items = response.css(selector)
                if job_items and len(job_items) > 0:
                    if self.current_page <= 3:  # 前3页记录日志，之后减少日志输出
                        self.logger.info(f'使用选择器 "{selector}" 找到 {len(job_items)} 个职位')
                    break
            except:
                continue
        
        # 优化：减少不必要的选择器尝试，如果第一个选择器成功就直接使用
        # 方法2：如果还是没找到，尝试通过文本模式匹配（仅作为备选）
        # if not job_items or len(job_items) == 0:
        #     job_items = response.xpath('//div[contains(., "元") or contains(., "K") or contains(., "万")]/ancestor-or-self::div[1]')
        #     filtered_items = []
        #     for item in job_items:
        #         text = item.get()
        #         if text and ('数据分析' in text or '元' in text or 'K' in text or '万' in text):
        #             filtered_items.append(item)
        #     job_items = filtered_items
        #     if job_items:
        #         self.logger.info(f'通过文本匹配找到 {len(job_items)} 个可能的职位')
        
        # 减少日志输出频率以提高性能
        if self.current_page <= 3 or (len(job_items) if job_items else 0) == 0:
            self.logger.info(f'最终找到 {len(job_items) if job_items else 0} 个职位')
        
        # 如果没有找到职位，记录响应内容用于调试
        if not job_items or len(job_items) == 0:
            self.logger.warning(f'未找到职位信息，响应状态: {response.status}')
            # 检查页面是否包含职位相关关键词
            if '数据分析' in response.text or '元' in response.text:
                self.logger.info('页面包含职位相关关键词，但选择器可能不正确')
        
        page_has_data = False
        
        if not job_items:
            job_items = []
        
        for job in job_items:
            item = ZhilianItem()
            
            # 职位名 - 从jobinfo__name中提取纯文本
            job_name = job.css('.jobinfo__name::text').get() or \
                      job.xpath('.//a[contains(@class, "jobinfo__name")]//text()').get() or \
                      job.xpath('.//a[contains(@class, "job-name")]//text()').get()
            job_name = job_name.strip() if job_name else ''
            
            # 如果职位名为空，跳过这条记录
            if not job_name:
                continue
                
            page_has_data = True
            item['job_name'] = job_name
            
            # 公司名 - 从companyinfo__name中提取纯文本
            company_name = job.css('.companyinfo__name::text').get() or \
                          job.xpath('.//a[contains(@class, "companyinfo__name")]//text()').get() or \
                          job.xpath('.//a[contains(@class, "company-name")]//text()').get()
            item['company_name'] = company_name.strip() if company_name else ''
            
            # 公司地址 - 从jobinfo__other-info中提取地址（包含span标签内的文本）
            company_address = job.css('.jobinfo__other-info-item span::text').get() or \
                            job.xpath('.//div[contains(@class, "jobinfo__other-info-item")]//span//text()').get() or \
                            job.xpath('.//span[contains(text(), "·")]//text()').get()
            item['company_address'] = company_address.strip() if company_address else ''
            
            # 薪资待遇 - 从jobinfo__salary中提取纯文本
            salary = job.css('.jobinfo__salary::text').get() or \
                    job.xpath('.//p[contains(@class, "jobinfo__salary")]//text()').get()
            if salary:
                salary = salary.strip()
            item['salary'] = salary if salary else ''
            
            # 招聘要求（工作经验、学历）
            requirements_parts = []
            # 提取工作经验 - 从jobinfo__other-info-item中提取（排除包含地址的项）
            experience_items = job.xpath('.//div[contains(@class, "jobinfo__other-info-item")]')
            for exp_item in experience_items:
                # 跳过包含地址的项（通常包含img标签）
                if not exp_item.xpath('.//img'):
                    exp_text = exp_item.xpath('.//text()').get()
                    if exp_text:
                        exp_text = exp_text.strip()
                        # 判断是否为工作经验（包含"年"或"经验"）
                        if '年' in exp_text or '经验' in exp_text:
                            requirements_parts.append(exp_text)
                            break
            
            # 提取学历
            for edu_item in experience_items:
                if not edu_item.xpath('.//img'):
                    edu_text = edu_item.xpath('.//text()').get()
                    if edu_text:
                        edu_text = edu_text.strip()
                        # 判断是否为学历（本科、硕士、大专等）
                        if any(x in edu_text for x in ['本科', '硕士', '大专', '博士', '高中', '初中', '学历']):
                            if edu_text not in requirements_parts:  # 避免重复
                                requirements_parts.append(edu_text)
            
            item['job_requirements'] = ' '.join(requirements_parts)
            
            # 职位类别/技能标签 - 从jobinfo__tag下的joblist-box__item-tag中提取所有标签
            category_tags = job.css('.jobinfo__tag .joblist-box__item-tag::text').getall() or \
                           job.xpath('.//div[contains(@class, "jobinfo__tag")]//div[contains(@class, "joblist-box__item-tag")]//text()').getall()
            # 清理并连接标签
            if category_tags:
                category_tags = [tag.strip() for tag in category_tags if tag.strip()]
                item['job_category'] = ','.join(category_tags)
            else:
                item['job_category'] = ''
            
            # 职位详情链接
            job_url = job.css('.jobinfo__name::attr(href)').get() or \
                     job.xpath('.//a[contains(@class, "jobinfo__name")]/@href').get() or \
                     job.xpath('.//a[contains(@href, "/jobdetail")]/@href').get()
            if job_url and not job_url.startswith('http'):
                job_url = 'http://www.zhaopin.com' + job_url if job_url.startswith('/') else 'http://www.zhaopin.com/' + job_url
            item['job_url'] = job_url if job_url else ''
            
            # 初始化职位描述为空，后续从详情页获取
            item['job_description'] = ''
            
            # 如果有详情页链接，访问详情页获取职位描述
            # 使用priority控制优先级：列表页优先（更高优先级），详情页稍后
            if job_url:
                yield scrapy.Request(
                    url=job_url,
                    callback=self.parse_job_detail,
                    meta={'item': item},
                    priority=1,  # 详情页优先级较低，让列表页优先处理
                    dont_filter=False
                )
            else:
                # 如果没有详情页链接，直接yield当前item
                yield item
        
        # 处理分页
        if page_has_data and self.current_page < self.max_pages:
            # 查找下一页链接
            next_page = self._extract_attr(response, 'href', [
                'a.next', './/a[contains(text(), "下一页")]',
                './/a[contains(@class, "next")]'
            ])
            
            if not next_page:
                # 通过URL模式递增页码
                current_page_match = re.search(r'/p(\d+)', response.url)
                if current_page_match:
                    current_page = int(current_page_match.group(1))
                    next_page_num = current_page + 1
                    next_url = re.sub(r'/p\d+', f'/p{next_page_num}', response.url)
                    self.current_page = next_page_num
                    self.logger.info(f'尝试访问下一页: {next_url}')
                    yield scrapy.Request(url=next_url, callback=self.parse, dont_filter=True)
            else:
                if not next_page.startswith('http'):
                    next_page = 'https://www.zhaopin.com' + next_page
                self.current_page += 1
                self.logger.info(f'找到下一页链接: {next_page}')
                yield scrapy.Request(url=next_page, callback=self.parse, dont_filter=True)
    
    def _extract_text(self, selector, css_xpath_list):
        """辅助方法：尝试多个选择器提取文本"""
        for selector_expr in css_xpath_list:
            if selector_expr.startswith('.//'):
                text = selector.xpath(selector_expr + '//text()').get()
            else:
                text = selector.css(selector_expr + '::text').get()
            if text and text.strip():
                return text.strip()
        return ''
    
    def _extract_attr(self, selector, attr, css_xpath_list):
        """辅助方法：尝试多个选择器提取属性"""
        for selector_expr in css_xpath_list:
            if selector_expr.startswith('.//'):
                value = selector.xpath(selector_expr + f'/@{attr}').get()
            else:
                value = selector.css(selector_expr + f'::attr({attr})').get()
            if value:
                return value
        return ''
    
    def parse_job_detail(self, response):
        """
        解析职位详情页，提取职位描述
        """
        item = response.meta['item']
        
        # 尝试多种选择器提取职位描述
        # 智联招聘的职位描述可能在多个位置
        job_description = ''
        
        # 方法1: 尝试常见的职位描述容器
        description_selectors = [
            '.position-job-desc',  # 职位描述容器
            '.job-description',  # 职位描述
            '.job-detail-desc',  # 职位详情描述
            '.describtion',  # 可能的拼写错误
            '.job-content',  # 职位内容
            '//div[contains(@class, "description")]',
            '//div[contains(@class, "desc")]',
            '//div[contains(@class, "job-detail")]',
            '//div[contains(@class, "position-detail")]',
        ]
        
        for selector in description_selectors:
            if selector.startswith('//'):
                desc_elements = response.xpath(selector)
            else:
                desc_elements = response.css(selector)
            
            if desc_elements:
                # 提取所有文本内容
                desc_texts = []
                for elem in desc_elements:
                    text = elem.xpath('.//text()').getall()
                    if text:
                        desc_texts.extend([t.strip() for t in text if t.strip()])
                
                if desc_texts:
                    job_description = '\n'.join(desc_texts)
                    self.logger.info(f'从选择器 "{selector}" 找到职位描述，长度: {len(job_description)}')
                    break
        
        # 方法2: 如果没有找到，尝试查找包含"职位描述"、"岗位职责"等关键词的区域
        if not job_description:
            desc_sections = response.xpath('//div[contains(text(), "职位描述") or contains(text(), "岗位职责") or contains(text(), "工作内容")]/following-sibling::div[1]')
            if not desc_sections:
                desc_sections = response.xpath('//h3[contains(text(), "职位描述") or contains(text(), "岗位职责")]/following-sibling::div[1]')
            
            if desc_sections:
                desc_texts = []
                for section in desc_sections:
                    text = section.xpath('.//text()').getall()
                    if text:
                        desc_texts.extend([t.strip() for t in text if t.strip()])
                
                if desc_texts:
                    job_description = '\n'.join(desc_texts)
                    self.logger.info(f'通过关键词找到职位描述，长度: {len(job_description)}')
        
        # 清理职位描述：去除多余的空白字符，但保留换行
        if job_description:
            # 将多个连续换行压缩为一个
            job_description = re.sub(r'\n\s*\n\s*\n+', '\n\n', job_description)
            job_description = job_description.strip()
        
        item['job_description'] = job_description
        
        yield item

