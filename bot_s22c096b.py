
def analyze(game, actions):
    A = list(actions)

    def is_nash(a, b):
        pa, pb = game[(a, b)]
        return all(game[(x, b)][0] <= pa for x in A) and all(game[(a, y)][1] <= pb for y in A)

    welfare = {k: sum(v) for k, v in game.items()}
    best_sym = max(A, key=lambda x: welfare[(x, x)])
    best_any = max(game, key=lambda k: welfare[k])
    if welfare[(best_sym, best_sym)] >= welfare[best_any]:
        plan = ("mutual", best_sym)                      
        stable = is_nash(best_sym, best_sym)
    else:
        a, b = best_any
        plan = ("alternate", best_any)                   
        stable = is_nash(a, b) and is_nash(b, a)
    punish = min(A, key=lambda x: max(game[(x, y)][1] for y in A))
    a0, a1 = A
    den = (game[(a0, a0)][0] - game[(a0, a1)][0]) - (game[(a1, a0)][0] - game[(a1, a1)][0])
    q_mix = (game[(a1, a1)][0] - game[(a0, a1)][0]) / den if den else 0.5
    return dict(plan=plan, stable=stable, punish=punish, q_mix=min(max(q_mix, 0.0), 1.0), A=A)


def make_bot(game, actions, forgive=0.1, prior=1.0):
    info = analyze(game, actions)
    A, (kind, target), punish = info["A"], info["plan"], info["punish"]
    pay = lambda a, b: game[(a, b)][0]
    ev = lambda a, dist: sum(p * pay(a, b) for b, p in dist.items())    
    def plan_now(my, opp):
        if kind == "mutual":
            return target, target
        if my and my[-1] != opp[-1]:
            return opp[-1], my[-1]                       
        return None

    def predict(my, opp, pl):
        cnt = {b: 0.0 for b in A}
        if pl:
            cnt[pl[1]] += prior
        if my:
            last = (my[-1], opp[-1])
            for t in range(1, len(opp)):
                if (my[t - 1], opp[t - 1]) == last:
                    cnt[opp[t]] += 1
        tot = sum(cnt.values())
        return {b: c / tot for b, c in cnt.items()} if tot else None

    def mixed(rnd):
        return A[0] if rnd.random() < info["q_mix"] else A[1]

    def bot(my, opp, rnd):
        n = len(opp)
        pl = plan_now(my, opp)
        if not info["stable"]:
            if n == 0:
                return pl[0]                                        
            dev = sum(o != target for o in opp) / n
            agree = sum(opp[t] == my[t - 1] for t in range(1, n)) / max(n - 1, 1)
            if n >= 6 and agree < 0.7 and dev > 0.3:                 
                return max(A, key=lambda a: ev(a, freq))
            if opp[-1] != target:
                if dev < 0.9 and rnd.random() < forgive:
                    return pl[0]                                     
                return punish                                        
            return pl[0]
        dist = predict(my, opp, pl)
        if dist is None:
            return mixed(rnd)
        if pl is None and abs(dist[A[0]] - info["q_mix"]) < 0.25:
            return mixed(rnd)                                        
        best = max(A, key=lambda a: ev(a, dist))
        if pl and abs(ev(best, dist) - ev(pl[0], dist)) < 1e-9:
            return pl[0]                                             

    bot.info = info
    return bot
