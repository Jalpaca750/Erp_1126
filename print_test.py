import random
import string


def generate_16_digit_coupon_code():
    all_characters = string.ascii_uppercase + string.ascii_lowercase + string.digits
    # 从 all_characters 中随机选择 16 个字符并拼接
    coupon_code = ''.join(random.choice(all_characters) for _ in range(16))
    return coupon_code


# 存储生成的礼券码
coupon_codes = []
for i in range(10):
    coupon_codes.append(generate_16_digit_coupon_code())


print(coupon_codes)