"""测试数据生成器 - 基于Faker生成各类测试数据"""

from datetime import datetime, timedelta
from typing import Any

from faker import Faker

# 创建中英文Faker实例
fake_en = Faker("en_US")
fake_zh = Faker("zh_CN")


class DataGenerator:
    """测试数据生成器"""
    
    def __init__(self, locale: str = "en_US") -> None:
        """
        初始化数据生成器
        
        Args:
            locale: 语言环境，支持 'en_US', 'zh_CN' 等
        """
        self.fake = Faker(locale)
    
    # 代理Faker的常用方法以支持IDE类型检查
    def email(self) -> str:
        """生成邮箱"""
        return self.fake.email()
    
    def username(self) -> str:
        """生成用户名"""
        return self.fake.user_name()
    
    def password(self, length: int = 12) -> str:
        """生成密码"""
        return self.fake.password(length=length, special_chars=True)
    
    def first_name(self) -> str:
        """生成名字"""
        return self.fake.first_name()
    
    def last_name(self) -> str:
        """生成姓氏"""
        return self.fake.last_name()
    
    # ========================================================================
    # 用户数据
    # ========================================================================
    
    def generate_user(self, **kwargs: Any) -> dict[str, Any]:
        """生成用户数据"""
        user_data = {
            "first_name": self.fake.first_name(),
            "last_name": self.fake.last_name(),
            "email": self.fake.email(),
            "username": self.fake.user_name(),
            "password": self.generate_password(),
            "phone": self.fake.phone_number(),
            "birth_date": self.fake.date_of_birth(minimum_age=18, maximum_age=80),
            "address": self.generate_address(),
            "company": self.fake.company(),
            "job_title": self.fake.job(),
        }
        user_data.update(kwargs)
        return user_data
    
    def generate_password(self, length: int = 12, special_chars: bool = True) -> str:
        """
        生成强密码
        
        Args:
            length: 密码长度
            special_chars: 是否包含特殊字符
        """
        if special_chars:
            return self.fake.password(
                length=length,
                special_chars=True,
                digits=True,
                upper_case=True,
                lower_case=True
            )
        else:
            return self.fake.password(
                length=length,
                special_chars=False,
                digits=True,
                upper_case=True,
                lower_case=True
            )
    
    def generate_email(self, domain: str | None = None) -> str:
        """
        生成邮箱地址
        
        Args:
            domain: 指定域名，如 'example.com'
        """
        if domain:
            return f"{self.fake.user_name()}@{domain}"
        return self.fake.email()
    
    # ========================================================================
    # 地址数据
    # ========================================================================
    
    def generate_address(self) -> dict[str, str]:
        """生成地址信息"""
        return {
            "street": self.fake.street_address(),
            "city": self.fake.city(),
            "state": self.fake.state(),
            "country": self.fake.country(),
            "postal_code": self.fake.postcode(),
        }
    
    # ========================================================================
    # 公司数据
    # ========================================================================
    
    def generate_company(self) -> dict[str, Any]:
        """生成公司信息"""
        return {
            "name": self.fake.company(),
            "email": self.fake.company_email(),
            "phone": self.fake.phone_number(),
            "website": self.fake.url(),
            "address": self.generate_address(),
            "industry": self.fake.bs(),
            "employees": self.fake.random_int(min=10, max=10000),
        }
    
    # ========================================================================
    # 金融数据
    # ========================================================================
    
    def generate_credit_card(self) -> dict[str, str]:
        """生成信用卡信息（测试用）"""
        return {
            "number": self.fake.credit_card_number(),
            "provider": self.fake.credit_card_provider(),
            "expire": self.fake.credit_card_expire(),
            "cvv": self.fake.credit_card_security_code(),
        }
    
    def generate_bank_account(self) -> dict[str, str]:
        """生成银行账户信息"""
        return {
            "iban": self.fake.iban(),
            "swift": self.fake.swift(),
            "account_number": self.fake.bban(),
        }
    
    # ========================================================================
    # 文本数据
    # ========================================================================
    
    def generate_text(self, length: str = "medium") -> str:
        """
        生成文本内容
        
        Args:
            length: 长度类型 - 'short', 'medium', 'long'
        """
        if length == "short":
            return self.fake.sentence()
        elif length == "medium":
            return self.fake.paragraph()
        else:
            return self.fake.text(max_nb_chars=1000)
    
    def generate_slug(self, text: str | None = None) -> str:
        """生成URL友好的slug"""
        if text:
            return self.fake.slug(text)
        return self.fake.slug()
    
    # ========================================================================
    # 日期时间数据
    # ========================================================================
    
    def generate_date(
        self,
        start_date: str = "-30d",
        end_date: str = "now"
    ) -> str:
        """
        生成日期
        
        Args:
            start_date: 开始日期
            end_date: 结束日期
        """
        return str(self.fake.date_between(start_date=start_date, end_date=end_date))
    
    def generate_datetime(
        self,
        start_date: str = "-30d",
        end_date: str = "now"
    ) -> datetime:
        """生成日期时间"""
        return self.fake.date_time_between(start_date=start_date, end_date=end_date)
    
    def generate_future_date(self, days: int = 30) -> datetime:
        """生成未来日期"""
        return datetime.now() + timedelta(days=self.fake.random_int(min=1, max=days))
    
    # ========================================================================
    # 互联网数据
    # ========================================================================
    
    def generate_url(self, scheme: str = "https") -> str:
        """生成URL"""
        return self.fake.url(schemes=[scheme])
    
    def generate_ipv4(self) -> str:
        """生成IPv4地址"""
        return self.fake.ipv4()
    
    def generate_mac_address(self) -> str:
        """生成MAC地址"""
        return self.fake.mac_address()
    
    def generate_user_agent(self) -> str:
        """生成User Agent"""
        return self.fake.user_agent()
    
    # ========================================================================
    # 文件数据
    # ========================================================================
    
    def generate_filename(self, extension: str | None = None) -> str:
        """
        生成文件名
        
        Args:
            extension: 文件扩展名，如 'pdf', 'jpg'
        """
        if extension:
            return f"{self.fake.file_name(extension=extension)}"
        return self.fake.file_name()
    
    # ========================================================================
    # 产品数据
    # ========================================================================
    
    def generate_product(self) -> dict[str, Any]:
        """生成产品信息"""
        return {
            "name": self.fake.catch_phrase(),
            "description": self.fake.text(max_nb_chars=200),
            "price": round(self.fake.random.uniform(10.0, 1000.0), 2),
            "currency": self.fake.currency_code(),
            "sku": self.fake.bothify(text="???-########"),
            "category": self.fake.word(),
            "stock": self.fake.random_int(min=0, max=1000),
            "image_url": self.fake.image_url(),
        }
    
    # ========================================================================
    # 批量生成
    # ========================================================================
    
    def generate_multiple_users(self, count: int = 10) -> list[dict[str, Any]]:
        """批量生成用户"""
        return [self.generate_user() for _ in range(count)]
    
    def generate_multiple_products(self, count: int = 10) -> list[dict[str, Any]]:
        """批量生成产品"""
        return [self.generate_product() for _ in range(count)]
    
    # ========================================================================
    # 特定场景数据
    # ========================================================================
    
    def generate_login_credentials(self) -> dict[str, str]:
        """生成登录凭证"""
        return {
            "email": self.generate_email(),
            "password": self.generate_password(),
        }
    
    def generate_registration_data(self) -> dict[str, Any]:
        """生成注册数据"""
        password = self.generate_password()
        return {
            "first_name": self.fake.first_name(),
            "last_name": self.fake.last_name(),
            "email": self.generate_email(),
            "password": password,
            "confirm_password": password,
            "phone": self.fake.phone_number(),
            "agree_terms": True,
        }
    
    def generate_search_query(self) -> str:
        """生成搜索查询"""
        return self.fake.word()
    
    def generate_comment(self) -> dict[str, str]:
        """生成评论"""
        return {
            "author": self.fake.name(),
            "email": self.generate_email(),
            "content": self.fake.paragraph(),
            "timestamp": self.generate_datetime().isoformat(),
        }


