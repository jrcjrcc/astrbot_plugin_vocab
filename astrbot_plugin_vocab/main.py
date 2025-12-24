from astrbot.api.event import filter, AstrMessageEvent
from astrbot.api.star import Context, Star, register
from astrbot.api import logger
from typing import List, Dict, Optional
import random

@register("vocabulary", "单词学习", "单词学习插件，支持词卡、加题库、减题库、听写和查答案功能", "1.1.0", "https://example.com")
class VocabularyPlugin(Star):
    def __init__(self, context: Context):
        super().__init__(context)
        
        # 单词题库列表
        self.vocab_database: List[Dict[str, str]] = []
        
        # 存储当前操作的单词（用于加题库和查答案）
        self.current_word: Optional[Dict[str, str]] = None
        
        # 内置初始单词示例
        self.default_words = [
            # -------------- 原有100个生活高频名词 --------------
            {
                "word": "朝ごはん（あさごはん）",
                "definition": "早餐",
                "example": "毎朝、朝ごはんを食べてから仕事に行きます。"
            },
            {
                "word": "晩ごはん（ばんごはん）",
                "definition": "晚餐",
                "example": "家族と一緒に晩ごはんを食べるのが楽しみです。"
            },
            {
                "word": "ランチ",
                "definition": "午餐（西式）",
                "example": "今日のランチはカレーライスにしました。"
            },
            {
                "word": "歯ブラシ（はブラシ）",
                "definition": "牙刷",
                "example": "毎日寝る前に歯ブラシで歯を磨きます。"
            },
            {
                "word": "歯磨き粉（はみがきこ）",
                "definition": "牙膏",
                "example": "歯磨き粉を買い忘れたので、スーパーに寄ります。"
            },
            {
                "word": "石鹸（せっけん）",
                "definition": "肥皂",
                "example": "手を洗う時は石鹸を使ってください。"
            },
            {
                "word": "シャンプー",
                "definition": "洗发水",
                "example": "シャンプーがなくなったので、新しいのを購入しました。"
            },
            {
                "word": "コンディショナー",
                "definition": "护发素",
                "example": "髪が乾きやすいので、シャンプーの後にコンディショナーを使います。"
            },
            {
                "word": "タオル",
                "definition": "毛巾",
                "example": "風呂上がりにタオルで体を拭きます。"
            },
            {
                "word": "ハンカチ",
                "definition": "手帕",
                "example": "汗を拭くためにハンカチをバッグに入れておきます。"
            },
            {
                "word": "靴下（くつした）",
                "definition": "袜子",
                "example": "靴下が破れたので、新しいのを買いました。"
            },
            {
                "word": "靴（くつ）",
                "definition": "鞋子",
                "example": "新しい靴を買って、歩きやすくなりました。"
            },
            {
                "word": "上着（うわぎ）",
                "definition": "外衣",
                "example": "外は寒いので、上着を着て出かけましょう。"
            },
            {
                "word": "ズボン",
                "definition": "裤子",
                "example": "このズボンはサイズが大きすぎます。"
            },
            {
                "word": "スカート",
                "definition": "裙子",
                "example": "夏はスカートを着ると涼しいです。"
            },
            {
                "word": "シャツ",
                "definition": "衬衫",
                "example": "仕事の時は白いシャツを着用します。"
            },
            {
                "word": "Tシャツ",
                "definition": "T恤",
                "example": "休日はTシャツとジーンズで過ごします。"
            },
            {
                "word": "パンツ",
                "definition": "内裤/短裤",
                "example": "スポーツ用のパンツを買いました。"
            },
            {
                "word": "ブラジャー",
                "definition": "文胸",
                "example": "ブラジャーはサイズが合うものを選びましょう。"
            },
            {
                "word": "帽子（ぼうし）",
                "definition": "帽子",
                "example": "日差しが強いので、帽子をかぶって外出します。"
            },
            {
                "word": "マスク",
                "definition": "口罩",
                "example": "風邪をひいたので、外出時にマスクを着用します。"
            },
            {
                "word": "眼鏡（めがね）",
                "definition": "眼镜",
                "example": "眼鏡を忘れたので、本が読めません。"
            },
            {
                "word": "時計（とけい）",
                "definition": "手表/钟表",
                "example": "時計の電池が切れたので、交換しました。"
            },
            {
                "word": "財布（さいふ）",
                "definition": "钱包",
                "example": "財布を落としたので、警察に届けました。"
            },
            {
                "word": "キーホルダー",
                "definition": "钥匙扣",
                "example": "旅行で買ったキーホルダーを鍵に付けています。"
            },
            {
                "word": "鍵（かぎ）",
                "definition": "钥匙",
                "example": "玄関の鍵をなくして、困っています。"
            },
            {
                "word": "携帯電話（けいたいでんわ）",
                "definition": "手机",
                "example": "携帯電話の電池が少ないので、充電します。"
            },
            {
                "word": "スマホ",
                "definition": "智能手机",
                "example": "スマホで写真を撮って、友達に送りました。"
            },
            {
                "word": "充電器（じゅうでんき）",
                "definition": "充电器",
                "example": "スマホの充電器を家に忘れてしまいました。"
            },
            {
                "word": "イヤホン",
                "definition": "耳机",
                "example": "電車の中でイヤホンで音楽を聴いています。"
            },
            {
                "word": "パソコン",
                "definition": "电脑",
                "example": "パソコンでレポートを作成しています。"
            },
            {
                "word": "ノートパソコン",
                "definition": "笔记本电脑",
                "example": "ノートパソコンは持ち運びが便利です。"
            },
            {
                "word": "テレビ",
                "definition": "电视",
                "example": "夜はテレビを見ながらリラックスします。"
            },
            {
                "word": "冷蔵庫（れいぞうこ）",
                "definition": "冰箱",
                "example": "冷蔵庫に果物を入れておきました。"
            },
            {
                "word": "電子レンジ（でんしレンジ）",
                "definition": "微波炉",
                "example": "弁当を電子レンジで温めて食べます。"
            },
            {
                "word": "コンロ",
                "definition": "炉灶",
                "example": "コンロでお湯を沸かして、紅茶を入れます。"
            },
            {
                "word": "鍋（なべ）",
                "definition": "锅",
                "example": "冬は鍋でしゃぶしゃぶを食べるのが好きです。"
            },
            {
                "word": "フライパン",
                "definition": "平底锅",
                "example": "フライパンで卵を炒めました。"
            },
            {
                "word": "お椀（おわん）",
                "definition": "碗",
                "example": "味噌汁をお椀に入れて出します。"
            },
            {
                "word": "コップ",
                "definition": "杯子",
                "example": "コップに水を注いで飲みます。"
            },
            {
                "word": "箸（はし）",
                "definition": "筷子",
                "example": "日本では食事に箸を使います。"
            },
            {
                "word": "スプーン",
                "definition": "勺子",
                "example": "スープを食べる時はスプーンを使います。"
            },
            {
                "word": "フォーク",
                "definition": "叉子",
                "example": "パスタを食べる時はフォークを使います。"
            },
            {
                "word": "ナイフ",
                "definition": "刀",
                "example": "肉を切る時はナイフを使います。"
            },
            {
                "word": "まな板（まないた）",
                "definition": "砧板",
                "example": "まな板で野菜を切ります。"
            },
            {
                "word": "包丁（ほうちょう）",
                "definition": "菜刀",
                "example": "包丁は鋭いので、使う時は注意してください。"
            },
            {
                "word": "洗剤（せんざい）",
                "definition": "洗涤剂",
                "example": "食器を洗う時は洗剤を少し使います。"
            },
            {
                "word": "食器洗い機（しょっきあらいき）",
                "definition": "洗碗机",
                "example": "食器洗い機があると、家事が楽になります。"
            },
            {
                "word": "洗濯機（せんたくき）",
                "definition": "洗衣机",
                "example": "週に3回洗濯機で洗濯をします。"
            },
            {
                "word": "乾燥機（かんそうき）",
                "definition": "烘干机",
                "example": "雨の日は乾燥機で洗濯物を乾かします。"
            },
            {
                "word": "洗濯バサミ（せんたくバサミ）",
                "definition": "晾衣夹",
                "example": "洗濯物を干す時は洗濯バサミを使います。"
            },
            {
                "word": "ハンガー",
                "definition": "衣架",
                "example": "シャツはハンガーに掛けて保管します。"
            },
            {
                "word": "布団（ふとん）",
                "definition": "被子",
                "example": "冬は厚い布団を掛けて寝ます。"
            },
            {
                "word": "枕（まくら）",
                "definition": "枕头",
                "example": "柔らかい枕で寝ると寝心地が良いです。"
            },
            {
                "word": "ベッド",
                "definition": "床",
                "example": "ベッドで本を読んでから寝ます。"
            },
            {
                "word": "椅子（いす）",
                "definition": "椅子",
                "example": "テーブルの前に椅子を置きました。"
            },
            {
                "word": "テーブル",
                "definition": "桌子",
                "example": "テーブルの上に本とコップを置いています。"
            },
            {
                "word": "ソファー",
                "definition": "沙发",
                "example": "ソファーに座ってテレビを見ます。"
            },
            {
                "word": "本棚（ほんだな）",
                "definition": "书架",
                "example": "本棚にたくさんの本を収納しています。"
            },
            {
                "word": "本（ほん）",
                "definition": "书",
                "example": "休日は家で本を読むのが趣味です。"
            },
            {
                "word": "雑誌（ざっし）",
                "definition": "杂志",
                "example": "コンビニでファッションの雑誌を買いました。"
            },
            {
                "word": "新聞（しんぶん）",
                "definition": "报纸",
                "example": "朝食時に新聞を読んでニュースを知ります。"
            },
            {
                "word": "筆記用具（ひっきようぐ）",
                "definition": "书写工具",
                "example": "試験の時は筆記用具を忘れずに持って行きます。"
            },
            {
                "word": "鉛筆（えんぴつ）",
                "definition": "铅笔",
                "example": "鉛筆でノートにメモを取ります。"
            },
            {
                "word": "ペン",
                "definition": "笔",
                "example": "署名する時は黒いペンを使います。"
            },
            {
                "word": "消しゴム（けしゴム）",
                "definition": "橡皮",
                "example": "字を間違えたので、消しゴムで消しました。"
            },
            {
                "word": "定規（じょうぎ）",
                "definition": "尺子",
                "example": "直線を引く時は定規を使います。"
            },
            {
                "word": "ノート",
                "definition": "笔记本",
                "example": "授業中はノートに重要な点を書き留めます。"
            },
            {
                "word": "クリップ",
                "definition": "夹子",
                "example": "紙をまとめるためにクリップを使います。"
            },
            {
                "word": "ゴミ箱（ゴミばこ）",
                "definition": "垃圾桶",
                "example": "不要な紙はゴミ箱に捨ててください。"
            },
            {
                "word": "袋（ふくろ）",
                "definition": "袋子",
                "example": "買い物の時は布製の袋を持って行きます。"
            },
            {
                "word": "プラスチック袋（プラスチックふくろ）",
                "definition": "塑料袋",
                "example": "プラスチック袋は環境に悪いので、使い回します。"
            },
            {
                "word": "紙袋（かみぶくろ）",
                "definition": "纸袋",
                "example": "紙袋はリサイクルができます。"
            },
            {
                "word": "傘（かさ）",
                "definition": "伞",
                "example": "雨が降ってきたので、傘を持って出かけます。"
            },
            {
                "word": "雨合羽（あまがわ）",
                "definition": "雨衣",
                "example": "自転車で通勤する時は雨合羽を着用します。"
            },
            {
                "word": "傘立て（かさたて）",
                "definition": "伞架",
                "example": "玄関に傘立てを置いて、傘を立てておきます。"
            },
            {
                "word": "鏡（かがみ）",
                "definition": "镜子",
                "example": "外出前に鏡で身なりを整えます。"
            },
            {
                "word": "化粧品（けしょうひん）",
                "definition": "化妆品",
                "example": "母は毎朝化粧品を使って化粧をします。"
            },
            {
                "word": "リップクリーム",
                "definition": "润唇膏",
                "example": "冬は唇が乾くので、リップクリームを塗ります。"
            },
            {
                "word": "ファンデーション",
                "definition": "粉底",
                "example": "ファンデーションを塗ると肌の調子が良く見えます。"
            },
            {
                "word": "口紅（くちべに）",
                "definition": "口红",
                "example": "口紅の色を変えると、印象が変わります。"
            },
            {
                "word": "歯医者（はいしゃ）",
                "definition": "牙医",
                "example": "歯が痛いので、歯医者に行きます。"
            },
            {
                "word": "医者（いしゃ）",
                "definition": "医生",
                "example": "風邪が治らないので、医者に診てもらいます。"
            },
            {
                "word": "薬（くすり）",
                "definition": "药",
                "example": "医者からもらった薬を毎食後に飲みます。"
            },
            {
                "word": "体温計（たいおんけい）",
                "definition": "体温计",
                "example": "熱があるかどうか、体温計で測ります。"
            },
            {
                "word": "包帯（ほうたい）",
                "definition": "绷带",
                "example": "指を切ったので、包帯で巻きました。"
            },
            {
                "word": "絆創膏（ばんそうこう）",
                "definition": "创可贴",
                "example": "小さなけがには絆創膏を貼ります。"
            },
            {
                "word": "ゴム手袋（ゴムてぶくろ）",
                "definition": "橡胶手套",
                "example": "掃除する時はゴム手袋をはめます。"
            },
            {
                "word": "ゴーグル",
                "definition": "护目镜",
                "example": "水泳の時はゴーグルを着用します。"
            },
            {
                "word": "手袋（てぶくろ）",
                "definition": "手套",
                "example": "冬は手袋をはめて外出します。"
            },
            {
                "word": "靴べら（くつべら）",
                "definition": "鞋拔子",
                "example": "靴を履く時は靴べらを使うと楽です。"
            },
            {
                "word": "玄関（げんかん）",
                "definition": "玄关",
                "example": "玄関で靴を脱いで家に入ります。"
            },
            {
                "word": "トイレ",
                "definition": "厕所",
                "example": "トイレの掃除は毎日します。"
            },
            {
                "word": "浴室（よくしつ）",
                "definition": "浴室",
                "example": "毎晩浴室でシャワーを浴びます。"
            },
            {
                "word": "キッチン",
                "definition": "厨房",
                "example": "キッチンで毎日料理を作ります。"
            },
            {
                "word": "リビング",
                "definition": "客厅",
                "example": "リビングで家族と話をします。"
            },
            {
                "word": "寝室（しんしつ）",
                "definition": "卧室",
                "example": "寝室は静かな場所にしています。"
            },
            {
                "word": "庭（にわ）",
                "definition": "院子",
                "example": "庭に花を植えています。"
            },
            {
                "word": "ベランダ",
                "definition": "阳台",
                "example": "ベランダに洗濯物を干します。"
            },
            {
                "word": "エレベーター",
                "definition": "电梯",
                "example": "荷物が多いので、エレベーターを使います。"
            },
            # -------------- 新增50个生活高频形容词 --------------
            {
                "word": "嬉しい（うれしい）",
                "definition": "开心的、高兴的",
                "example": "友達からプレゼントをもらって、嬉しいです。"
            },
            {
                "word": "悲しい（かなしい）",
                "definition": "悲伤的、难过的",
                "example": "ペットが亡くなって、悲しいです。"
            },
            {
                "word": "楽しい（たのしい）",
                "definition": "愉快的、有趣的",
                "example": "家族との旅行はとても楽しいです。"
            },
            {
                "word": "寂しい（さびしい）",
                "definition": "寂寞的、孤单的",
                "example": "一人暮らしは時々寂しいです。"
            },
            {
                "word": "忙しい（いそがしい）",
                "definition": "忙碌的、繁忙的",
                "example": "仕事が多くて、毎日忙しいです。"
            },
            {
                "word": "暇な（ひまな）",
                "definition": "空闲的、没事的",
                "example": "週末は暇なので、映画を見に行きます。"
            },
            {
                "word": "暑い（あつい）",
                "definition": "热的、炎热的",
                "example": "夏の東京はとても暑いです。"
            },
            {
                "word": "寒い（さむい）",
                "definition": "冷的、寒冷的",
                "example": "冬の朝は外が寒いです。"
            },
            {
                "word": "暖かい（あたたかい）",
                "definition": "温暖的、暖和的",
                "example": "春の日差しは暖かいです。"
            },
            {
                "word": "涼しい（すずしい）",
                "definition": "凉爽的、凉快的",
                "example": "秋の夜は涼しくて寝やすいです。"
            },
            {
                "word": "美味しい（おいしい）",
                "definition": "好吃的、美味的",
                "example": "この寿司はとても美味しいです。"
            },
            {
                "word": "まずい",
                "definition": "难吃的、不好的",
                "example": "この料理は味がまずいです。"
            },
            {
                "word": "高い（たかい）",
                "definition": "高的、贵的",
                "example": "このビルは東京で一番高いです。"
            },
            {
                "word": "低い（ひくい）",
                "definition": "低的、便宜的",
                "example": "このテーブルは子供用で低いです。"
            },
            {
                "word": "大きい（おおきい）",
                "definition": "大的、巨大的",
                "example": "象の体はとても大きいです。"
            },
            {
                "word": "小さい（ちいさい）",
                "definition": "小的、微小的",
                "example": "生まれたばかりの子猫は小さいです。"
            },
            {
                "word": "重い（おもい）",
                "definition": "重的、沉重的",
                "example": "このスーツケースは荷物が多くて重いです。"
            },
            {
                "word": "軽い（かるい）",
                "definition": "轻的、轻松的",
                "example": "このバッグは素材が良くて軽いです。"
            },
            {
                "word": "速い（はやい）",
                "definition": "快的、迅速的",
                "example": "新幹線はとても速いです。"
            },
            {
                "word": "遅い（おそい）",
                "definition": "慢的、晚的",
                "example": "今朝のバスは事故で遅いです。"
            },
            {
                "word": "長い（ながい）",
                "definition": "长的、长久的",
                "example": "この川は日本で一番長いです。"
            },
            {
                "word": "短い（みじかい）",
                "definition": "短的、短暂的",
                "example": "休みの時間は短いです。"
            },
            {
                "word": "強い（つよい）",
                "definition": "强的、厉害的",
                "example": "彼はスポーツが得意で体が強いです。"
            },
            {
                "word": "弱い（よわい）",
                "definition": "弱的、虚弱的",
                "example": "風邪をひいて体が弱いです。"
            },
            {
                "word": "清潔な（せいけつな）",
                "definition": "干净的、清洁的",
                "example": "このレストランは清潔で人気があります。"
            },
            {
                "word": "汚い（きたない）",
                "definition": "脏的、污秽的",
                "example": "公園のゴミ箱の周りが汚いです。"
            },
            {
                "word": "明るい（あかるい）",
                "definition": "明亮的、开朗的",
                "example": "この部屋は窓が多くて明るいです。"
            },
            {
                "word": "暗い（くらい）",
                "definition": "暗的、阴沉的",
                "example": "夜の山道は暗くて怖いです。"
            },
            {
                "word": "静かな（しずかな）",
                "definition": "安静的、平静的",
                "example": "図書館はいつも静かです。"
            },
            {
                "word": "騒々しい（さわさわしい）",
                "definition": "吵闹的、喧嚣的",
                "example": "祭りの日は町が騒々しいです。"
            },
            {
                "word": "親切な（しんせつな）",
                "definition": "亲切的、热心的",
                "example": "道を聞いたおばさんはとても親切です。"
            },
            {
                "word": "厳しい（きびしい）",
                "definition": "严格的、严厉的",
                "example": "私の会社の上司は厳しいです。"
            },
            {
                "word": "優しい（やさしい）",
                "definition": "温柔的、和善的",
                "example": "母はいつも優しい言葉をかけてくれます。"
            },
            {
                "word": "怖い（こわい）",
                "definition": "可怕的、害怕的",
                "example": "地震が来るのが怖いです。"
            },
            {
                "word": "大丈夫な（だいじょうぶな）",
                "definition": "没关系的、安全的",
                "example": "少しけがですが、大丈夫です。"
            },
            {
                "word": "便利な（べんりな）",
                "definition": "方便的、便利的",
                "example": "スマホの支払いはとても便利です。"
            },
            {
                "word": "不便な（ふべんな）",
                "definition": "不方便的、不便利的",
                "example": "車がないとこの町は不便です。"
            },
            {
                "word": "簡単な（かんたんな）",
                "definition": "简单的、容易的",
                "example": "この料理の作り方は簡単です。"
            },
            {
                "word": "難しい（むずかしい）",
                "definition": "难的、困难的",
                "example": "日本語の漢字は難しいです。"
            },
            {
                "word": "面白い（おもしろい）",
                "definition": "有趣的、有意思的",
                "example": "このアニメはとても面白いです。"
            },
            {
                "word": "つまらない",
                "definition": "无聊的、没意思的",
                "example": "この映画はつまらなくて途中で帰りました。"
            },
            {
                "word": "新しい（あたらしい）",
                "definition": "新的、崭新的",
                "example": "新しいスマホを買いました。"
            },
            {
                "word": "古い（ふるい）",
                "definition": "旧的、古老的",
                "example": "この時計は祖父の古いものです。"
            },
            {
                "word": "綺麗な（きれいな）",
                "definition": "漂亮的、干净的",
                "example": "彼女の部屋はいつも綺麗です。"
            },
            {
                "word": "嫌いな（きらいな）",
                "definition": "讨厌的、不喜欢的",
                "example": "私は納豆が嫌いです。"
            },
            {
                "word": "好きな（すきな）",
                "definition": "喜欢的、喜爱的",
                "example": "私は猫が好きです。"
            },
            {
                "word": "大切な（たいせつな）",
                "definition": "重要的、珍贵的",
                "example": "家族の時間は大切です。"
            },
            {
                "word": "普通な（ふつうな）",
                "definition": "普通的、平常的",
                "example": "私は普通な会社員です。"
            },
            {
                "word": "特別な（とくべつな）",
                "definition": "特别的、特殊的",
                "example": "今日は私の誕生日で特別な日です。"
            },
            # -------------- 新增50个生活高频动词 --------------
            {
                "word": "食べる（たべる）",
                "definition": "吃",
                "example": "毎日三食ご飯を食べます。"
            },
            {
                "word": "飲む（のむ）",
                "definition": "喝、饮",
                "example": "朝、コーヒーを飲みます。"
            },
            {
                "word": "寝る（ねる）",
                "definition": "睡觉、就寝",
                "example": "毎晩10時に寝ます。"
            },
            {
                "word": "起きる（おきる）",
                "definition": "起床、起身",
                "example": "朝6時に起きます。"
            },
            {
                "word": "歩く（あるく）",
                "definition": "走、步行",
                "example": "公園を散歩として歩きます。"
            },
            {
                "word": "走る（はしる）",
                "definition": "跑、奔跑",
                "example": "朝、公園でジョギングとして走ります。"
            },
            {
                "word": "立つ（たつ）",
                "definition": "站立、起身",
                "example": "電車の中で座れないので立ちます。"
            },
            {
                "word": "座る（すわる）",
                "definition": "坐、落座",
                "example": "ソファーに座ってテレビを見ます。"
            },
            {
                "word": "話す（はなす）",
                "definition": "说、说话、交谈",
                "example": "友達と日本語で話します。"
            },
            {
                "word": "聞く（きく）",
                "definition": "听、询问",
                "example": "電車の中で音楽を聞きます。"
            },
            {
                "word": "見る（みる）",
                "definition": "看、观看",
                "example": "夜、テレビを見ながらご飯を食べます。"
            },
            {
                "word": "読む（よむ）",
                "definition": "读、阅读",
                "example": "朝食時に新聞を読みます。"
            },
            {
                "word": "書く（かく）",
                "definition": "写、书写",
                "example": "手紙を日本語で書きます。"
            },
            {
                "word": "消す（けす）",
                "definition": "关掉、擦掉",
                "example": "寝る前にテレビを消します。"
            },
            {
                "word": "開ける（あける）",
                "definition": "打开、开启",
                "example": "朝、窓を開けて空気を入れます。"
            },
            {
                "word": "閉める（しめる）",
                "definition": "关闭、关上",
                "example": "外出する前にドアを閉めます。"
            },
            {
                "word": "入る（はいる）",
                "definition": "进入、加入",
                "example": "玄関で靴を脱いで部屋に入ります。"
            },
            {
                "word": "出る（でる）",
                "definition": "出去、离开",
                "example": "毎朝8時に家から出て仕事に行きます。"
            },
            {
                "word": "買う（かう）",
                "definition": "买、购买",
                "example": "スーパーで食料品を買います。"
            },
            {
                "word": "売る（うる）",
                "definition": "卖、出售",
                "example": "古い本を古本屋に売ります。"
            },
            {
                "word": "持つ（もつ）",
                "definition": "拿、持有、拥有",
                "example": "外出時にバッグを持ちます。"
            },
            {
                "word": "取る（とる）",
                "definition": "取、拿、摘取",
                "example": "本棚から本を取ります。"
            },
            {
                "word": "洗う（あらう）",
                "definition": "洗、清洗",
                "example": "食事の前に手を洗います。"
            },
            {
                "word": "拭く（ふく）",
                "definition": "擦、擦拭",
                "example": "机の上を雑巾で拭きます。"
            },
            {
                "word": "掃除する（そうじする）",
                "definition": "打扫、清扫",
                "example": "毎週日曜日に部屋を掃除します。"
            },
            {
                "word": "洗濯する（せんたくする）",
                "definition": "洗衣服、洗涤",
                "example": "毎日洗濯機で洗濯をします。"
            },
            {
                "word": "料理する（りょうりする）",
                "definition": "做饭、烹饪",
                "example": "晩ごはんを自分で料理します。"
            },
            {
                "word": "待つ（まつ）",
                "definition": "等、等待",
                "example": "駅の前で友達を待ちます。"
            },
            {
                "word": "行く（いく）",
                "definition": "去、前往",
                "example": "明日、学校に行きます。"
            },
            {
                "word": "来る（くる）",
                "definition": "来、到来",
                "example": "友達が明日家に来ます。"
            },
            {
                "word": "帰る（かえる）",
                "definition": "回家、返回",
                "example": "仕事が終わったら家に帰ります。"
            },
            {
                "word": "する",
                "definition": "做、干、进行",
                "example": "毎日日本語の勉強をします。"
            },
            {
                "word": "勉強する（べんきょうする）",
                "definition": "学习、攻读",
                "example": "夜、日本語を勉強します。"
            },
            {
                "word": "働く（はたらく）",
                "definition": "工作、劳动",
                "example": "会社で毎日8時間働きます。"
            },
            {
                "word": "休む（やすむ）",
                "definition": "休息、请假",
                "example": "週末は家で休みます。"
            },
            {
                "word": "旅行する（りょこうする）",
                "definition": "旅行、旅游",
                "example": "夏休みに北海道へ旅行します。"
            },
            {
                "word": "泳ぐ（およぐ）",
                "definition": "游泳、游水",
                "example": "夏、プールで泳ぎます。"
            },
            {
                "word": "歌う（うたう）",
                "definition": "唱歌、歌唱",
                "example": "カラオケで好きな歌を歌います。"
            },
            {
                "word": "踊る（おどる）",
                "definition": "跳舞、舞动",
                "example": "パーティーで友達と踊ります。"
            },
            {
                "word": "撮る（とる）",
                "definition": "拍照、拍摄",
                "example": "旅行先で写真を撮ります。"
            },
            {
                "word": "着る（きる）",
                "definition": "穿（上衣/外套）",
                "example": "仕事の時は白いシャツを着ます。"
            },
            {
                "word": "履く（はく）",
                "definition": "穿（鞋/裤子/袜子）",
                "example": "外出時に靴を履きます。"
            },
            {
                "word": "脱ぐ（ぬぐ）",
                "definition": "脱（衣服/鞋）",
                "example": "玄関で靴を脱ぎます。"
            },
            {
                "word": "借りる（かりる）",
                "definition": "借、借入",
                "example": "図書館から本を借ります。"
            },
            {
                "word": "返す（かえす）",
                "definition": "归还、返还",
                "example": "借りた本を一週間後に返します。"
            },
            {
                "word": "助ける（たすける）",
                "definition": "帮助、救助",
                "example": "困っている友達を助けます。"
            },
            {
                "word": "知る（しる）",
                "definition": "知道、认识",
                "example": "彼の名前を知っています。"
            },
            {
                "word": "忘れる（わすれる）",
                "definition": "忘记、忘掉",
                "example": "鍵を家に忘れました。"
            },
            {
                "word": "探す（さがす）",
                "definition": "找、寻找",
                "example": "落とした財布を探します。"
            },
            {
                "word": "終わる（おわる）",
                "definition": "结束、完结",
                "example": "仕事は毎日18時に終わります。"
            }
        ]

    @filter.command_group("帝皇出逃计划")
    def vocabulary_commands(self):
        """单词学习相关命令"""
        pass

    @vocabulary_commands.command("词卡")
    async def show_word_card(self, event: AstrMessageEvent):
        """显示单词词卡（包含单词、释义和例句）"""
        # 选择单词（优先从用户题库选，没有则从默认词库选）
        if self.vocab_database:
            self.current_word = random.choice(self.default_words)
        elif self.default_words:
            self.current_word = random.choice(self.default_words)
        else:
            yield event.plain_result("没有可用的单词哦~")
            return
        
        # 构建词卡消息
        word_card = (
            f"跟上帝皇的节奏，移民日本喵~\n"
            f"📌 单词: {self.current_word['word']}\n"
            f"📚 释义: {self.current_word['definition']}\n"
            f"✏️ 例句: {self.current_word.get('example', '无例句')}"
        )
        
        yield event.plain_result(word_card)

    @vocabulary_commands.command("加题库")
    async def add_to_database(self, event: AstrMessageEvent):
        """将上一个词卡的单词添加到题库"""
        if not self.current_word:
            yield event.plain_result("请先使用「单词 词卡」获取单词哦~")
            return
            
        # 检查是否已在题库中
        if any(item["word"] == self.current_word["word"] for item in self.vocab_database):
            yield event.plain_result(f"「{self.current_word['word']}」已在题库中~")
            return
            
        # 添加到题库
        self.vocab_database.append({
            "word": self.current_word["word"],
            "definition": self.current_word["definition"],
            "example": self.current_word.get("example", "")
        })
        
        yield event.plain_result(
            f"已添加「{self.current_word['word']}」到题库~ "
            f"当前题库共有 {len(self.vocab_database)} 个单词"
        )

    @vocabulary_commands.command("减题库")
    async def remove_from_database(self, event: AstrMessageEvent):
        """从题库中删除指定单词"""
        if not self.vocab_database:
            yield event.plain_result("题库为空，没有可删除的单词哦~")
            return
            
        # 解析用户输入的目标单词
        plain_text = event.message.extract_plain_text().strip()
        # 命令格式："单词 减题库 目标单词"，提取第三个部分作为目标单词
        parts = plain_text.split()
        if len(parts) < 3:
            yield event.plain_result("请指定要删除的单词，格式：单词 减题库 [单词]")
            return
            
        target_word = parts[2]
        
        # 查找并删除单词
        original_count = len(self.vocab_database)
        self.vocab_database = [item for item in self.vocab_database if item["word"] != target_word]
        
        if len(self.vocab_database) < original_count:
            yield event.plain_result(
                f"已从题库中删除「{target_word}」~ "
                f"当前题库共有 {len(self.vocab_database)} 个单词"
            )
        else:
            yield event.plain_result(f"题库中未找到「{target_word}」，无法删除~")

    @vocabulary_commands.command("听写")
    async def dictation(self, event: AstrMessageEvent):
        """显示单词（用于听写，不含释义和例句）"""
        # 选择单词（优先从用户题库选，没有则从默认词库选）
        if self.vocab_database:
            self.current_word = random.choice(self.vocab_database)
        elif self.default_words:
            self.current_word = random.choice(self.default_words)
        else:
            yield event.plain_result("没有可用的单词哦~")
            return
        
        # 只显示单词
        yield event.plain_result(f"✍️ 听写单词: {self.current_word['word']}")

    @vocabulary_commands.command("查答案")
    async def show_answer(self, event: AstrMessageEvent):
        """显示当前单词的释义"""
        if not self.current_word:
            yield event.plain_result("请先使用「单词 听写」或「单词 词卡」获取单词哦~")
            return
            
        # 显示释义
        yield event.plain_result(f"📚 {self.current_word['word']} 的释义: {self.current_word['definition']}")

    async def terminate(self):
        """插件卸载时清理数据"""
        self.vocab_database.clear()
        self.current_word = None
        logger.info("单词学习插件已卸载")