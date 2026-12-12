# Lab 14 — bot_pvvjee.py: ангийн бот лигт илгээх бот ("Ухаалаг Уучлагч").
#
#   Лигт:  bot_pvvjee(my_history, opp_history, rnd)  ->  ЗӨВХӨН "C" эсвэл "D"
#
# Ямар ч тэгш хэмтэй 2x2 давтагдсан тоглоомд, 1v1 БА олон агентын (N >= 3) үед ажиллана.
#
#   bot = make_bot(game, actions)
#   bot(my_history, opp_history, rnd)  ->  ЗӨВХӨН "C" (хамтрах) эсвэл "D" (урвах)
#
# Тоглоом бүрт аль үйлдэл нь "хамтрах" (C) вэ гэдгийг ашгийн хүснэгтээс автоматаар олно:
# өрсөлдөгчид илүү оноо өгдөг үйлдэл = C, нөгөө нь = D.
#   хоригдлын дилемма: C = C,  D = D
#   уулзвар:           C = Stop (зам тавьж өгөх),  D = Go (түрүүлж гарах)
#   агуулахын робот:   C = Heavy (хамтдаа том ачаа),  D = Small (ганцаараа жижиг ачаа)
# Түүхийг "C"/"D" хэлбэрээр (эсвэл тоглоомын жинхэнэ нэрээр: "Go", "Heavy" ...) өгч болно.
# Симуляц хийхдээ ашгийн хүснэгтийг to_cd(game, actions)-ээр C/D хэлбэрт шилжүүлнэ.
#
# opp_history-г дараах хэлбэрийн аль нь ч байж болно:
#   ["C", "D", ...]                      1v1: нэг өрсөлдөгчийн түүх (хуучин хэлбэр)
#   [["C", "D"], ["D", "D"], ...]        олон агент: өрсөлдөгч бүрийн түүх (list бүр нэг агент)
#   {"bob": ["C", "D"], "ann": [...]}    олон агент: нэртэй өрсөлдөгчид
#   [("C", "D", "C"), ("C", "C", "D")]   олон агент: тойрог бүрийн бусдын нүүдлүүд (tuple бүр нэг тойрог)
# Олон агентын тоглоомд тойрог бүрт хос бүр 2x2 тоглоом тоглож, оноо нь нийлбэр болно гэж үзнэ.
# Бот нэг л нүүдэл сонгох тул бүх өрсөлдөгчийн эсрэг хүлээгдэж буй үр дүнг нэгтгэж шийднэ.


def analyze(game, actions):
    # Ашгийн хүснэгтээс төлөвлөгөө, тогтвортой эсэх, шийтгэл, холимог тэнцвэрийг гаргана.
    A = list(actions)

    def is_nash(a, b):
        pa, pb = game[(a, b)]
        return all(game[(x, b)][0] <= pa for x in A) and all(game[(a, y)][1] <= pb for y in A)

    welfare = {k: sum(v) for k, v in game.items()}
    best_sym = max(A, key=lambda x: welfare[(x, x)])
    best_any = max(game, key=lambda k: welfare[k])
    if welfare[(best_sym, best_sym)] >= welfare[best_any]:
        plan = ("mutual", best_sym)                       # хоёулаа ижил үйлдэл
        stable = is_nash(best_sym, best_sym)
    else:
        a, b = best_any
        plan = ("alternate", best_any)                    # тэгш бус хоёр нүдийг ээлжлэх
        stable = is_nash(a, b) and is_nash(b, a)
    # шийтгэл (minmax): өрсөлдөгчийн авч чадах хамгийн их оноог хамгийн бага болгох үйлдэл
    punish = min(A, key=lambda x: max(game[(x, y)][1] for y in A))
    # холимог тэнцвэр: өрсөлдөгч A[0]-г q магадлалтай тоглоход надад хоёр үйлдэл ялгаагүй болох q
    a0, a1 = A
    den = (game[(a0, a0)][0] - game[(a0, a1)][0]) - (game[(a1, a0)][0] - game[(a1, a1)][0])
    q_mix = (game[(a1, a1)][0] - game[(a0, a1)][0]) / den if den else 0.5
    return dict(plan=plan, stable=stable, punish=punish, q_mix=min(max(q_mix, 0.0), 1.0), A=A)