# 全局实例
data_gen_en = DataGenerator("en_US")
data_gen_zh = DataGenerator("zh_CN")


# 便捷函数
def generate_user(locale: str = "en_US", **kwargs: Any) -> dict[str, Any]:
    """快速生成用户数据"""
    gen = DataGenerator(locale)
    return gen.generate_user(**kwargs)


def generate_test_data(data_type: str, count: int = 1, **kwargs: Any) -> list[dict] | dict:
    """
    通用测试数据生成函数
    
    Args:
        data_type: 数据类型 - 'user', 'product', 'company' 等
        count: 生成数量
        **kwargs: 额外参数
    
    Returns:
        单个字典或字典列表
    """
    gen = DataGenerator()
    
    generators = {
        "user": gen.generate_user,
        "product": gen.generate_product,
        "company": gen.generate_company,
        "address": gen.generate_address,
        "credit_card": gen.generate_credit_card,
    }
    
    if data_type not in generators:
        raise ValueError(f"不支持的数据类型: {data_type}")
    
    generator_func = generators[data_type]
    
    if count == 1:
        return generator_func(**kwargs)
    
    return [generator_func(**kwargs) for _ in range(count)]


if __name__ == "__main__":
    # 示例用法
    gen = DataGenerator("en_US")
    
    print("=== 用户数据 ===")
    print(gen.generate_user())
    
    print("\n=== 产品数据 ===")
    print(gen.generate_product())
    
    print("\n=== 注册数据 ===")
    print(gen.generate_registration_data())