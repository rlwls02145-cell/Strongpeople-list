#!/usr/bin/env python3
"""Brand/handle/face block mosaic for insight captures.

Numbers area (조회·도달·좋아요·댓글·공유·저장·프로필 방문) is never touched — guard() refuses such a box.
원본(모자이크 전)을 별도 폴더에 두고 거기서 읽는다. 이미 모자이크된 파일에 다시 적용하지 않는다.
  python tools/mosaic_insights.py --src <원본폴더> --check   -> 빨간 박스 미리보기를 <원본폴더>/_mark 에 저장
  python tools/mosaic_insights.py --src <원본폴더> --apply   -> assets/img/insights/insight-NN.png 생성
출력은 PNG(무손실)라서 상자 밖 픽셀은 원본과 1px 도 다르지 않다.
"""
import sys, os
from PIL import Image, ImageDraw, ImageChops

BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'img', 'insights')

# (x1, y1, x2, y2) boxes per file — brand word / shop name / account handle / face only
BOXES = {
 'insight-01.png': [
    (36, 6, 73, 43), (129, 6, 234, 26),                      # 제목줄 썸네일 · 브랜드 단어
    (649, 139, 697, 154),                                     # 핸들
    (652, 164, 830, 272), (619, 168, 657, 262), (826, 168, 866, 232),  # 크리에이티브 브랜드 로고
    (637, 322, 744, 347),                                     # 헤드라인 속 브랜드 단어
    (624, 447, 658, 461), (648, 462, 710, 478),               # 캡션 핸들·브랜드
    (590, 532, 615, 558), (590, 572, 608, 594),               # 계정 프로필 그림
    (614, 570, 657, 587), (770, 570, 869, 586), (667, 584, 704, 599),  # 댓글 핸들·해시태그
 ],
 'insight-02.jpg': [
    (324, 198, 376, 238), (470, 276, 522, 296), (350, 372, 412, 402),
    (456, 330, 514, 392),                                     # 원형 컴팩트 각인·라벨
    (312, 459, 433, 496),                                     # 배너 속 브랜드 단어
 ],
 'insight-03.png': [
    (43, 0, 81, 38), (188, 4, 230, 23), (682, 4, 810, 23),
    (657, 133, 703, 149),
    (637, 160, 744, 192), (686, 364, 720, 380),               # 크리에이티브 속 브랜드 단어
    (631, 443, 666, 456), (742, 442, 769, 456),
    (595, 522, 623, 551),
 ],
 'insight-04.jpg': [
    (408, 272, 480, 344), (317, 450, 398, 482),               # 유통사 로고·배너 단어
    (480, 320, 524, 362), (532, 336, 558, 358), (468, 356, 490, 376),  # 제품 라벨
 ],
 'insight-05.png': [
    (43, 6, 81, 43), (296, 8, 424, 25),
    (657, 139, 741, 156),
    (633, 448, 694, 461), (633, 461, 725, 473), (677, 504, 721, 517),
    (633, 538, 709, 588), (672, 595, 701, 608),
    (592, 658, 626, 692),                                     # 댓글 입력칸 인물 얼굴
 ],
 'insight-06.png': [
    (43, 3, 82, 42), (143, 8, 169, 25), (744, 8, 779, 25),
    (658, 137, 705, 153),
    (699, 196, 793, 233), (648, 240, 754, 279),               # 크리에이티브 속 상호·캐릭터명
    (633, 446, 667, 459), (652, 457, 674, 470), (663, 513, 693, 527), (633, 535, 655, 549),
    (658, 580, 688, 594), (633, 625, 689, 639), (712, 647, 770, 663),
 ],
 'insight-07.jpg': [
    (338, 228, 384, 264), (418, 228, 464, 252), (433, 193, 455, 223), (500, 240, 548, 272),
    (329, 321, 378, 356), (487, 327, 528, 358),
    (327, 453, 381, 487),                                     # 배너 속 유통사명
 ],
 'insight-08.jpg': [
    (407, 248, 442, 310), (472, 242, 518, 264), (472, 364, 512, 392),
    (337, 465, 391, 498),
 ],
 'insight-09.png': [
    (39, 4, 76, 43),
    (652, 139, 700, 155),
    (673, 237, 797, 272),                                     # 브랜드명
    (724, 170, 802, 194), (824, 182, 866, 201), (806, 224, 866, 264), (700, 370, 768, 392),  # 배경 상자 로고
    (629, 448, 664, 461), (591, 527, 619, 557),
 ],
 'insight-10.png': [
    (39, 4, 76, 45), (380, 6, 418, 26), (632, 6, 666, 25), (706, 6, 782, 25),
    (653, 140, 700, 156),
    (667, 163, 866, 193),                                     # 매장 간판
    (701, 283, 764, 316),                                     # 헤드라인 속 유통사명
    (629, 448, 662, 461), (688, 462, 708, 476), (591, 527, 619, 558),
 ],
}
BLOCK = 14


def guard(fn, box):
    """숫자 영역을 건드리는 상자는 거부한다."""
    x1, y1, x2, y2 = box
    if fn.endswith('.png'):          # PC 인사이트: 왼쪽 패널이 숫자. 제목줄(y<=45) 또는 오른쪽 미리보기(x>=580)만
        ok = y2 <= 45 or x1 >= 580
    else:                            # 모바일 인사이트: y>=560 아래가 아이콘·숫자
        ok = y2 <= 520
    if not ok:
        raise SystemExit('숫자 영역 상자 거부: %s %s' % (fn, box))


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
    args = sys.argv[1:]
    if '--src' not in args:
        raise SystemExit(__doc__)
    src = args[args.index('--src') + 1]
    apply = '--apply' in args
    mark = os.path.join(src, '_mark')
    os.makedirs(mark, exist_ok=True)
    for fn, boxes in BOXES.items():
        im = Image.open(os.path.join(src, fn))
        im = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB')
        name = os.path.splitext(fn)[0] + '.png'
        for b in boxes:
            guard(fn, b)
        if not apply:
            m = im.copy()
            d = ImageDraw.Draw(m)
            for b in boxes:
                d.rectangle(b, outline=(255, 0, 0), width=2)
            m.convert('RGB').save(os.path.join(mark, name))
            continue
        out = im.copy()
        for b in boxes:
            pixelate(out, b)
        out.save(os.path.join(BASE, name), 'PNG', optimize=True)
        # 상자 밖은 원본과 완전히 같은지 저장본으로 확인
        diff = ImageChops.difference(Image.open(os.path.join(BASE, name)).convert('RGB'), im.convert('RGB'))
        d = ImageDraw.Draw(diff)
        for b in boxes:
            d.rectangle((b[0], b[1], b[2] - 1, b[3] - 1), fill=(0, 0, 0))
        print(name, '상자', len(boxes), '· 상자 밖 변경 픽셀:', 'none' if diff.getbbox() is None else diff.getbbox())


if __name__ == '__main__':
    main()
