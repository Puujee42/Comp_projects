# Lab 14 — ангийн бот лигт илгээх бот.  XXXX -> өөрийн оюутны кодоор соль.
BOT_NAME = "Ухаалаг Уучлагч"


def bot_XXXX(my_history, opp_history, rnd):
    # TFT цөм + санамсаргүй бот илрүүлэгч + 10% уучлал. Зөвхөн "C" эсвэл "D" буцаана.
    opp = opp_history
    n = len(opp)
    if n == 0:
        return "C"                                   # эелдэг: түрүүлж урвахгүй

    d_rate = opp.count("D") / n
    # 1) Хариу өгдөг эсэх: өрсөлдөгчийн t-р нүүдэл миний (t-1)-р нүүдэлтэй хэр таарч байна
    agree = sum(opp[t] == my_history[t - 1] for t in range(1, n)) / max(n - 1, 1)
    if n >= 6 and agree < 0.7 and d_rate > 0.3:
        return "D"                                   # санамсаргүй / хариу өгдөггүй бот -> мөлжинө

    # 2) Хариу үйлдэл + уучлал
    if opp[-1] == "D":
        if d_rate < 0.9 and rnd.random() < 0.1:
            return "C"                               # 10%: цуурай гогцоог таслах уучлал
        return "D"                                   # хариу өгнө
    return "C"
