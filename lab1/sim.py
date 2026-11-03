import sys

def applicable(state, pre):
    """pre олонлог нь state-ийн дэд олонлог эсэхийг буцаана"""
    return pre.issubset(state)

def apply(state, add, delete):
    """Эхлээд delete-ийг хасаад, add-ийг нэмнэ"""
    return (state - delete) | add

def make_action(name, args):
    """Нэр ба аргументаас precondition, add, delete гурвыг үүсгэнэ"""
    pre, add, delete = set(), set(), set()

    if name == "pick-up":
        x = args[0]
        pre = {('clear', x), ('ontable', x), ('handempty',)}
        add = {('holding', x)}
        delete = {('ontable', x), ('clear', x), ('handempty',)}
    elif name == "put-down":
        x = args[0]
        pre = {('holding', x)}
        add = {('ontable', x), ('clear', x), ('handempty',)}
        delete = {('holding', x)}
    elif name == "stack":
        x, y = args[0], args[1]
        pre = {('holding', x), ('clear', y)}
        add = {('on', x, y), ('clear', x), ('handempty',)}
        delete = {('holding', x), ('clear', y)}
    elif name == "unstack":
        x, y = args[0], args[1]
        pre = {('on', x, y), ('clear', x), ('handempty',)}
        add = {('holding', x), ('clear', y)}
        delete = {('on', x, y), ('clear', x), ('handempty',)}
    else:
        raise ValueError(f"Тодорхойгүй үйлдэл: {name}")

    return pre, add, delete

def parse_plan(path):
    """ .soln файлыг уншиж нэр ба аргумент болгон буцаана """
    plan = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith(";"):
                continue
            line = line.replace("(", "").replace(")", "")
            parts = line.split()
            if parts:
                plan.append((parts[0].lower(), parts[1:]))
    return plan

def check(init, goal, plan):
    """Төлөвлөгөөг алхам бүрээр шалгах"""
    state = set(init)
    for step_num, (name, args) in enumerate(plan):
        try:
            pre, add, delete = make_action(name, args)
        except Exception as e:
            return False, f"Алхам {step_num}: {e}"

        if not applicable(state, pre):
            missing = pre - state
            return False, f"Алхам {step_num} ({name} {' '.join(args)}): Precondition биелээгүй! Дутуу баримтууд: {missing}"

        state = apply(state, add, delete)

    if not goal.issubset(state):
        missing_goal = goal - state
        return False, f"Зорилго бүрэн хангагдсангүй! Дутуу зорилго: {missing_goal}"

    return True, "Төлөвлөгөө АМЖИЛТТАЙ биелэгдэж, зорилгод хүрлээ!"

if __name__ == "__main__":
    print("Симулятор бэлэн.")