def cooperative_action(game, actions):
    # "Хамтрах" үйлдэл: өрсөлдөгчийн нийт оноог (түүний бүх үйлдлээр) хамгийн их болгох миний үйлдэл.
    A = list(actions)
    if set(A) == {"C", "D"}:
        return "C"
    return max(A, key=lambda x: sum(game[(x, y)][1] for y in A))


def to_cd(game, actions):
    # Тоглоомыг C/D хэлбэрт шилжүүлнэ: ((C/D ашгийн хүснэгт), ["C", "D"])
    A = list(actions)
    c = cooperative_action(game, A)
    d = A[1] if c == A[0] else A[0]
    lab = {c: "C", d: "D"}
    return {(lab[a], lab[b]): v for (a, b), v in game.items()}, ["C", "D"]


def split_opponents(opp_history):
    # Ямар ч хэлбэрийн opp_history-г "өрсөлдөгч бүрийн түүхийн жагсаалт" болгоно.
    if isinstance(opp_history, dict):
        return [list(h) for h in opp_history.values()]
    opp = list(opp_history or [])
    if not opp or isinstance(opp[0], str):
        return [opp]                                        # 1v1
    if isinstance(opp[0], tuple):                           # тойрог бүрийн tuple -> агент бүрийн түүх
        k = max(len(r) for r in opp)
        return [[r[j] for r in opp if j < len(r)] for j in range(k)]
    return [list(h) for h in opp]                           # агент бүрийн list


