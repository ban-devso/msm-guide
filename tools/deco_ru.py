import re

DECO_RU = {
    "Ambered Thing": "Янтарная штука", "Armillary Sphere": "Армиллярная сфера",
    "Babayag Tower": "Башня Бабаяг", "Barbloo Statue": "Статуя Барблу",
    "Bass String Bridge": "Мост из басовых струн", "Beach Chair": "Пляжное кресло",
    "Beeyoot Tree": "Дерево Бьют", "Bib'leo-Theque": "Библио-тека",
    "Bingo Bango Bongos": "Бонги Бинго-Банго", "Bloofi Tree": "Дерево Блуфи",
    "Blueprint Workshop": "Мастерская чертежей", "Boss Monument": "Памятник Боссу",
    "Bottomless Pit": "Бездонная яма", "Brain Teaser Tome": "Книга головоломок",
    "Campfire": "Костёр", "Carnivorous Cornucopia": "Хищный рог изобилия",
    "Castanevine": "Кастаньетная лоза", "Cave Crystal Teleporter": "Кристальный телепорт",
    "Chokkolit Fountain": "Шоколадный фонтан", "Clover Contraption": "Клеверная машина",
    "Cold Globe": "Снежный шар", "Coldman Colloquy": "Снеговики-болтуны",
    "Confounding Cryptex": "Хитрый криптекс", "Cozee Cabin": "Уютный домик",
    "Creepy Cauldron": "Жуткий котёл", "Crumpler Tree": "Мятое дерево",
    "Cryosanthemum": "Криозантема", "Curious Cultivar": "Любопытный росток",
    "Digger": "Копатель", "Directions to Nowhere": "Указатель в никуда",
    "Dragon Tower": "Драконья башня", "Dragoon Statue": "Статуя Драгуна",
    "Eerie Remains": "Жуткие останки", "Elmenco Stump": "Пень Элменко",
    "Englobulated F.U.M.": "Шар с Ф.У.М.", "Expedition Tent": "Палатка экспедиции",
    "Fire Bush": "Огненный куст", "Fireworks Stand": "Палатка с фейерверками",
    "Flappy Flag": "Флажок на ветру", "Floating Lanterns": "Летающие фонарики",
    "Floating Library": "Летающая библиотека", "Floofy Basket": "Пушистая корзинка",
    "Floofy Nest": "Пушистое гнездо", "Fossil-osaurus": "Окаменелозавр",
    "Freed Thing": "Освобождённая штука", "Frightful Fripperies": "Страшные безделушки",
    "Fuzzle Tree": "Дерево Фаззл", "Gargle-oyle": "Горгулья-полоскунья",
    "Gigantic Metal Shoe": "Огромный железный ботинок", "Gingerbread Bluff": "Пряничный утёс",
    "Ginormous Carrot": "Гигантская морковка", "Givutawai Tree": "Дерево подарков",
    "Glowbe Guise": "Светящийся шар", "Gobbley Inflatable": "Надувной Гобблигорд",
    "Golden Simian": "Золотая обезьянка", "Granular Castle": "Песочный замок",
    "Graven Ghazt": "Статуя Газта", "Greatfruit Tree": "Дерево Большой фрукт",
    "Green Cupcakes": "Зелёные кексы", "Guitree": "Гитарное дерево",
    "Hammock": "Гамак", "Harmonorb Holder": "Подставка для гармонической сферы",
    "Harpsitree": "Арфовое дерево", "Heartstrings Stirring": "Сердечные струны",
    "Helmet Rack": "Стойка для шлемов", "Hollow Log": "Полое бревно",
    "Hot Tub": "Горячая ванна", "Hut of a Thousand Perfumes": "Хижина тысячи ароматов",
    "Innertuba": "Надувная туба", "Inverdigus Cemetery": "Кладбище Инвердигус",
    "Inverdigus Fern": "Папоротник Инвердигус", "Jade Lion": "Нефритовый лев",
    "Jarhead": "Голова в банке", "Kab's Wax": "Воск Каба", "Kaleidoscope": "Калейдоскоп",
    "Lady Calaca": "Леди Калака", "Lamppost": "Фонарный столб",
    "Leafy Sea Dragon": "Морской дракончик", "Little Drummer": "Маленький барабанщик",
    "Luff-Balloons": "Воздушные шарики", "Macho Monument": "Памятник силачу",
    "Magic Envelope": "Волшебный конверт", "Makeshift Altar": "Самодельный алтарь",
    "Meldablend": "Смешивалка", "Miniature Island Complex": "Мини-острова",
    "Monster Scareglowls": "Светящиеся страшилки", "Mount Knottshurr": "Гора Ноттшур",
    "Mountain Morsel": "Горный кусочек", "Multiversal Phabberjay": "Мультивселенская птица",
    "Mystery Like": "Загадочный любимец (зависит от острова)",
    "Oceanic Outpost": "Морская станция", "Ockulo Tree": "Дерево Окуло",
    "Odd-o-Mobile": "Чудо-мобиль", "Optiglowbe": "Оптический шар",
    "Orb of Aklino": "Сфера Аклино", "Oversized Pies": "Огромные пироги",
    "PU System": "Звуковая система", "Peony Wheel": "Колесо из пионов",
    "Piney Tree": "Сосенка", "Pipes of Cicado": "Трубы Цикадо",
    "Plentiful Planter": "Полная клумба", "Pot of Enchanted Coins": "Горшок волшебных монет",
    "Prism Gate Replica": "Копия Призматических врат", "Puffle Tree": "Пушистое дерево",
    "Quaint Outhouse": "Забавный домик", "Razzli Tree": "Дерево Раззли",
    "Reflecting Pool": "Зеркальный пруд", "Rotten Egg": "Тухлое яйцо",
    "Saggle Tree": "Дерево Саггл", "Shrini": "Шрини",
    "Smunk-o-Lantern Patch": "Грядка тыкв-фонарей", "Smunkin Patch": "Тыквенная грядка",
    "Smunkit": "Тыквочка", "Spatial Sapling": "Космический росток",
    "Spurrit Statue": "Статуя Спуррита", "Squeed Statue": "Статуя Сквида",
    "Star Rocks": "Звёздные камни", "Striking Bulbs": "Яркие лампочки",
    "Stritch Skin": "Шкурка Стрича", "Sweetstreamz Tree": "Сладкое дерево",
    "Swurlee Tree": "Дерево Сварли", "Teleportal": "Телепорт",
    "The Thunker": "Думатель", "Thumpies Totem": "Тотем Тампис",
    "Thumpies Totem, Too": "Ещё один тотем Тампис", "Toob": "Труба",
    "Travelers' Sign": "Знак путешественников", "Tree Forte Tower": "Башня-крепость на дереве",
    "Tree Hut": "Домик на дереве", "Trumplite": "Трубный фонарь",
    "Tub Fountain": "Фонтан-ванна", "Versegazing Telescope": "Телескоп звездочёта",
    "Wild Bagpipe": "Дикая волынка", "Wubbox Stockpile": "Склад Уаббоксов",
    "Yaytide Trimmings": "Праздничные украшения", "Yum Yum Tree": "Вкусное дерево",
    "Zuffle Tree": "Дерево Заффл",
}

ORD = {"1st": 1, "2nd": 2, "3rd": 3}


def deco_ru(name):
    if name in DECO_RU:
        return DECO_RU[name]
    m = re.match(r"(\d+)(?:st|nd|rd|th) Anniversary Monument", name)
    if m:
        return f"Памятник {m.group(1)}-летию игры"
    if name.startswith("Star Rocks"):
        return "Звёздные камни"
    return name
