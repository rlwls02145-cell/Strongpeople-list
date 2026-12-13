#!/usr/bin/env python3
"""Brand/account-only block mosaic for insight captures.

Numbers area (조회·도달·좋아요·댓글·공유·저장·프로필 방문) is never touched.
Usage:
  python3 tools/mosaic_insights.py --check   -> writes tools/_mosaic_preview/mark-*.png with red boxes
  python3 tools/mosaic_insights.py --apply   -> writes the mosaic into assets/img/insights/

주의: 원본을 덮어쓴다. 되돌릴 때는 git checkout -- assets/img/insights/ 로 복원한 뒤 다시 실행한다.
"""
import sys, os
from PIL import Image, ImageDraw

BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'img', 'insights')
WORK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '_mosaic_preview')

# (x1, y1, x2, y2) boxes per file — brand logo / brand name / account handle only
BOXES = {
 'insight-01.png': [
    (0, 0, 806, 50),        # 상단 게시물 제목줄 (브랜드 카피·썸네일)
    (643, 128, 742, 158),   # @daily.all_ 핸들
    (615, 158, 865, 412),   # 게시물 크리에이티브 (무신사 무진장)
    (613, 412, 868, 620),   # 캡션·댓글 (핸들 + 브랜드 해시태그)
 ],
 'insight-02.jpg': [
    (322, 196, 382, 222),   # CANMAKE 각인
    (350, 370, 404, 408),   # CANMAKE 제품 라벨
    (316, 456, 436, 500),   # '캔메이크' 배너 문구
 ],
 'insight-03.png': [
    (0, 0, 840, 42),        # 상단 제목줄
    (643, 126, 742, 156),   # @daily.all_
    (610, 150, 865, 404),   # 크리에이티브 (Merci Mercredi)
    (613, 404, 868, 486),   # 캡션 (핸들)
 ],
 'insight-04.jpg': [
    (398, 266, 508, 352),   # daiso 로고
    (303, 443, 577, 484),   # '다이소 뷰티 총정리편'
    (478, 313, 528, 342),   # True LAB 제품 라벨
 ],
 'insight-05.png': [
    (0, 0, 840, 48),        # 상단 제목줄 (@29cm)
    (643, 136, 752, 162),   # @kkotbun_beauty
    (613, 428, 868, 608),   # 캡션·계정태그 (@29cm.official 외)
 ],
 'insight-06.png': [
    (0, 0, 845, 45),        # 상단 제목줄
    (643, 133, 742, 159),   # @daily.all_
    (615, 156, 865, 402),   # 크리에이티브 (두끼)
    (613, 410, 868, 668),   # 캡션·댓글 (#두끼)
 ],
 'insight-07.jpg': [
    (344, 222, 380, 252),   # fresh 라벨
    (420, 195, 452, 266),   # CLEAN 라벨
    (505, 238, 550, 262),   # coco 라벨
    (325, 318, 365, 342),   # Angel 라벨
    (495, 330, 525, 350),   # Good Faith 라벨
    (315, 450, 412, 492),   # '올영' (올리브영) 배너 문구
 ],
 'insight-08.jpg': [
    (475, 366, 510, 392),   # Dove 로고
    (346, 461, 428, 502),   # '올영' (올리브영) 배너 문구
 ],
 'insight-09.png': [
    (0, 0, 836, 45),        # 상단 제목줄
    (643, 131, 740, 157),   # @daily.all_
    (613, 432, 868, 472),   # 캡션 (핸들)
 ],
 'insight-10.png': [
    (0, 0, 836, 45),        # 상단 제목줄
    (643, 131, 740, 158),   # @daily.all_
    (615, 160, 865, 212),   # 크리에이티브 상단 (OLIVE YOUNG)
    (613, 432, 868, 475),   # 캡션 (핸들)
 ],
}
BLOCK = 18


def pixelate(im, box, block=BLOCK):
    x1, y1, x2, y2 = [int(v) for v in box]
    x1 = max(0, x1); y1 = max(0, y1)
    x2 = min(im.width, x2); y2 = min(im.height, y2)
    if x2 <= x1 or y2 <= y1:
        return
    reg = im.crop((x1, y1, x2, y2))
    w, h = reg.size
    small = reg.resize((max(1, w // block), max(1, h // block)), Image.BOX)
    im.paste(small.resize((w, h), Image.NEAREST), (x1, y1))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else '--check'
    for fn, boxes in BOXES.items():
        path = os.path.join(BASE, fn)
        im = Image.open(path)
        has_alpha = im.mode in ('RGBA', 'LA') or (im.mode == 'P' and 'transparency' in im.info)
        im = im.convert('RGBA' if has_alpha else 'RGB')
        if mode == '--check':
            m = im.copy()
            d = ImageDraw.Draw(m)
            for b in boxes:
                d.rectangle(b, outline=(255, 0, 0), width=3)
            out = os.path.join(WORK, 'mark-' + os.path.splitext(fn)[0] + '.png')
            m.convert('RGB').save(out)
            print('marked', out)
        else:
            for b in boxes:
                pixelate(im, b)
            fmt = 'PNG' if fn.lower().endswith('.png') else 'JPEG'
            if fmt == 'JPEG':
                im.convert('RGB').save(path, fmt, quality=92, optimize=True)
            else:
                im.save(path, fmt, optimize=True)
            print('mosaicked', path)


if __name__ == '__main__':
    main()