def make_bot(game, actions, forgive=0.1, prior=1.0, crowd=True):
    # crowd=False: олон агентын уулзварт ээлжийн дүрмийг унтраана (харьцуулалтад)
    info = analyze(game, actions)
    A, (kind, target), punish = info["A"], info["plan"], info["punish"]
    other = {A[0]: A[1], A[1]: A[0]}
    canon = {str(a).lower(): a for a in A}
    pay = lambda a, b: game[(a, b)][0]
    ev = lambda a, dist: sum(p * pay(a, b) for b, p in dist.items())      # хүлээгдэж буй ашиг
    mixed_dist = {A[0]: info["q_mix"], A[1]: 1 - info["q_mix"]}

    def clean(h):
        # Нүүдлийг actions-ийн нэр болгоно ("c" -> "C"); танихгүй утгыг төлөвлөгөөнөөс зөрсөн гэж үзнэ.
        bad = other[target] if kind == "mutual" else A[0]
        return [canon.get(str(x).lower(), bad) for x in h]

    def plan_now(my, opp):
        # Энэ хосын тойргийн төлөвлөгөө (миний нүүдэл, өрсөлдөгчийн нүүдэл), тодорхойгүй бол None
        if kind == "mutual":
            return target, target
        if my and my[-1] != opp[-1]:
            return opp[-1], my[-1]                       # ээлжээ солих
        return None

    def predict(my, opp, pl):
        # Өмнөх тойргийн (миний, түүний) төлөвийн дараа өрсөлдөгч юу хийдэг вэ: давтамж + prior
        cnt = {b: 0.0 for b in A}
        if pl:
            cnt[pl[1]] += prior
        if my:
            last = (my[-1], opp[-1])
            for t in range(1, len(opp)):
                if my[t - 1] == last[0] and opp[t - 1] == last[1]:
                    cnt[opp[t]] += 1
        tot = sum(cnt.values())
        return {b: c / tot for b, c in cnt.items()} if tot else None

    def mixed(rnd):
        return A[0] if rnd.random() < info["q_mix"] else A[1]

    # ---- Харилцан хариу горим (хоригдлын дилемма төрөл), 1v1: "Ухаалаг Уучлагч"
    reciprocal = kind == "mutual" and not info["stable"]

    def recip_1v1(my, opp, rnd):
        n = len(opp)
        if n == 0:
            return target                                            # эелдэг эхлэл
        dev = sum(o != target for o in opp) / n
        agree = sum(opp[t] == my[t - 1] for t in range(1, n)) / max(n - 1, 1)
        if n >= 6 and agree < 0.7 and dev > 0.3:                     # хариу өгдөггүй бот -> мөлжих
            freq = {b: opp.count(b) / n for b in A}
            return max(A, key=lambda a: ev(a, freq))
        if opp[-1] != target:
            if dev < 0.9 and rnd.random() < forgive:
                return target                                        # уучлал
            return punish                                            # шийтгэл
        return target

    # ---- Олон агентын ээлжлэх горим (уулзвар): хамгийн удаан "явж" амжаагүй K агент явна
    GO, STOP = (target[0], target[1]) if kind == "alternate" else (A[0], A[1])

    def best_k(N):
        # Нийт ашгийг хамгийн их болгох "явагчдын" тоо K (жишээ: N=3,5 -> 1, N=8 -> 2)
        def W(k):
            s_ = N - k
            return (k * (k - 1) / 2 * 2 * pay(GO, GO) + k * s_ * (pay(GO, STOP) + pay(STOP, GO))
                    + s_ * (s_ - 1) / 2 * 2 * pay(STOP, STOP))
        return max(range(1, N + 1), key=W)

    def designate(present, last, ok, K):
        # Дүрэм: дүрэм баримталдаг агентуудаас хамгийн сүүлд явснаас хойш удсан K нь явна.
        plan = {i: ("stop", 0.0) for i in present}
        elig = sorted((i for i in present if ok[i]), key=lambda i: last[i])
        if not elig:
            return plan
        if len(elig) <= K:
            for i in elig: plan[i] = ("go", 1.0)
            return plan
        edge = last[elig[K - 1]]
        sure = [i for i in elig if last[i] < edge]
        tie = [i for i in elig if last[i] == edge]
        for i in sure: plan[i] = ("go", 1.0)
        for i in tie: plan[i] = ("rand", (K - len(sure)) / len(tie))
        return plan

    def crowd_decide(my, opps, rnd):
        n = len(my)
        agents = [my] + [[None] * (n - len(h)) + list(h) for h in opps]   # хожуу нэгдсэнийг None-оор
        N = len(agents)
        K = best_k(N)
        last = [-1] * N
        hit = [1.0] * N; tot = [1.0] * N                                   # дүрэм баримтлалт (prior 1/1)
        miss = [0.0] * N                                                   # сүүлд явснаас хойших хүлээгдэж буй ээлж
        follows = lambda i: hit[i] / tot[i] >= 0.8 and miss[i] < 3
        for t in range(n):
            present = [i for i in range(N) if agents[i][t] is not None]
            ok = {i: follows(i) for i in present}
            plan = designate(present, last, ok, K)
            for i in present:
                kind_i = plan[i][0]
                if kind_i != "rand":
                    tot[i] += 1
                    hit[i] += agents[i][t] == (GO if kind_i == "go" else STOP)
                if agents[i][t] == GO:
                    miss[i] = 0.0                                   # явсан -> тоолуур тэглэнэ
                elif kind_i in ("go", "rand"):
                    miss[i] += plan[i][1]                           # ээлж ирсэн ч яваагүй
            for i in present:
                if agents[i][t] == GO:
                    last[i] = t
        ok = {i: follows(i) for i in range(N)}
        ok[0] = True
        if n >= 5 and not all(ok[j] for j in range(1, N)):
            return None                                         # дүрэм баримтлахгүй агент бий -> энгийн EV горим
        plan = designate(list(range(N)), last, ok, K)
        my_kind, my_p = plan[0]
        my_plan = GO if my_kind == "go" else (STOP if my_kind == "stop" else None)
        total = {a: 0.0 for a in A}
        for j in range(1, N):
            c = hit[j] / tot[j]
            recent = [x for x in agents[j][-20:] if x is not None]
            f = (recent.count(GO) + 0.5) / (len(recent) + 1)               # өөрийн давтамж
            pgo = c * plan[j][1] + (1 - c) * f if ok[j] else f            # баримтлагч бус -> өөрийн давтамж
            dist = {GO: pgo, STOP: 1 - pgo}
            for a in A:
                total[a] += ev(a, dist)
        if my_plan is None:                                     # ээлж хуваалцсан -> санамсаргүйгээр эвдэх
            return GO if rnd.random() < my_p else STOP
        best = max(A, key=lambda a: total[a])
        return my_plan if total[my_plan] >= total[best] - 1e-9 else best

    def decide(my, opps, rnd):
        # Өрсөлдөгч бүрийн түүхийг миний түүхтэй тэгшилнэ (хожуу нэгдсэн агентад сүүлийн тойргуудыг авна)
        pairs = []
        for h in opps:
            h = clean(h)
            m = my[len(my) - len(h):] if len(h) <= len(my) else my
            h = h[len(h) - len(m):]
            pairs.append((m, h))

        if reciprocal:
            if len(pairs) == 1:                                  # 1v1: батлагдсан "Ухаалаг Уучлагч" логик
                return recip_1v1(*pairs[0], rnd)
            # Олон агент: өрсөлдөгч бүрийн хувьд "миний C түүнийг дараа нь хамтраахад нөлөөлөх үү?"
            #   value_j = (одоо C-гийн алдагдал) + r_j * (хамтын ажиллагааг хадгалах ашиг)
            #   r_j = P(j хамтрах | миний өмнөх C) - P(j хамтрах | миний өмнөх D)   (prior: TFT шиг хариу өгнө)
            gain = pay(target, target) - pay(target, punish)
            v = 0.0
            for m, h in pairs:
                dist = predict(m, h, (target, target))
                n1 = c1 = n0 = c0 = 0
                for t in range(1, len(h)):
                    if m[t - 1] == target:
                        n1 += 1; c1 += h[t] == target
                    else:
                        n0 += 1; c0 += h[t] == target
                r = max((c1 + 1) / (n1 + 1) - c0 / (n0 + 1), 0.0)
                v += ev(target, dist) - ev(punish, dist) + r * gain
            # Бүлэгт илт урвагч байвал (өшөө хадгалагчид аль хэдийн уурласан) хэн хариу өгдгийг ховор шалгана
            defector = any(len(h) >= 5 and h[-10:].count(target) <= len(h[-10:]) / 2 for _, h in pairs)
            if v > 0 and (defector or v < 1) and rnd.random() < 0.1:
                return punish
            return target if v > 1e-9 else punish             # тэнцвэл мөлжүүлэхгүйн тулд шийтгэл

        if crowd and kind == "alternate" and len(pairs) >= 2:
            move = crowd_decide(my, [h for _, h in pairs], rnd)
            if move is not None:
                return move

        # ---- Зохицуулалтын горим: бүх өрсөлдөгчийн эсрэг хүлээгдэж буй ашгийн нийлбэр
        total = {a: 0.0 for a in A}
        plan_votes = {a: 0 for a in A}
        informed = False
        for m, h in pairs:
            pl = plan_now(m, h)
            dist = predict(m, h, pl)
            if dist is None or (pl is None and abs(dist[A[0]] - info["q_mix"]) < 0.25):
                dist = mixed_dist                    # мэдээлэлгүй/тэгш хэмтэй -> надад ялгаагүй
            else:
                informed = True
            if pl:
                plan_votes[pl[0]] += 1
            for a in A:
                total[a] += ev(a, dist)
        if not informed:
            return mixed(rnd)                        # тэгш хэмийг эвдэх: холимог тэнцвэр
        best = max(A, key=lambda a: total[a])
        if abs(total[A[0]] - total[A[1]]) < 1e-9:
            if plan_votes[A[0]] != plan_votes[A[1]]:
                return max(A, key=lambda a: plan_votes[a])
            return mixed(rnd)
        return best

    def act(my_history, opp_history, rnd=None):
        # Тоглоомын үйлдлээр шийднэ: алдаа гарвал ч аюулгүй нүүдэл хийнэ.
        import random as _random
        rnd = rnd or _random.Random()
        try:
            my = clean(my_history or [])
            opps = [h for h in split_opponents(opp_history)]
            if not opps:
                return target if kind == "mutual" else mixed(rnd)   # өрсөлдөгчгүй
            move = decide(my, opps, rnd)
            return move if move in A else (target if kind == "mutual" else mixed(rnd))
        except Exception:
            return target if kind == "mutual" else mixed(rnd)

    # ---- Гадагшаа зөвхөн "C"/"D": тоглоомын үйлдэл <-> C/D хөрвүүлэлт
    coop = cooperative_action(game, A)
    to_lab = {coop: "C", (A[1] if coop == A[0] else A[0]): "D"}
    from_lab = {v: k for k, v in to_lab.items()}

    def native(h):
        # "C"/"D" (том, жижиг үсэг) -> тоглоомын үйлдэл; тоглоомын нэр бол хэвээр
        out = []
        for x in h:
            key = str(x).strip().upper()
            out.append(from_lab[key] if key in from_lab else x)
        return out

    def bot(my_history, opp_history, rnd=None):
        # Үргэлж "C" эсвэл "D" буцаана: ямар ч оролт, алдаа гарсан ч "хөлдөхгүй".
        try:
            if isinstance(opp_history, dict):
                opp_history = {k: native(h) for k, h in opp_history.items()}
            elif opp_history and not isinstance(list(opp_history)[0], str):
                opp_history = [tuple(native(r)) if isinstance(r, tuple) else native(r) for r in opp_history]
            else:
                opp_history = native(opp_history or [])
            move = act(native(my_history or []), opp_history, rnd)
        except Exception:
            move = target if kind == "mutual" else A[1]
        return to_lab.get(move, "C")

    bot.info = dict(info, labels=to_lab)
    return bot


