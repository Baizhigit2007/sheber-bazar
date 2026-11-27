"""Дерекқорды демо-деректермен толтыру: python seed.py"""
from app.database import Base, SessionLocal, engine
from app.models import Category, Master, Product, Review, User
from app.security import hash_password

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)
db = SessionLocal()

cats = {s: Category(name=n, slug=s, description=d) for n, s, d in [
    ("Киіз бұйымдар", "felt", "Сырмақ, текемет, киіз үй бұйымдары"),
    ("Керамика", "ceramics", "Қыштан жасалған ыдыс-аяқ"),
    ("Ағаш бұйымдар", "wood", "Ағаштан ойып жасалған бұйымдар мен аспаптар"),
    ("Зергерлік бұйымдар", "jewelry", "Күмістен жасалған әшекейлер"),
    ("Былғары бұйымдар", "leather", "Қолдан тігілген былғары бұйымдар"),
    ("Кесте және тоқыма", "textile", "Кестеленген және тоқылған бұйымдар"),
]}
masters = [
    Master(name="Айгүл Сейітова", city="Көкшетау", bio="Киіз басу өнерімен 15 жыл айналысады, ұлттық өрнектерді қолданады."),
    Master(name="Ержан Тоқтаров", city="Түркістан", bio="Қыш құмыра жасаушы шебер, отбасылық дәстүрді жалғастырушы."),
    Master(name="Бауыржан Қасымов", city="Астана", bio="Ағаш ою шебері, домбыра мен сандық жасайды."),
    Master(name="Сәуле Нұрланқызы", city="Алматы", bio="Зергер, күміс әшекейлерді көне үлгілер бойынша жасайды."),
]
db.add_all(list(cats.values()) + masters)
db.flush()
A, E, B, S = masters

products = [
    ("Сырмақ «Қошқар мүйіз»", "felt", A, "қой жүні", 85000, 3, "syrmak.svg", "Қолмен басылған екі түсті сырмақ, өлшемі 150×220 см. Қошқар мүйіз өрнегімен безендірілген."),
    ("Текемет «Көк аспан»", "felt", A, "қой жүні", 120000, 2, "tekemet.svg", "Табиғи бояумен боялған жүннен басылған текемет. Еденге және қабырғаға ілуге болады."),
    ("Киіз шәркей", "felt", A, "киіз", 9500, 15, "slippers.svg", "Жылы киіз үй аяқкиімі, өлшемдері 36–44. Табаны былғарымен тігілген."),
    ("Киіз ойыншық «Қошақан»", "felt", A, "киіз, мақта", 6500, 20, "toy.svg", "Балаларға арналған қауіпсіз киіз ойыншық, құрғақ киіздеу әдісімен жасалған."),
    ("Керамикалық кесе «Ақ жол»", "ceramics", E, "қызыл қыш, глазурь", 4500, 40, "kese.svg", "Шай ішуге арналған кесе, көлемі 250 мл. Қолмен боялған ою-өрнегі бар."),
    ("Құмыра «Түркістан»", "ceramics", E, "қызыл қыш", 18000, 8, "kumys_jug.svg", "Қымыз бен айранға арналған құмыра, көлемі 1,5 л. Ішкі беті глазурьмен қапталған."),
    ("Ағаш тостаған", "wood", B, "қайың", 7800, 12, "tostagan.svg", "Тұтас қайыңнан ойылған тостаған. Табиғи майлармен өңделген."),
    ("Домбыра «Сарыарқа»", "wood", B, "жаңғақ, шырша", 145000, 2, "dombra.svg", "Концерттік деңгейдегі қолдан жасалған домбыра. Қақпағы шыршадан, шанағы жаңғақтан."),
    ("Ою-өрнекті сандық", "wood", B, "емен, жез", 65000, 4, "sandyk.svg", "Зат сақтауға арналған сандық, қақпағы ойылып, жезбен әшекейленген."),
    ("Күміс білезік «Ақық»", "jewelry", S, "күміс 925, ақық", 38000, 6, "bracelet.svg", "Көне қазақ білезігінің үлгісімен жасалған, ақық тастарымен безендірілген."),
    ("Сырға «Аймоншақ»", "jewelry", S, "күміс 925, маржан", 24000, 10, "syrga.svg", "Жеңіл әрі әсем сырға, маржан моншақтарымен әшекейленген."),
    ("Былғары әмиян", "leather", B, "табиғи былғары", 15000, 18, "wallet.svg", "Қолмен тігілген әмиян, бетіне өрнек басылған. Карточкаларға арналған 6 бөлім."),
    ("Белдік «Батыр»", "leather", B, "былғары, жез", 22000, 7, "belt.svg", "Ұлттық нақыштағы былғары белдік, жез тоғасы бар."),
    ("Кестеленген жастық", "textile", A, "мақта, жібек жіп", 12500, 9, "pillow.svg", "Қолмен кестеленген сәндік жастық тысы, өлшемі 45×45 см."),
]
objs = []
for title, cat, master, material, price, stock, img, desc in products:
    p = Product(title=title, category_id=cats[cat].id, master_id=master.id, material=material, price=price,
                stock=stock, image=f"/static/img/{img}", description=desc)
    db.add(p)
    objs.append(p)

admin = User(email="admin@sheberbazar.kz", full_name="Әкімші", role="admin", hashed_password=hash_password("Admin2026"))
buyer = User(email="aliya@mail.kz", full_name="Әлия Серікқызы", role="buyer", hashed_password=hash_password("Aliya2026"))
buyer2 = User(email="daniyar@mail.kz", full_name="Данияр Қайратұлы", role="buyer", hashed_password=hash_password("Daniyar2026"))
db.add_all([admin, buyer, buyer2])
db.flush()
db.add_all([
    Review(product_id=objs[0].id, user_id=buyer.id, rating=5, text="Өте сапалы сырмақ, түстері суреттегідей. Рахмет шеберге!"),
    Review(product_id=objs[0].id, user_id=buyer2.id, rating=4, text="Әдемі, бірақ жеткізу екі күнге кешікті."),
    Review(product_id=objs[4].id, user_id=buyer.id, rating=5, text="Кесе қолға жақсы жатады, өрнегі нәзік."),
    Review(product_id=objs[7].id, user_id=buyer2.id, rating=5, text="Үні керемет, нағыз шебердің қолынан шыққан домбыра."),
])
db.commit()
print("Демо-деректер жүктелді:", len(objs), "бұйым")
