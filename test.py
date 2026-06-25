# -*- coding: utf-8 -*-
# @Time : 20-6-9 下午3:06
# @Author : zhuying
# @Company : Minivision
# @File : test.py
# @Software : PyCharm

import cv2
import warnings

from src.anti_spoof_predict import Detection

warnings.filterwarnings('ignore')


def check_image(image):
    return True


def test(image, model_dir, device_id):

    model_test = Detection()

    image = cv2.resize(image, (300, 300))

    if not check_image(image):
        return 0

    image_bbox = model_test.get_bbox(image)

    if image_bbox is None:
        return 0

    return 1