def play_multi(bots, game, rounds=100, seed=0):
    # N агентын давтагдсан тоглоом: тойрог бүрт бүх хос 2x2 тоглоно, оноо нь нийлбэр.
    # game нь ботуудын буцаах нүүдлээр түлхүүрлэгдсэн байна (make_bot-д: to_cd(...)[0]).
    # bots: {нэр: f(my_history, opp_histories, rnd)}; opp_histories = бусад агентын түүхийн list.
    # Буцаах утга: {нэр: нэг өрсөлдөгч, нэг тойрогт ногдох дундаж оноо}
    import random as _random
    rnd = _random.Random(seed)
    names = list(bots)
    H = {n: [] for n in names}
    S = {n: 0 for n in names}
    for _ in range(rounds):
        moves = {n: bots[n](H[n], [H[o] for o in names if o != n], rnd) for n in names}
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                pa, pb = game[(moves[a], moves[b])]
                S[a] += pa
                S[b] += pb
        for n in names:
            H[n].append(moves[n])
    k = max(len(names) - 1, 1)
    return {n: S[n] / (k * rounds) for n in names}


# ======================================================================
# Бэлэн бот (14.5-ын хэлбэр): best_bot(my_history, opp_history, rnd) -> "C" эсвэл "D"
#   * Анхдагчаар хоригдлын дилемма (ангийн лиг). game="crossing" / "robots" гэж сольж болно.
#   * 1v1 (opp_history = ["C", "D", ...]) ба олон агент (өрсөлдөгч бүрийн түүхийн list/dict) хоёуланд ажиллана.
# ======================================================================
BOT_NAME = "Ухаалаг Уучлагч"

