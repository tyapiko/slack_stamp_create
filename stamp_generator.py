"""
Slackスタンプ画像生成モジュール
"""
from PIL import Image, ImageDraw, ImageFont
import io
from typing import Tuple
import random


class StampGenerator:
    """スタンプ画像を生成するクラス"""

    # Slackスタンプの推奨サイズ
    STAMP_SIZE = (512, 512)

    # きれいな色合いのカラーパレット
    COLOR_PALETTES = [
        {
            'bg': (255, 107, 107),  # 明るい赤
            'text': (255, 255, 255),  # 白
            'border': (220, 88, 88)
        },
        {
            'bg': (78, 205, 196),  # ターコイズ
            'text': (255, 255, 255),
            'border': (64, 180, 172)
        },
        {
            'bg': (255, 195, 0),  # 黄色
            'text': (51, 51, 51),  # 濃いグレー
            'border': (220, 165, 0)
        },
        {
            'bg': (108, 92, 231),  # 紫
            'text': (255, 255, 255),
            'border': (88, 74, 200)
        },
        {
            'bg': (255, 121, 198),  # ピンク
            'text': (255, 255, 255),
            'border': (220, 100, 170)
        },
        {
            'bg': (87, 204, 153),  # ミントグリーン
            'text': (255, 255, 255),
            'border': (70, 180, 130)
        },
        {
            'bg': (255, 159, 64),  # オレンジ
            'text': (255, 255, 255),
            'border': (220, 135, 50)
        },
        {
            'bg': (99, 179, 237),  # 水色
            'text': (255, 255, 255),
            'border': (80, 150, 210)
        },
    ]

    def __init__(self):
        """初期化"""
        pass

    def _get_font_size(self, lines: list, max_width: int, max_height: int, font_path: str) -> int:
        """
        テキストが収まる最大のフォントサイズを計算

        Args:
            lines: 表示する行のリスト
            max_width: 最大幅
            max_height: 最大高さ
            font_path: フォントファイルのパス

        Returns:
            フォントサイズ
        """
        # 最長行を取得
        max_line_length = max(len(line) for line in lines)

        # 行数に応じた基本サイズ（さらに大きく設定）
        if len(lines) == 1:
            if max_line_length <= 2:
                base_size = 280
            elif max_line_length <= 4:
                base_size = 220
            elif max_line_length <= 6:
                base_size = 180
            else:
                base_size = 140
        elif len(lines) == 2:
            if max_line_length <= 3:
                base_size = 180
            elif max_line_length <= 5:
                base_size = 150
            else:
                base_size = 120
        else:
            if max_line_length <= 3:
                base_size = 140
            else:
                base_size = 110

        # 実際にフォントをロードしてサイズを調整
        for font_size in range(base_size, 60, -5):
            try:
                font = ImageFont.truetype(font_path, font_size)

                # すべての行がmax_widthに収まるかチェック
                all_fit = True
                for line in lines:
                    # 仮のdrawオブジェクトを作成してテキストサイズを測定
                    temp_img = Image.new('RGB', (1, 1))
                    temp_draw = ImageDraw.Draw(temp_img)
                    bbox = temp_draw.textbbox((0, 0), line, font=font)
                    text_width = bbox[2] - bbox[0]

                    if text_width > max_width:
                        all_fit = False
                        break

                # 総高さもチェック
                line_height = font_size * 1.2
                total_height = line_height * len(lines)

                if all_fit and total_height <= max_height:
                    return font_size
            except:
                continue

        return 70  # 最小フォントサイズを70に引き上げ

    def _split_text(self, text: str) -> list:
        """
        テキストを適切に改行

        Args:
            text: 入力テキスト

        Returns:
            行のリスト
        """
        # 改行コードがある場合はそれに従う
        if '\n' in text or '\\n' in text:
            # \\nを実際の改行コードに変換
            text = text.replace('\\n', '\n')
            lines = text.split('\n')
            # 空行を除去
            return [line.strip() for line in lines if line.strip()]

        # 改行コードがない場合は自動分割
        # 4文字以下ならそのまま
        if len(text) <= 4:
            return [text]

        # 5-8文字なら半分に
        if len(text) <= 8:
            mid = len(text) // 2
            return [text[:mid], text[mid:]]

        # 9文字以上なら3行に
        third = len(text) // 3
        return [text[:third], text[third:third*2], text[third*2:]]

    def generate(self, text: str, color_index: int = None) -> bytes:
        """
        スタンプ画像を生成

        Args:
            text: スタンプに表示するテキスト
            color_index: カラーパレットのインデックス（Noneの場合はランダム）

        Returns:
            PNG画像のバイトデータ
        """
        if not text:
            raise ValueError("テキストを入力してください")

        # カラーパレットを選択
        if color_index is None:
            color_index = random.randint(0, len(self.COLOR_PALETTES) - 1)
        else:
            color_index = color_index % len(self.COLOR_PALETTES)

        palette = self.COLOR_PALETTES[color_index]

        # 画像を作成
        img = Image.new('RGBA', self.STAMP_SIZE, (255, 255, 255, 0))
        draw = ImageDraw.Draw(img)

        # 角丸四角形を描画（背景）- マージンをほぼゼロに
        margin = 5
        corner_radius = 40
        self._draw_rounded_rectangle(
            draw,
            [(margin, margin), (self.STAMP_SIZE[0] - margin, self.STAMP_SIZE[1] - margin)],
            corner_radius,
            fill=palette['bg'],
            outline=palette['border'],
            width=8
        )

        # テキストを分割
        lines = self._split_text(text)

        # システムフォントを使用（日本語対応）
        font_path = None
        try:
            # Windows
            font_path = "msgothic.ttc"
            ImageFont.truetype(font_path, 10)  # テスト
        except:
            try:
                # Windows (別のフォント)
                font_path = "meiryo.ttc"
                ImageFont.truetype(font_path, 10)  # テスト
            except:
                try:
                    # Mac
                    font_path = "/System/Library/Fonts/ヒラギノ角ゴシック W4.ttc"
                    ImageFont.truetype(font_path, 10)  # テスト
                except:
                    # デフォルトフォント
                    font_path = None

        # フォントサイズを計算（マージンを小さくして文字領域を最大化）
        max_width = self.STAMP_SIZE[0] - margin * 2 - 30
        max_height = self.STAMP_SIZE[1] - margin * 2 - 30

        if font_path:
            font_size = self._get_font_size(lines, max_width, max_height, font_path)
            font = ImageFont.truetype(font_path, font_size)
        else:
            font_size = 40
            font = ImageFont.load_default()

        # テキストを中央に描画
        line_height = int(font_size * 1.2)
        total_height = line_height * len(lines)
        y_offset = (self.STAMP_SIZE[1] - total_height) // 2

        for i, line in enumerate(lines):
            # テキストのバウンディングボックスを取得
            bbox = draw.textbbox((0, 0), line, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]

            # 中央に配置
            x = (self.STAMP_SIZE[0] - text_width) // 2
            y = y_offset + i * line_height

            # テキストを描画（太字効果のため少しずらして複数回描画）
            for offset_x in [-3, -2, -1, 0, 1, 2, 3]:
                for offset_y in [-3, -2, -1, 0, 1, 2, 3]:
                    draw.text((x + offset_x, y + offset_y), line, font=font, fill=palette['text'])

        # PNG形式でバイトデータに変換
        img_byte_arr = io.BytesIO()
        img.save(img_byte_arr, format='PNG')
        img_byte_arr.seek(0)

        return img_byte_arr.getvalue()

    def _draw_rounded_rectangle(self, draw, coords, corner_radius, fill=None, outline=None, width=1):
        """
        角丸四角形を描画

        Args:
            draw: ImageDrawオブジェクト
            coords: [(x1, y1), (x2, y2)]
            corner_radius: 角の半径
            fill: 塗りつぶし色
            outline: 枠線の色
            width: 枠線の幅
        """
        x1, y1 = coords[0]
        x2, y2 = coords[1]

        # 角丸四角形を描画
        draw.rounded_rectangle(
            [x1, y1, x2, y2],
            radius=corner_radius,
            fill=fill,
            outline=outline,
            width=width
        )

    def get_color_palette_count(self) -> int:
        """
        利用可能なカラーパレット数を取得

        Returns:
            カラーパレット数
        """
        return len(self.COLOR_PALETTES)
