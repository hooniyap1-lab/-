#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
중국 쇼핑몰 이미지 번역 테스트 스크립트
이미지 내 중국어 텍스트를 인식하고 한국어로 번역
"""

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import easyocr
from deep_translator import GoogleTranslator
import os

def translate_chinese_to_korean(text):
    """중국어를 한국어로 번역"""
    try:
        translator = GoogleTranslator(source='zh-CN', target='ko')
        result = translator.translate(text)
        return result
    except Exception as e:
        print(f"번역 오류: {e}")
        return text

def detect_and_translate_text(image_path, output_path):
    """이미지에서 중국어 텍스트 감지 및 번역"""

    print("🔍 이미지 로딩 중...")
    # 이미지 로드
    img = cv2.imread(image_path)
    if img is None:
        print(f"❌ 이미지를 로드할 수 없습니다: {image_path}")
        return

    # PIL 이미지로 변환 (한글 폰트 렌더링용)
    pil_img = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil_img)

    print("🔍 OCR 초기화 중... (처음 실행 시 시간이 걸릴 수 있습니다)")
    # EasyOCR 리더 초기화 (중국어 간체)
    reader = easyocr.Reader(['ch_sim'], gpu=False)

    print("📖 텍스트 인식 중...")
    # 텍스트 감지
    results = reader.readtext(image_path)

    print(f"\n✅ {len(results)}개의 텍스트 발견!\n")

    # 각 텍스트 처리
    for idx, (bbox, text, confidence) in enumerate(results):
        print(f"[{idx+1}] 원문: {text} (정확도: {confidence:.2f})")

        # 중국어 → 한국어 번역
        korean_text = translate_chinese_to_korean(text)
        print(f"     번역: {korean_text}\n")

        # 바운딩 박스 좌표
        top_left = tuple(map(int, bbox[0]))
        bottom_right = tuple(map(int, bbox[2]))

        # 원본 텍스트 영역을 흰색으로 덮기
        cv2.rectangle(img, top_left, bottom_right, (255, 255, 255), -1)

        # 한국어 텍스트 추가 (기본 폰트 사용)
        # 실제 배포 시에는 한글 폰트 파일이 필요합니다
        font_size = 20
        try:
            # 시스템에 한글 폰트가 있으면 사용
            font = ImageFont.truetype("/usr/share/fonts/truetype/nanum/NanumGothic.ttf", font_size)
        except:
            # 없으면 기본 폰트
            font = ImageFont.load_default()

        # PIL로 한글 텍스트 그리기
        pil_img = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        draw = ImageDraw.Draw(pil_img)
        draw.text(top_left, korean_text, font=font, fill=(0, 0, 0))

        # 다시 OpenCV 이미지로 변환
        img = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

    # 결과 저장
    cv2.imwrite(output_path, img)
    print(f"✅ 번역된 이미지 저장 완료: {output_path}")

    return results

if __name__ == "__main__":
    input_image = "test_image.png"
    output_image = "test_image_translated.png"

    if not os.path.exists(input_image):
        print(f"❌ 입력 이미지가 없습니다: {input_image}")
    else:
        print("=" * 60)
        print("🇨🇳 중국어 → 🇰🇷 한국어 이미지 번역 테스트")
        print("=" * 60)
        print()

        results = detect_and_translate_text(input_image, output_image)

        print("\n" + "=" * 60)
        print("🎉 완료!")
        print("=" * 60)