GAMES = {
    "prisoner": ({("C", "C"): (3, 3), ("C", "D"): (0, 5),
                  ("D", "C"): (5, 0), ("D", "D"): (1, 1)}, ["C", "D"]),
    "crossing": ({("Go", "Go"): (-10, -10), ("Go", "Stop"): (2, 0),
                  ("Stop", "Go"): (0, 2), ("Stop", "Stop"): (-1, -1)}, ["Go", "Stop"]),
    "robots": ({("Heavy", "Heavy"): (5, 5), ("Heavy", "Small"): (0, 2),
                ("Small", "Heavy"): (2, 0), ("Small", "Small"): (2, 2)}, ["Heavy", "Small"]),
}
_BOTS = {g: make_bot(*GAMES[g]) for g in GAMES}


def best_bot(my_history, opp_history, rnd=None, game="prisoner"):
    # Зөвхөн "C" (хамтрах) эсвэл "D" (урвах) буцаана. Танихгүй game өгвөл хоригдлын дилемма гэж үзнэ.
    move = _BOTS.get(game, _BOTS["prisoner"])(my_history, opp_history, rnd)
    return move if move in ("C", "D") else "C"


def bot_pvvjee(my_history, opp_history, rnd=None):
    # Ангийн лигт илгээх бот (14.5-ын хэлбэр, хоригдлын дилемма): зөвхөн "C" эсвэл "D"
    return best_bot(my_history, opp_history, rnd)
